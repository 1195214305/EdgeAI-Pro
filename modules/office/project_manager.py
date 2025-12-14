"""
办公助手 - 项目与任务管理

覆盖功能：
- 27 `project_plan`：项目计划生成
- 29 `risk_analysis`：风险预警分析
- 30 `progress_report`：进度跟踪报告
- 31 `resource_schedule`：资源调度优化
- 32 `team_analysis`：团队协作分析
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["project_plan", "risk_analysis", "progress_report", "resource_schedule", "team_analysis"]


def run(
    feature_key: str,
    *,
    text: str = "",
    image: Optional[Image.Image] = None,
    file_path: Optional[str] = None,
    params: Optional[Dict[str, Any]] = None,
    provider: Optional[str] = None,
    stream: bool = False,
):
    """运行本文件负责的功能；stream=True 时返回 generator。"""
    if feature_key not in FEATURE_KEYS:
        raise ValueError(f"{feature_key} 不属于 office/project_manager.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

