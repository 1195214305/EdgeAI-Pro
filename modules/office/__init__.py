"""
智能办公助手模块（功能 16-33）

本包按“实现文件映射”拆分为多个子文件，每个子文件提供：
- `FEATURE_KEYS`：该文件负责的功能 key 列表
- `run(...)`：统一运行入口（内部调用 `modules.feature_runner`）
"""

from .email_assistant import FEATURE_KEYS as EMAIL_FEATURE_KEYS, run as run_email
from .meeting_notes import FEATURE_KEYS as MEETING_FEATURE_KEYS, run as run_meeting
from .schedule_planner import FEATURE_KEYS as SCHEDULE_FEATURE_KEYS, run as run_schedule
from .data_analyzer import FEATURE_KEYS as DATA_FEATURE_KEYS, run as run_data
from .chart_generator import FEATURE_KEYS as CHART_FEATURE_KEYS, run as run_chart
from .project_manager import FEATURE_KEYS as PROJECT_FEATURE_KEYS, run as run_project
from .task_decomposer import FEATURE_KEYS as TASK_FEATURE_KEYS, run as run_task

__all__ = [
    "EMAIL_FEATURE_KEYS",
    "MEETING_FEATURE_KEYS",
    "SCHEDULE_FEATURE_KEYS",
    "DATA_FEATURE_KEYS",
    "CHART_FEATURE_KEYS",
    "PROJECT_FEATURE_KEYS",
    "TASK_FEATURE_KEYS",
    "run_email",
    "run_meeting",
    "run_schedule",
    "run_data",
    "run_chart",
    "run_project",
    "run_task",
]

