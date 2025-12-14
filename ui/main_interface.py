"""
EdgeAI Pro - Gradio 主界面
提供 3 个入口：功能中心 / 聊天 / 知识库，采用自定义主题和导航布局。
"""

from __future__ import annotations

import gradio as gr
from pathlib import Path

from config.settings import UI_CONFIG
from ui.pages.chat_page import build_chat_tab
from ui.pages.feature_center_page import build_feature_center_tab
from ui.pages.knowledge_base_page import build_knowledge_base_tab
from ui.theme import INK_THEME, INK_CSS

# 获取项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"


def create_app() -> gr.Blocks:
    """创建 Gradio Blocks 应用"""
    title = UI_CONFIG.get("title", "EdgeAI Pro")
    display_title = "EdgeAI Pro · 端侧智囊"

    with gr.Blocks(title=title, theme=INK_THEME, css=INK_CSS) as demo:
        
        # ============================================================
        # 顶部标题 (装饰图片已合成到固定背景中)
        # ============================================================
        top_html = f'''
        <div style="text-align: center; padding: 30px 20px 20px 20px;">
            <h1 style="color: #2B4C5D; font-size: 36px; margin: 0; font-family: 'LXGW WenKai', 'KaiTi', serif;">{display_title}</h1>
            <h3 style="color: #5D4037; font-size: 18px; margin: 8px 0 0 0;">山水之间 · 智慧随心</h3>
        </div>
        '''
        gr.HTML(top_html)

        # ============================================================
        # 主内容区
        # ============================================================
        with gr.Tabs(elem_classes="main-tabs"):
            with gr.Tab("功能中心", id="feature-center"):
                build_feature_center_tab()
            with gr.Tab("聊天", id="chat"):
                build_chat_tab()
            with gr.Tab("知识库", id="kb"):
                build_knowledge_base_tab()

        # 底部装饰已合成到固定背景中，无需单独添加

    return demo
