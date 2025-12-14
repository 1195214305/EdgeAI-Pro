"""
生活助手 - 出行/礼物/活动策划

覆盖功能：
- 75 `travel_plan`：出行规划助手
- 76 `gift_recommend`：礼物推荐系统
- 77 `event_plan`：家庭活动策划
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["travel_plan", "gift_recommend", "event_plan"]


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
    if feature_key not in FEATURE_KEYS:
        raise ValueError(f"{feature_key} 不属于 life/travel_planner.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

