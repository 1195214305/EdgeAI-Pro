"""
文档处理 - 多文档对比分析

覆盖功能：
- 10 `doc_compare`：多文档对比分析

输入建议：
- UI 侧可将多个文档内容拼接后传入 text，或将“主文档”作为 file_path、其余文档内容作为 text 附加说明。
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["doc_compare"]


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
        raise ValueError(f"{feature_key} 不属于 document/doc_comparator.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

