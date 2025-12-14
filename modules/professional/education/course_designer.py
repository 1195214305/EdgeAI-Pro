"""
专业 - 教育：课程设计/学情分析

覆盖功能：
- 91 `course_design`：课程设计助手
- 94 `student_analysis`：学情分析报告
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ...feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["course_design", "student_analysis"]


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
        raise ValueError(f"{feature_key} 不属于 professional/education/course_designer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

