"""
智能生活助手模块（功能 65-78）

按设计映射拆分的子模块入口汇总。
"""

from .health_advisor import FEATURE_KEYS as HEALTH_FEATURE_KEYS, run as run_health
from .diet_planner import FEATURE_KEYS as DIET_FEATURE_KEYS, run as run_diet
from .fitness_coach import FEATURE_KEYS as FITNESS_FEATURE_KEYS, run as run_fitness
from .recipe_recommender import FEATURE_KEYS as RECIPE_FEATURE_KEYS, run as run_recipe
from .budget_manager import FEATURE_KEYS as BUDGET_FEATURE_KEYS, run as run_budget
from .travel_planner import FEATURE_KEYS as TRAVEL_FEATURE_KEYS, run as run_travel
from .pet_care import FEATURE_KEYS as PET_FEATURE_KEYS, run as run_pet

__all__ = [
    "HEALTH_FEATURE_KEYS",
    "DIET_FEATURE_KEYS",
    "FITNESS_FEATURE_KEYS",
    "RECIPE_FEATURE_KEYS",
    "BUDGET_FEATURE_KEYS",
    "TRAVEL_FEATURE_KEYS",
    "PET_FEATURE_KEYS",
    "run_health",
    "run_diet",
    "run_fitness",
    "run_recipe",
    "run_budget",
    "run_travel",
    "run_pet",
]

