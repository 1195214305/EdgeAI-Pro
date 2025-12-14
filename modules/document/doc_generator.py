"""
文档处理 - 文档生成/转换/排版

覆盖功能：
- 11 `doc_generate`：智能文档生成
- 12 `doc_convert`：文档格式转换
- 13 `doc_format`：文档智能排版

实现说明：
- 本阶段以“生成可复制的 Markdown/纯文本”为主；如需真正生成 docx/pdf，可在 `utils/export_utils.py` 追加导出能力。
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["doc_generate", "doc_convert", "doc_format"]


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
        raise ValueError(f"{feature_key} 不属于 document/doc_generator.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

