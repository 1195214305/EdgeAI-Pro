"""
EdgeAI Pro - API 服务启动入口

启动高级功能 API 服务

使用方法：
    python run_api.py [--port PORT] [--host HOST]

默认地址：http://0.0.0.0:8000
API 文档：http://localhost:8000/docs
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def main():
    parser = argparse.ArgumentParser(description="EdgeAI Pro API Server")
    parser.add_argument("--host", default="0.0.0.0", help="服务器地址")
    parser.add_argument("--port", type=int, default=8000, help="服务器端口")
    parser.add_argument("--reload", action="store_true", help="开发模式（自动重载）")
    args = parser.parse_args()

    try:
        import uvicorn
    except ImportError:
        print("请先安装 uvicorn: pip install uvicorn[standard]")
        sys.exit(1)

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                    EdgeAI Pro API Server                     ║
╠══════════════════════════════════════════════════════════════╣
║  高级功能 API 服务                                            ║
║                                                              ║
║  功能模块：                                                   ║
║  • 智能任务编排引擎  /api/v1/advanced/workflow/*             ║
║  • 性能监控与热切换  /api/v1/advanced/performance/*          ║
║  • 增量学习与个性化  /api/v1/advanced/learning/*             ║
║  • 多模态记忆系统    /api/v1/advanced/memory/*               ║
║                                                              ║
║  API 文档：http://{args.host}:{args.port}/docs                      ║
╚══════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        "api.routes:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )


if __name__ == "__main__":
    main()
