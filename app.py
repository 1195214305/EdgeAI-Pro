"""
EdgeAI Pro - 应用入口

功能：
- 启动 Gradio Web UI
- 自动初始化高级功能（性能监控、记忆系统、学习引擎）
- 通过 `config/settings.py` 的 UI_CONFIG 控制端口/主题等配置
"""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def _init_advanced_features():
    """初始化高级功能模块"""
    try:
        from core.advanced.bootstrap import initialize_advanced_features
        result = initialize_advanced_features(verbose=True)
        return result
    except Exception as e:
        print(f"[EdgeAI Pro] 高级功能初始化失败: {e}")
        return None


def main() -> None:
    """启动 Gradio 应用。"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                      EdgeAI Pro v1.0                         ║
║              端侧 AI 全能智能助手系统                           ║
╠══════════════════════════════════════════════════════════════╣
║  创新功能：                                                   ║
║  • 智能任务编排引擎 - AI Agent 自动分解复杂任务                  ║
║  • 性能监控与热切换 - 实时监控，智能优化                         ║
║  • 增量学习与个性化 - 基于反馈持续优化                           ║
║  • 多模态记忆系统   - 跨会话智能记忆                            ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # 初始化高级功能
    _init_advanced_features()

    from config.settings import UI_CONFIG
    from ui.main_interface import create_app

    app = create_app()
    app.launch(
        share=UI_CONFIG.get("share", False),
        server_port=int(UI_CONFIG.get("server_port", 7860)),
        server_name=UI_CONFIG.get("server_name", "0.0.0.0"),
        show_error=True,
        allowed_paths=[str(PROJECT_ROOT / "assets")],
    )


if __name__ == "__main__":
    main()

