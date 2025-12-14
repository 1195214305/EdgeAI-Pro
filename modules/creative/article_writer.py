"""
创作中心 - 文章/小说/演讲稿

覆盖功能：
- 49 `article_write`：文章写作助手
- 53 `novel_write`：小说写作助手
- 54 `speech_write`：演讲稿生成器
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["article_write", "novel_write", "speech_write"]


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
        raise ValueError(f"{feature_key} 不属于 creative/article_writer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

