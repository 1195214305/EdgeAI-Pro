"""
专业 - 法律：案例分析/法规查询

覆盖功能：
- 81 `case_analyze`：案例检索分析
- 82 `law_query`：法规查询系统
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ...feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["case_analyze", "law_query"]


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
        raise ValueError(f"{feature_key} 不属于 professional/legal/case_analyzer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

