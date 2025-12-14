"""
智能学习助手模块（功能 34-48）

按设计映射拆分的子模块入口汇总。
每个子模块均提供 `FEATURE_KEYS` 与 `run(...)`。
"""

from .qa_tutor import FEATURE_KEYS as QA_FEATURE_KEYS, run as run_qa
from .knowledge_explainer import FEATURE_KEYS as KNOWLEDGE_FEATURE_KEYS, run as run_knowledge
from .error_analyzer import FEATURE_KEYS as ERROR_FEATURE_KEYS, run as run_error
from .study_planner import FEATURE_KEYS as STUDY_FEATURE_KEYS, run as run_study
from .quiz_generator import FEATURE_KEYS as QUIZ_FEATURE_KEYS, run as run_quiz
from .essay_reviewer import FEATURE_KEYS as ESSAY_FEATURE_KEYS, run as run_essay
from .note_organizer import FEATURE_KEYS as NOTE_FEATURE_KEYS, run as run_note
from .mindmap_generator import FEATURE_KEYS as MINDMAP_FEATURE_KEYS, run as run_mindmap

__all__ = [
    "QA_FEATURE_KEYS",
    "KNOWLEDGE_FEATURE_KEYS",
    "ERROR_FEATURE_KEYS",
    "STUDY_FEATURE_KEYS",
    "QUIZ_FEATURE_KEYS",
    "ESSAY_FEATURE_KEYS",
    "NOTE_FEATURE_KEYS",
    "MINDMAP_FEATURE_KEYS",
    "run_qa",
    "run_knowledge",
    "run_error",
    "run_study",
    "run_quiz",
    "run_essay",
    "run_note",
    "run_mindmap",
]

