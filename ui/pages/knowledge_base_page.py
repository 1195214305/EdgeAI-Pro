"""
知识库页面（RAG）

流程：
1) 上传文件 -> 分块 -> embedding -> 写入 SQLite + FAISS
2) 输入问题 -> 向量检索 -> 拼接上下文 -> 用本地模型回答

说明：
- 默认 embedding 为 Hash（无需模型），便于你先把流程跑通
- 想要更好的检索效果：设置 `EDGEAI_EMBED_PROVIDER=transformers` 并配置 `EDGEAI_EMBED_MODEL_ID`
"""

from __future__ import annotations

from typing import Any, Dict, Generator, List, Optional

import gradio as gr

from config.prompts import get_prompt, get_system_prompt
from config.settings import GENERATION_CONFIG, MODEL_CONFIG
from core.knowledge_base import KnowledgeBase
from core.model_engine import get_engine
from utils.file_handlers import gradio_file_to_path


_KB: Optional[KnowledgeBase] = None


def _get_kb() -> KnowledgeBase:
    global _KB
    if _KB is None:
        _KB = KnowledgeBase()
    return _KB


def build_knowledge_base_tab() -> None:
    """构建“知识库”Tab UI。"""
    
    with gr.Row(elem_classes="kb-wrapper"):
        # 左侧：配置栏
        with gr.Column(scale=1, elem_classes="kb-sidebar-open") as kb_sidebar:
            with gr.Row():
                gr.Markdown("#### 配置")
                collapse_btn = gr.Button("◀", size="sm", elem_classes="collapse-btn", min_width=30)

            provider = gr.Dropdown(
                label="推理后端(provider)",
                choices=["openvino", "ollama", "transformers", "openai_compatible"],
                value=str(MODEL_CONFIG.get("provider", "openvino")),
            )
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

            top_k = gr.Slider(label="top_k", minimum=1, maximum=10, step=1, value=5)
            ctx_chars = gr.Slider(label="context_max_chars", minimum=1000, maximum=12000, step=500, value=6000)

        # 右侧：主界面
        with gr.Column(scale=2, elem_classes="kb-main"):
            with gr.Row(elem_classes="expand-btn-wrapper"):
                expand_btn = gr.Button("📜 展开配置 ▶", size="sm", elem_classes="expand-btn")

            files = gr.File(label="导入文件（可多选）", file_count="multiple")
            ingest_btn = gr.Button("建立/更新索引", variant="primary")
            ingest_log = gr.Markdown()

            question = gr.Textbox(label="提问", placeholder="输入你的问题…", lines=2)
            ask_btn = gr.Button("检索并回答", variant="primary")
            answer = gr.Markdown(label="回答")

    def _ingest(file_objs: List[Any]) -> str:
        kb = _get_kb()
        paths: List[str] = []
        for fo in file_objs or []:
            p = gradio_file_to_path(fo)
            if p:
                paths.append(p)
        if not paths:
            return "未收到可用文件路径。"
        res = kb.add_files(paths)
        lines = ["已导入："]
        for k, v in res.items():
            lines.append(f"- {k}: {v} chunks")
        return "\n".join(lines)

    def _ask(
        q: str,
        provider_name: str,
        top_k_v: int,
        ctx_chars_v: int,
        max_tokens_v: int,
        temperature_v: float,
        top_p_v: float,
    ) -> str:
        q = (q or "").strip()
        if not q:
            return "请输入问题。"

        kb = _get_kb()
        retrieved = kb.search(q, top_k=int(top_k_v))
        ctx = kb.build_context(retrieved, max_chars=int(ctx_chars_v))

        # 复用“知识问答”提示词，拼上检索上下文
        prompt = get_prompt("knowledge_qa")
        user_prompt = (
            f"{prompt}\n\n"
            "【检索到的资料】\n"
            f"{ctx if ctx else '(无检索结果)'}\n\n"
            "【用户问题】\n"
            f"{q}\n\n"
            "要求：优先依据资料回答；资料不足请明确说明，不要编造。"
        )

        engine = get_engine(provider_name or None)
        return engine.generate(
            user_prompt,
            system_prompt=get_system_prompt(),
            max_tokens=int(max_tokens_v),
            temperature=float(temperature_v),
            top_p=float(top_p_v),
        )

    ingest_btn.click(fn=_ingest, inputs=[files], outputs=[ingest_log])
    ask_btn.click(
        fn=_ask,
        inputs=[question, provider, top_k, ctx_chars, max_tokens, temperature, top_p],
        outputs=[answer],
    )

    # 侧边栏折叠/展开逻辑 - JavaScript
    js_collapse = "() => { const sb = document.querySelector('.kb-sidebar-open'); const btn = document.querySelector('.kb-main .expand-btn').parentElement; if(sb){ sb.classList.remove('kb-sidebar-open'); sb.classList.add('kb-sidebar-closed'); if(btn) btn.style.display='block'; } }"
    js_expand = "() => { const sb = document.querySelector('.kb-sidebar-closed'); const btn = document.querySelector('.kb-main .expand-btn').parentElement; if(sb){ sb.classList.remove('kb-sidebar-closed'); sb.classList.add('kb-sidebar-open'); if(btn) btn.style.display='none'; } }"

    collapse_btn.click(None, [], [], js=js_collapse)
    expand_btn.click(None, [], [], js=js_expand)
