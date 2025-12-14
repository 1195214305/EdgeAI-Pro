"""
办公助手 - 日程与会议安排

覆盖功能：
- 20 `schedule_plan`：日程智能规划
- 33 `meeting_schedule`：智能会议安排
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["schedule_plan", "meeting_schedule"]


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
        raise ValueError(f"{feature_key} 不属于 office/schedule_planner.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

