"""
聊天页面（多轮对话）

- 左侧：provider / 生成参数 / 清空
- 右侧：聊天窗 + 输入框
"""

from __future__ import annotations

from typing import Generator, List, Optional, Tuple

import gradio as gr

from config.prompts import get_system_prompt
from config.settings import GENERATION_CONFIG, MODEL_CONFIG
from core.conversation_manager import get_manager
from core.model_engine import get_engine


def build_chat_tab() -> None:
    """构建“聊天”Tab UI"""
    
    # 侧边栏可见性状态 (配合 JS 使用)
    with gr.Row(elem_classes="chat-wrapper"):
        # 左侧：配置栏 (scale=1 -> 30%)
        with gr.Column(scale=1, elem_classes="chat-sidebar-open") as chat_sidebar:
            with gr.Row():
                gr.Markdown("#### 配置")
                collapse_btn = gr.Button("◀", size="sm", elem_classes="collapse-btn", min_width=30)

            provider = gr.Dropdown(
                label="推理后端 (provider)",
                choices=["openvino", "ollama", "transformers", "openai_compatible"],
                value=str(MODEL_CONFIG.get("provider", "openvino")),
            )
            stream = gr.Checkbox(label="流式输出", value=True)

            with gr.Accordion("生成参数（可选）", open=False):
                max_tokens = gr.Slider(
                    label="max_tokens",
                    minimum=16,
                    maximum=4096,
                    step=1,
                    value=int(GENERATION_CONFIG.get("max_new_tokens", 2048)),
                )
                temperature = gr.Slider(
                    label="temperature",
                    minimum=0.0,
                    maximum=2.0,
                    step=0.05,
                    value=float(GENERATION_CONFIG.get("temperature", 0.7)),
                )
                top_p = gr.Slider(
                    label="top_p",
                    minimum=0.0,
                    maximum=1.0,
                    step=0.05,
                    value=float(GENERATION_CONFIG.get("top_p", 0.9)),
                )

            reset_btn = gr.Button("新建对话 / 清空", variant="secondary")

        # 右侧：对话区 (scale=2 -> 70%)
        with gr.Column(scale=2, elem_classes="chat-main"):
            # 展开按钮（默认隐藏，类名 expand-btn-wrapper 由 CSS 控制隐藏）
            with gr.Row(elem_classes="expand-btn-wrapper"):
                expand_btn = gr.Button("📜 展开配置 ▶", size="sm", elem_classes="expand-btn")

            gr.Markdown("#### 对话")
            chatbot = gr.Chatbot(label="对话", height=520)
            with gr.Row():
                msg = gr.Textbox(label="输入", placeholder="请输入…", lines=2, scale=4)
                send = gr.Button("发送", variant="primary", scale=1)

    conversation_id = gr.State(value=None)

    def _reset() -> tuple[list, Optional[str]]:
        return [], None

    def _ensure_conv(cid: Optional[str]) -> str:
        manager = get_manager()
        if cid:
            conv = manager.get_conversation(cid)
            if conv:
                manager.current_conversation = conv
                return cid
        conv = manager.new_conversation(system_prompt=get_system_prompt())
        return conv.id

    def _respond(
        user_message: str,
        history: List[Tuple[str, str]],
        cid: Optional[str],
        provider_name: str,
        stream_enabled: bool,
        max_tokens_v: int,
        temperature_v: float,
        top_p_v: float,
    ) -> tuple[List[Tuple[str, str]], str, str] | Generator:
        if not user_message or not user_message.strip():
            return history, "", cid or ""

        cid2 = _ensure_conv(cid)
        manager = get_manager()
        conv = manager.get_conversation(cid2)
        assert conv is not None

        conv.add_user_message(user_message.strip())

        engine = get_engine(provider_name or None)
        messages = conv.get_messages(include_system=True)

        gen_kwargs = {
            "max_tokens": int(max_tokens_v),
            "temperature": float(temperature_v),
            "top_p": float(top_p_v),
        }

        if stream_enabled:
            # 拼接上下文做流式输出
            full_prompt = ""
            for m in messages:
                role = m.get("role")
                content = m.get("content", "")
                if role == "user":
                    full_prompt += f"用户: {content}\n"
                elif role == "assistant":
                    full_prompt += f"助手: {content}\n"
            full_prompt += "助手: "

            buf = ""
            history2 = history + [(user_message, "")]

            def _gen():
                nonlocal buf
                for delta in engine.generate_stream(
                    prompt=full_prompt,
                    system_prompt=get_system_prompt(),
                    **gen_kwargs,
                ):
                    buf += delta
                    history2[-1] = (user_message, buf)
                    yield history2, "", cid2
                conv.add_assistant_message(buf)

            return _gen()

        reply = engine.chat(messages, **gen_kwargs)
        conv.add_assistant_message(reply)
        history = history + [(user_message, reply)]
        return history, "", cid2

    # 侧边栏折叠/展开逻辑 - JavaScript
    js_collapse = "() => { const sb = document.querySelector('.chat-sidebar-open'); const btn = document.querySelector('.chat-main .expand-btn').parentElement; if(sb){ sb.classList.remove('chat-sidebar-open'); sb.classList.add('chat-sidebar-closed'); if(btn) btn.style.display='block'; } }"
    js_expand = "() => { const sb = document.querySelector('.chat-sidebar-closed'); const btn = document.querySelector('.chat-main .expand-btn').parentElement; if(sb){ sb.classList.remove('chat-sidebar-closed'); sb.classList.add('chat-sidebar-open'); if(btn) btn.style.display='none'; } }"

    collapse_btn.click(None, [], [], js=js_collapse)
    expand_btn.click(None, [], [], js=js_expand)

    reset_btn.click(fn=_reset, inputs=[], outputs=[chatbot, conversation_id])
    send.click(
        fn=_respond,
        inputs=[msg, chatbot, conversation_id, provider, stream, max_tokens, temperature, top_p],
        outputs=[chatbot, msg, conversation_id],
    )
    msg.submit(
        fn=_respond,
        inputs=[msg, chatbot, conversation_id, provider, stream, max_tokens, temperature, top_p],
        outputs=[chatbot, msg, conversation_id],
    )
