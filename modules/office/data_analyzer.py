"""
办公助手 - 数据分析与清洗

覆盖功能：
- 21 `excel_analyze`：Excel 数据分析
- 23 `financial_analyze`：财务报表分析
- 24 `sales_analyze`：销售数据分析
- 25 `data_clean`：数据清洗工具
- 26 `data_pivot`：数据透视分析
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = ["excel_analyze", "financial_analyze", "sales_analyze", "data_clean", "data_pivot"]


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
        raise ValueError(f"{feature_key} 不属于 office/data_analyzer.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(
            feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider
        )
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

