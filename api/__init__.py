"""
EdgeAI Pro - API 模块

提供 RESTful API 接口，暴露高级功能
"""

from .routes import create_api_app
from .advanced_routes import router as advanced_router

__all__ = ["create_api_app", "advanced_router"]
