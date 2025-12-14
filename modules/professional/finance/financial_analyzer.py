"""
专业 - 金融：财报分析/金融文档处理

覆盖功能：
- 83 `financial_report`：财报智能分析
- 86 `finance_document`：金融文档处理
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ...feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["financial_report", "finance_document"]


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
        raise ValueError(f"{feature_key} 不属于 professional/finance/financial_analyzer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

