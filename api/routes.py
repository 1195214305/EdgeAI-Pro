"""
EdgeAI Pro - API 主路由

整合所有 API 路由，提供统一的 FastAPI 应用
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 添加项目路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from .advanced_routes import router as advanced_router


def create_api_app() -> FastAPI:
    """
    创建 FastAPI 应用

    Returns:
        配置好的 FastAPI 应用实例
    """
    app = FastAPI(
        title="EdgeAI Pro API",
        description="""
# EdgeAI Pro 高级功能 API

基于端侧 AI 的智能助手系统，提供以下创新功能：

## 1. 智能任务编排 (`/workflow/*`)
- AI Agent 自动分解复杂任务
- 串联 120+ 功能模块执行
- 支持流式执行反馈

## 2. 性能监控与优化 (`/performance/*`)
- 实时硬件监控（CPU/GPU/NPU/内存）
- 推理性能追踪
- 智能模型热切换

## 3. 增量学习与个性化 (`/learning/*`)
- 用户反馈驱动的学习
- 个人知识图谱构建
- 个性化输出优化

## 4. 多模态记忆系统 (`/memory/*`)
- 工作记忆 / 长期记忆 / 情景记忆
- 跨会话记忆检索
- 自动遗忘机制

---
**端侧 AI 创新挑战赛参赛作品**
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # CORS 配置
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(advanced_router)

    # 根路由
    @app.get("/", tags=["根"])
    async def root():
        return {
            "name": "EdgeAI Pro API",
            "version": "1.0.0",
            "description": "端侧 AI 智能助手高级功能 API",
            "features": [
                "智能任务编排引擎",
                "性能监控与热切换",
                "增量学习与个性化",
                "多模态记忆系统"
            ],
            "docs": "/docs",
            "redoc": "/redoc"
        }

    # 健康检查
    @app.get("/health", tags=["系统"])
    async def health_check():
        return {"status": "healthy"}

    return app


# 应用实例
app = create_api_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
