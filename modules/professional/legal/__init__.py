"""法律场景能力（功能 79-82）。"""

from .contract_reviewer import FEATURE_KEYS as CONTRACT_FEATURE_KEYS, run as run_contract
from .legal_doc_generator import FEATURE_KEYS as LEGALDOC_FEATURE_KEYS, run as run_legal_doc
from .case_analyzer import FEATURE_KEYS as CASE_FEATURE_KEYS, run as run_case

__all__ = [
    "CONTRACT_FEATURE_KEYS",
    "LEGALDOC_FEATURE_KEYS",
    "CASE_FEATURE_KEYS",
    "run_contract",
    "run_legal_doc",
    "run_case",
]

