"""教育场景能力（功能 91-94）。"""

from .course_designer import FEATURE_KEYS as COURSE_FEATURE_KEYS, run as run_course
from .lesson_planner import FEATURE_KEYS as LESSON_FEATURE_KEYS, run as run_lesson
from .exam_generator import FEATURE_KEYS as EXAM_FEATURE_KEYS, run as run_exam

__all__ = [
    "COURSE_FEATURE_KEYS",
    "LESSON_FEATURE_KEYS",
    "EXAM_FEATURE_KEYS",
    "run_course",
    "run_lesson",
    "run_exam",
]

