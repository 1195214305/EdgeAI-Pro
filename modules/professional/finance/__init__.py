"""金融场景能力（功能 83-86）。"""

from .financial_analyzer import FEATURE_KEYS as FIN_ANALYZE_FEATURE_KEYS, run as run_fin_analyze
from .risk_assessor import FEATURE_KEYS as RISK_FEATURE_KEYS, run as run_risk
from .investment_advisor import FEATURE_KEYS as INVEST_FEATURE_KEYS, run as run_invest

__all__ = [
    "FIN_ANALYZE_FEATURE_KEYS",
    "RISK_FEATURE_KEYS",
    "INVEST_FEATURE_KEYS",
    "run_fin_analyze",
    "run_risk",
    "run_invest",
]

