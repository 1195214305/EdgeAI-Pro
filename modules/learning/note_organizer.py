"""
学习助手 - 笔记整理/复习卡片

覆盖功能：
- 44 `note_organize`：笔记智能整理
- 47 `flashcard_generate`：快速复习卡片
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["note_organize", "flashcard_generate"]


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
        raise ValueError(f"{feature_key} 不属于 learning/note_organizer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

