"""
文档处理模块（功能 1-15）

本包按文件划分实现入口，与设计文档的“实现文件映射”保持一致。
每个子模块均提供：
- `FEATURE_KEYS`：该文件负责的功能 key 列表
- `run(...)`：统一运行入口（内部调用 `modules.feature_runner.run_feature`）
"""

from .pdf_parser import FEATURE_KEYS as PDF_FEATURE_KEYS, run as run_pdf
from .ocr_engine import FEATURE_KEYS as OCR_FEATURE_KEYS, run as run_ocr
from .doc_analyzer import FEATURE_KEYS as ANALYZE_FEATURE_KEYS, run as run_analyze
from .invoice_reader import FEATURE_KEYS as INVOICE_FEATURE_KEYS, run as run_invoice
from .id_card_reader import FEATURE_KEYS as ID_FEATURE_KEYS, run as run_id
from .doc_generator import FEATURE_KEYS as GENERATE_FEATURE_KEYS, run as run_generate
from .doc_translator import FEATURE_KEYS as TRANSLATE_FEATURE_KEYS, run as run_translate
from .doc_comparator import FEATURE_KEYS as COMPARE_FEATURE_KEYS, run as run_compare

__all__ = [
    "PDF_FEATURE_KEYS",
    "OCR_FEATURE_KEYS",
    "ANALYZE_FEATURE_KEYS",
    "INVOICE_FEATURE_KEYS",
    "ID_FEATURE_KEYS",
    "GENERATE_FEATURE_KEYS",
    "TRANSLATE_FEATURE_KEYS",
    "COMPARE_FEATURE_KEYS",
    "run_pdf",
    "run_ocr",
    "run_analyze",
    "run_invoice",
    "run_id",
    "run_generate",
    "run_translate",
    "run_compare",
]
