"""医疗场景能力（功能 87-90）。"""

from .medical_record_analyzer import FEATURE_KEYS as MEDREC_FEATURE_KEYS, run as run_medrec
from .health_report_reader import FEATURE_KEYS as IMAGE_FEATURE_KEYS, run as run_medimg
from .drug_info import FEATURE_KEYS as DRUG_FEATURE_KEYS, run as run_drug

__all__ = [
    "MEDREC_FEATURE_KEYS",
    "IMAGE_FEATURE_KEYS",
    "DRUG_FEATURE_KEYS",
    "run_medrec",
    "run_medimg",
    "run_drug",
]

