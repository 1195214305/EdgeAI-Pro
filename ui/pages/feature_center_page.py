"""
功能中心页面（重新设计版）

- 左侧：功能导航 (采用 Accordion 分类折叠面板)
- 右侧：功能执行区 (输入/输出)
"""

from __future__ import annotations

import gradio as gr
from config.settings import GENERATION_CONFIG, MODEL_CONFIG
from config.prompts import PROMPTS
from modules.feature_catalog import CATEGORY_LABELS, FeatureMeta, get_feature_by_id, list_features
from modules.feature_runner import run_feature, run_feature_stream
from utils.file_handlers import gradio_file_to_path
from utils.text_utils import extract_placeholders, safe_json_object


def _extract_prompt_fields(feature_id: int) -> List[str]:
    key = get_feature_by_id(int(feature_id)).key
    template = PROMPTS.get(key, "")
    return extract_placeholders(template)

def _provider_choices() -> List[str]:
    return ["openvino", "ollama", "transformers", "openai_compatible"]

def build_feature_center_tab() -> None:
    """构建“功能中心”Tab UI - 新中式风格优化版"""
    
    # 图标映射 - 每个分类都有独特的图标
    icon_map = {
        "document": "assets/icon_scroll.png",      # 卷轴 - 智能文档处理
        "office": "assets/icon_abacus.png",        # 算盘 - 智能办公助手
        "learning": "assets/icon_bamboo.png",      # 竹简 - 智能学习助手
        "creative": "assets/icon_brush.png",       # 笔墨 - 智能创作中心
        "life": "assets/icon_teapot.png",          # 茶壶 - 智能生活助手
        "professional": "assets/icon_seal.png",    # 印章 - 专业行业应用
        "vision": "assets/icon_mirror.png",        # 铜镜 - 图像视觉分析
        "chat": "assets/icon_fan.png",             # 折扇 - 聊天智慧问答
    }
    
    # 使用 State 保存当前选择的功能
    current_feature_id = gr.State(value=1)

    # 侧边栏可见性状态
    sidebar_visible = gr.State(value=True)
    
    with gr.Row(elem_classes="fc-wrapper"):
        # 左侧：功能导航栏 (scale=3)
        # 注意：使用 CSS 类控制宽度，scale 参数虽保留但 CSS 优先级更高
        with gr.Column(scale=3, elem_classes="fc-sidebar-open", visible=True) as sidebar_col:
            with gr.Row():
                gr.Markdown("### 📜 功能导航")
                collapse_btn = gr.Button("◀", size="sm", elem_classes="collapse-btn", min_width=30)
            
            search = gr.Textbox(
                label="🔍 快速搜索", 
                placeholder="输入关键词过滤...", 
                show_label=False
            )

            # 系统设置 (移至侧边栏)
            with gr.Accordion("⚙️ 系统设置", open=False):
                provider = gr.Dropdown(
                    label="⚡ 推理后端",
                    choices=_provider_choices(),
                    value=str(MODEL_CONFIG.get("provider", "openvino")),
                    container=False,
                )
                stream = gr.Checkbox(label="🌊 流式输出", value=True)

            # 使用 Accordion 分类展示所有功能
            for cat_key, cat_name in CATEGORY_LABELS.items():
                with gr.Accordion(f"{cat_name}", open=False):
                    # 在分类顶部显示对应图标
                    icon_path = icon_map.get(cat_key, "assets/icon_scroll.png")
                    with gr.Row():
                        gr.Image(icon_path, show_label=False, container=False, height=60, width=60, elem_classes="cat-icon")
                        gr.Markdown(f"探索 **{cat_name}** 相关功能", elem_classes="cat-desc")

                    features = list_features(category=cat_key)
                    # 将功能分组，每行显示 1-2 个简洁按钮，点击后更新右侧
                    # 由于 Gradio 按钮点击需要绑定，这里生成按钮
                    for f in features:
                        # 按钮文本：ID - 名称
                        btn = gr.Button(f"{f.id:03d} {f.name}", size="sm", variant="secondary")
                        
                        # 点击事件：更新 state 和 右侧信息
                        # 注意：在循环中绑定事件需要闭包捕获
                        def _on_click(fid=f.id):
                            return fid
                            
                        btn.click(_on_click, inputs=[], outputs=[current_feature_id])

        # 右侧：执行区域 (scale=7)
        with gr.Column(scale=7, elem_classes="fc-main"):
            # 展开按钮（当侧边栏隐藏时显示）
            # 注意：初始 visible=True，但通过 CSS/JS 控制父容器显示，以便 JS 能找到它
            with gr.Row(elem_classes="expand-btn-wrapper"):
                expand_btn = gr.Button("📜 展开导航 ▶", size="sm", elem_classes="expand-btn")
            
            # 顶部：当前功能详情卡片
            with gr.Group(elem_classes="feature-info-card"):
                feature_title = gr.Markdown("### 请在左侧选择功能")
                feature_desc = gr.Markdown("功能描述将显示在这里...")

            
            gr.Markdown("---") # 分割线


            
            # 动态参数区 (Prompt 占位符)
            with gr.Group(visible=True) as param_group:
                p1 = gr.Textbox(label="参数1", visible=False)
                p2 = gr.Textbox(label="参数2", visible=False)
                p3 = gr.Textbox(label="参数3", visible=False)
                p4 = gr.Textbox(label="参数4", visible=False)

            # 输入区
            with gr.Tabs():
                with gr.Tab("📝 文本输入"):
                    text = gr.Textbox(show_label=False, lines=5, placeholder="请输入与功能相关的内容...")
                with gr.Tab("📁文件/🖼️图片"):
                    file_up = gr.File(label="📄 上传文档", file_count="multiple")
                    with gr.Row():
                        image = gr.Image(label="🖼️ 图片1", type="pil", height=200)
                        image2 = gr.Image(label="🖼️ 图片2", type="pil", height=200)
                with gr.Tab("⚙️ 高级参数"):
                     max_tokens = gr.Slider(label="Max Tokens", minimum=16, maximum=4096, value=2048)
                     temperature = gr.Slider(label="Temperature", minimum=0.0, maximum=1.5, value=0.7)
                     top_p = gr.Slider(label="Top P", minimum=0.0, maximum=1.0, value=0.9)
                     extra_json = gr.Textbox(label="Extra JSON", lines=1)

            # 运行按钮
            run_btn = gr.Button("🚀 立即运行", variant="primary", size="lg")

            # 输出区
            with gr.Group():
                output = gr.Markdown(label="运行结果", elem_classes="result-card", min_height=300)
                log_md = gr.Markdown(visible=False)

    # ------------------
    # 事件处理逻辑
    # ------------------

    # 1. 监听 current_feature_id 变化，更新右侧信息
    # 1. 监听 current_feature_id 变化，更新右侧信息
    def _on_feature_change(fid):
        f = get_feature_by_id(int(fid))
        title_md = f"### {f.id:03d} {f.name}"
        desc_md = f"**描述**：{f.desc}\n\n**价值**：{f.value}"
        
        # 更新参数输入框
        fields = _extract_prompt_fields(int(fid))
        # 预设4个框
        u1 = gr.update(label=fields[0], visible=True, value="") if len(fields) > 0 else gr.update(visible=False)
        u2 = gr.update(label=fields[1], visible=True, value="") if len(fields) > 1 else gr.update(visible=False)
        u3 = gr.update(label=fields[2], visible=True, value="") if len(fields) > 2 else gr.update(visible=False)
        u4 = gr.update(label=fields[3], visible=True, value="") if len(fields) > 3 else gr.update(visible=False)

        return title_md, desc_md, u1, u2, u3, u4

    current_feature_id.change(
        fn=_on_feature_change,
        inputs=[current_feature_id],
        outputs=[feature_title, feature_desc, p1, p2, p3, p4]
    )
    
    # 3. 侧边栏折叠/展开逻辑 - 使用纯 JavaScript 实现前端切换 (更流畅)
    
    js_collapse = """
    () => {
        const sidebar = document.querySelector('.fc-sidebar-open');
        const expandBtnContainer = document.querySelector('.expand-btn').parentElement;
        
        if (sidebar) {
            sidebar.classList.remove('fc-sidebar-open');
            sidebar.classList.add('fc-sidebar-closed');
            
            // 显示右侧展开按钮
            if (expandBtnContainer) expandBtnContainer.style.display = 'block'; 
        }
        return [];
    }
    """

    js_expand = """
    () => {
        const sidebar = document.querySelector('.fc-sidebar-closed');
        const expandBtnContainer = document.querySelector('.expand-btn').parentElement;
        
        if (sidebar) {
            sidebar.classList.remove('fc-sidebar-closed');
            sidebar.classList.add('fc-sidebar-open');
            
            // 隐藏右侧展开按钮
            if (expandBtnContainer) expandBtnContainer.style.display = 'none';
        }
        return [];
    }
    """
    
    # 注意：这里我们使用 js 参数，不需要 backend 函数
    collapse_btn.click(
        fn=None,
        inputs=[],
        outputs=[],
        js=js_collapse
    )
    
    # 额外：也需要更新 expand_btn 的状态 (visible) 以保持 Python 状态同步 (可选，但推荐)
    # 为了简化，我们全用 JS 控制样式
    expand_btn.click(
        fn=None,
        inputs=[],
        outputs=[],
        js=js_expand
    )

    # 2. 运行逻辑 (复用 feature_center_page.py 原有逻辑，稍作适配)
    def _run_action(fid, prov, txt, files, img1, img2, is_stream, mt, temp, tp, ex_json, v1, v2, v3, v4):
        f = get_feature_by_id(int(fid))
        
        # 构造参数
        params = {"max_tokens": mt, "temperature": temp, "top_p": tp}
        
        # 填充 prompt 动态参数
        fields = _extract_prompt_fields(int(fid))
        values = [v1, v2, v3, v4]
        for k, v in zip(fields, values):
            if v and str(v).strip():
                params[k] = v
                
        # 额外 JSON
        params.update(safe_json_object(ex_json))

        # 文件处理
        file_paths = []
        if isinstance(files, list):
            for fo in files:
                p = gradio_file_to_path(fo)
                if p: file_paths.append(p)
        elif files:
            p = gradio_file_to_path(files)
            if p: file_paths.append(p)

        # 流式
        if is_stream:
            # 包装生成器
            full_resp = ""
            for delta in run_feature_stream(f.key, txt or "", img1, img2, file_paths or None, params, prov):
                full_resp += delta
                yield full_resp, f"Running {f.key}..."
        else:
            # 非流式
            res = run_feature(f.key, txt or "", img1, img2, file_paths or None, params, prov)
            yield res, "Done."

    run_btn.click(
        fn=_run_action,
        inputs=[
            current_feature_id, provider, text, file_up, image, image2, stream,
            max_tokens, temperature, top_p, extra_json,
            p1, p2, p3, p4
        ],
        outputs=[output, log_md]
    )
