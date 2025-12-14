"""
图像视觉处理模块（功能 97-108）

说明：
- 以多模态模型为核心：可直接对图片/截图/图表进行理解与结构化输出
- OCR（105）在设计中复用 OCR 引擎，代码上也可直接调用 `feature_runner`
"""

from .object_detector import FEATURE_KEYS as OBJECT_FEATURE_KEYS, run as run_object
from .face_analyzer import FEATURE_KEYS as FACE_FEATURE_KEYS, run as run_face
from .image_quality import FEATURE_KEYS as QUALITY_FEATURE_KEYS, run as run_quality
from .image_tagger import FEATURE_KEYS as TAG_FEATURE_KEYS, run as run_tag
from .screenshot_analyzer import FEATURE_KEYS as SCREENSHOT_FEATURE_KEYS, run as run_screenshot
from .chart_reader import FEATURE_KEYS as CHART_FEATURE_KEYS, run as run_chart

__all__ = [
    "OBJECT_FEATURE_KEYS",
    "FACE_FEATURE_KEYS",
    "QUALITY_FEATURE_KEYS",
    "TAG_FEATURE_KEYS",
    "SCREENSHOT_FEATURE_KEYS",
    "CHART_FEATURE_KEYS",
    "run_object",
    "run_face",
    "run_quality",
    "run_tag",
    "run_screenshot",
    "run_chart",
]

