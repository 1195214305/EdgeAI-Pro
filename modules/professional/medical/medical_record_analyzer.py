"""
专业 - 医疗：病历分析/医学文献阅读

覆盖功能：
- 87 `medical_record`：病历分析助手
- 88 `medical_literature`：医学文献阅读
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ...feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["medical_record", "medical_literature"]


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
        raise ValueError(f"{feature_key} 不属于 professional/medical/medical_record_analyzer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

