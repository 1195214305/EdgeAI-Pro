import gradio as gr

# 新中式美学配色
# 背景：米宣纸色
# 主色：黛蓝 (Ink Blue)
# 点缀：朱砂 (Cinnabar Red)

INK_THEME = gr.themes.Soft(
    primary_hue="stone",
    secondary_hue="amber",
    neutral_hue="stone",
).set(
    body_background_fill="#F5F2E9",
    body_text_color="#2C1810",
    button_primary_background_fill="#2B4C5D",
    button_primary_text_color="#FFFFFF",
    block_background_fill="#FFFFFF",
    border_color_primary="#D3C9B8",
)

# Google Fonts 链接 (通过 head 参数注入)
INK_HEAD = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;700&display=swap" rel="stylesheet">
"""

# 配合 CSS 实现水墨山水意境
INK_CSS = """

/* 本地霞鹜文楷字体 */
@font-face {
    font-family: 'LXGW WenKai';
    src: url('/gradio_api/file=assets/fonts/LXGWWenKai-Regular.ttf') format('truetype');
    font-weight: normal;
    font-style: normal;
    font-display: swap;
}

/* 本地思源宋体（如果已手动下载） */
@font-face {
    font-family: 'Source Han Serif SC';
    src: url('/gradio_api/file=assets/fonts/SourceHanSerifSC-Regular.otf') format('opentype');
    font-weight: normal;
    font-style: normal;
    font-display: swap;
}

/* 整体容器：使用合成背景（已包含四角装饰图）*/
.gradio-container {
    background-color: #F5F2E9 !important;
    background-image: url('/gradio_api/file=assets/bg_with_decor.png');
    background-size: cover;
    background-attachment: fixed;
    background-position: center center;
    font-family: 'Noto Serif SC', 'SimSun', serif !important; /* 正文使用思源宋体 */
    max_width: 100% !important; /* 强制全宽 */
    width: 100% !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
}

/* 顶部标题栏 */
.app-header {
    text-align: center;
    padding: 40px 0 20px 0;
    margin-bottom: 20px;
    background: transparent;
    background-image: url('/gradio_api/file=assets/divider.png');
    background-repeat: no-repeat;
    background-position: bottom center;
    background-size: 400px 40px;
    border-bottom: none;
    max-width: 1200px; /* 标题栏保持居中限制，避免太宽 */
    margin-left: auto;
    margin-right: auto;
}

/* 标题文字使用霞鹜文楷 */
.app-header h1, .app-header h2, .app-header h3 {
    font-family: 'LXGW WenKai', 'KaiTi', serif !important;
    color: #2B4C5D;
    font-size: 42px;
    font-weight: 700;
    margin-bottom: 8px;
    letter-spacing: 4px;
}

/* 副标题 */
.app-header h3 {
    font-size: 18px;
    font-weight: 400;
    color: #5D4037;
    letter-spacing: 2px;
}

/* 顶部标题栏 */
.app-header {
    text-align: center;
    padding: 20px 0 10px 0; /* 减小顶部留白 */
    margin-bottom: 10px;
    background: transparent;
    /* 使用水墨笔触分割线 */
    background-image: url('/gradio_api/file=assets/divider.png'); /* 修正引用路径 */
    background-repeat: no-repeat;
    background-position: bottom center;
    background-size: 400px 30px; /* 调整大小 */
    border-bottom: none;
}

.app-header h1 {
    color: #2B4C5D;
    font-size: 36px;
    font-weight: 700;
    margin-bottom: 8px;
    letter-spacing: 2px;
}

/* 状态标签 */
.chip {
    background-color: #EBE6D6 !important;
    color: #5D4037 !important;
    border: 1px solid #D3C9B8;
    font-family: 'Noto Serif SC', serif;
}

/* 功能卡片 */
.result-card, .fc-main, .chat-main {
    background: rgba(255, 255, 255, 0.8) !important;
    border: 1px solid #E0DACA;
    box-shadow: 0 4px 12px rgba(44, 24, 16, 0.05);
    backdrop-filter: blur(5px);
}

/* 标签页样式 */
.tabs.gradio-tabs button.selected {
    color: #2B4C5D !important;
    border-bottom: 3px solid #B4433D !important; /* 朱砂红选中条 */
    font-weight: bold;
}

.tabs.gradio-tabs button {
    color: #8D6E63;
}

/* 输入框优化 */
input, textarea, .gr-box {
    background-color: #FCFAF5 !important;
    border: 1px solid #D3C9B8 !important;
}

/* 按钮优化 - 拟态印章感 */
button.primary {
    background: #2B4C5D !important;
    box-shadow: 0 4px 6px rgba(43, 76, 93, 0.3);
}

button.primary:hover {
    background: #1A303D !important;
}

/* 分类图标样式 */
.cat-icon {
    margin: 0 auto;
    display: block;
    mix-blend-mode: multiply; /* 融入宣纸背景 */
    opacity: 0.8;
}
.cat-desc {
    display: flex;
    align-items: center;
    color: #8D6E63;
    font-size: 0.9em;
}

/* 折叠/展开按钮样式 */
.collapse-btn, .expand-btn {
    background: #EBE6D6 !important;
    border: 1px solid #D3C9B8 !important;
    color: #5D4037 !important;
    font-size: 14px !important;
    padding: 4px 8px !important;
    margin-left: auto;
}

.collapse-btn:hover, .expand-btn:hover {
    background: #D3C9B8 !important;
}

.expand-btn {
    margin-bottom: 10px;
}

/* 动画容器 */
.fc-wrapper, .chat-wrapper, .kb-wrapper {
    display: flex;
    width: 100%;
    gap: 0;
    transition: all 0.3s ease;
}

/* 侧边栏样式 - 展开 */
.fc-sidebar-open, .chat-sidebar-open, .kb-sidebar-open {
    width: 30% !important;
    min-width: 280px !important;
    flex-grow: 3 !important;
    opacity: 1;
    overflow: visible;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border-right: 1px solid rgba(211, 201, 184, 0.5);
    padding: 10px !important;
    margin: 0 !important;
}

/* 侧边栏样式 - 收起 */
.fc-sidebar-closed, .chat-sidebar-closed, .kb-sidebar-closed {
    width: 0 !important;
    min-width: 0 !important;
    flex-grow: 0.00001 !important; /* 避免完全 0 导致计算错乱 */
    opacity: 0;
    overflow: hidden;
    padding: 0 !important;
    margin: 0 !important;
    border: none;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 主区域 - 自动填充 */
.fc-main, .chat-main, .kb-main {
    flex-grow: 7;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    padding-left: 20px !important;
    width: auto;
}

/* 强制全宽覆盖 */
.gradio-container {
    max-width: 100% !important;
}

/* 修正 Accordion 标题对齐 */
.gradio-accordion .label-wrap {
    margin-left: 0 !important;
}

/* 展开按钮样式位置修正 */
.expand-btn-container {
    padding: 10px 0;
}


/* 展开按钮初始状态 - 默认隐藏 */
.expand-btn-wrapper {
    display: none;
}

/* 装饰元素已合成到背景图 bg_with_decor.png 中，不再需要单独的CSS */
"""

