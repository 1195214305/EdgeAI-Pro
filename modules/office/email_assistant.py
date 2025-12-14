"""
办公助手 - 邮件与通讯管理

覆盖功能：
- 16 `email_write`：邮件智能撰写
- 17 `email_reply`：邮件回复建议
- 18 `email_classify`：邮件分类整理
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["email_write", "email_reply", "email_classify"]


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
        raise ValueError(f"{feature_key} 不属于 office/email_assistant.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

