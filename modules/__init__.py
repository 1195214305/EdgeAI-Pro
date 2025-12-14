"""
EdgeAI Pro - 功能模块入口

本包提供：
- 120 功能元数据（名称/描述/价值/分类）
- 统一的功能执行器（run_feature）

说明：
- 具体的 prompt 文本定义在 `config/prompts.py`（PROMPTS 共 120 条）
"""

from .feature_catalog import (
    FeatureMeta,
    CATEGORY_LABELS,
    list_features,
    get_feature,
    get_feature_by_id,
)
from .feature_runner import run_feature, run_feature_stream

__all__ = [
    "FeatureMeta",
    "CATEGORY_LABELS",
    "list_features",
    "get_feature",
    "get_feature_by_id",
    "run_feature",
    "run_feature_stream",
]

