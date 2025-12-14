"""
文档处理 - 证件/名片识别

覆盖功能：
- 7 `id_card_read`：证件识别系统
- 8 `business_card_read`：名片识别管理

实现说明：
- MVP 阶段统一走 `modules.feature_runner`，由多模态模型完成信息抽取与结构化输出。
- 如需更强的规则/脱敏控制，可在此文件增加后处理（例如证件号掩码等）。
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["id_card_read", "business_card_read"]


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
        raise ValueError(f"{feature_key} 不属于 document/id_card_reader.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

