"""
创作中心 - 剧本/视频脚本/播客/情节与角色

覆盖功能：
- 51 `script_write`：剧本创作助手
- 56 `video_script`：视频脚本生成
- 57 `podcast_script`：播客文稿生成
- 63 `plot_generate`：故事情节生成
- 64 `character_create`：角色设定生成
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["script_write", "video_script", "podcast_script", "plot_generate", "character_create"]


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
        raise ValueError(f"{feature_key} 不属于 creative/script_writer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

