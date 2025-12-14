"""
问答对话模块（功能 109-120）

说明：
- UI 的“聊天”页主要走 `core.conversation_manager` + `core.model_engine`
- 本包提供按功能编号拆分的调用入口（与其它模块一致），便于在功能中心直接选择执行
"""

from .knowledge_qa import FEATURE_KEYS as QA_FEATURE_KEYS, run as run_qa
from .multi_turn_chat import FEATURE_KEYS as MULTI_FEATURE_KEYS, run as run_multi
from .translator import FEATURE_KEYS as TRANS_FEATURE_KEYS, run as run_translator
from .language_tutor import FEATURE_KEYS as LANG_FEATURE_KEYS, run as run_language
from .style_converter import FEATURE_KEYS as STYLE_FEATURE_KEYS, run as run_style

__all__ = [
    "QA_FEATURE_KEYS",
    "MULTI_FEATURE_KEYS",
    "TRANS_FEATURE_KEYS",
    "LANG_FEATURE_KEYS",
    "STYLE_FEATURE_KEYS",
    "run_qa",
    "run_multi",
    "run_translator",
    "run_language",
    "run_style",
]

