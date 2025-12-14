"""
视觉处理 - 质量评估/内容审核/相似度/智能裁剪

覆盖功能：
- 99 `image_quality`：图像质量评估
- 100 `content_moderate`：内容审核
- 101 `image_similarity`：图像相似度
- 103 `smart_crop`：智能裁剪建议
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["image_quality", "content_moderate", "image_similarity", "smart_crop"]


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
        raise ValueError(f"{feature_key} 不属于 vision/image_quality.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

