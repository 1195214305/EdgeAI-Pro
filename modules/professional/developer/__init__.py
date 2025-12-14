"""研发辅助能力（功能 95-96）。"""

from .code_reviewer import FEATURE_KEYS as CODE_FEATURE_KEYS, run as run_code
from .tech_doc_generator import FEATURE_KEYS as TECHDOC_FEATURE_KEYS, run as run_techdoc

__all__ = [
    "CODE_FEATURE_KEYS",
    "TECHDOC_FEATURE_KEYS",
    "run_code",
    "run_techdoc",
]

