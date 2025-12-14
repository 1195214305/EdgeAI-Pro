"""
智能创作中心模块（功能 49-64）

按设计映射拆分的子模块入口汇总。
"""

from .article_writer import FEATURE_KEYS as ARTICLE_FEATURE_KEYS, run as run_article
from .copywriting import FEATURE_KEYS as COPY_FEATURE_KEYS, run as run_copy
from .script_writer import FEATURE_KEYS as SCRIPT_FEATURE_KEYS, run as run_script
from .poetry_creator import FEATURE_KEYS as POETRY_FEATURE_KEYS, run as run_poetry
from .ppt_outline import FEATURE_KEYS as PPT_FEATURE_KEYS, run as run_ppt
from .social_media import FEATURE_KEYS as SOCIAL_FEATURE_KEYS, run as run_social
from .brainstorm import FEATURE_KEYS as BRAIN_FEATURE_KEYS, run as run_brain

__all__ = [
    "ARTICLE_FEATURE_KEYS",
    "COPY_FEATURE_KEYS",
    "SCRIPT_FEATURE_KEYS",
    "POETRY_FEATURE_KEYS",
    "PPT_FEATURE_KEYS",
    "SOCIAL_FEATURE_KEYS",
    "BRAIN_FEATURE_KEYS",
    "run_article",
    "run_copy",
    "run_script",
    "run_poetry",
    "run_ppt",
    "run_social",
    "run_brain",
]

