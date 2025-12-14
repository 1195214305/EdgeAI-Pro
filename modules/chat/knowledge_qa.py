"""
对话 - 知识/百科/常识/咨询

覆盖功能：
- 109 `knowledge_qa`：知识问答
- 110 `encyclopedia`：百科模式
- 111 `commonsense`：常识推理
- 113 `tech_consult`：技术咨询
- 114 `career_advice`：职业规划
- 115 `startup_guide`：创业指导
- 116 `finance_advice`：理财顾问
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from PIL import Image

from ..feature_runner import run_feature, run_feature_stream


FEATURE_KEYS = [
    "knowledge_qa",
    "encyclopedia",
    "commonsense",
    "tech_consult",
    "career_advice",
    "startup_guide",
    "finance_advice",
]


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
        raise ValueError(f"{feature_key} 不属于 chat/knowledge_qa.py（支持: {FEATURE_KEYS}）")
    if stream:
        return run_feature_stream(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)
    return run_feature(feature_key, text=text, image=image, file_path=file_path, params=params, provider=provider)

