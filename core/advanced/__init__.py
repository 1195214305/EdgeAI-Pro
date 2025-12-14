"""
EdgeAI Pro - 高级功能模块
包含创新性的后端功能系统

四大核心创新功能：
1. 智能任务编排引擎 - AI Agent自动拆解复杂任务
2. 性能监控与热切换 - 实时监控硬件，智能优化推理
3. 增量学习与个性化 - 基于反馈的本地适配
4. 多模态记忆系统 - 跨会话的智能记忆
"""

from .agent_workflow import (
    AgentWorkflow,
    TaskPlan,
    TaskStep,
    TaskStatus,
    StepType,
    get_workflow,
    run_task,
    run_task_stream,
)

from .performance_monitor import (
    PerformanceMonitor,
    ModelOptimizer,
    HardwareMetrics,
    InferenceMetrics,
    DeviceType,
    QuantizationType,
    PerformanceLevel,
    get_monitor,
    get_optimizer,
    get_performance_dashboard,
)

from .adaptive_learning import (
    AdaptiveLearningEngine,
    UserProfile,
    PersonalKnowledgeGraph,
    PromptOptimizer,
    FeedbackType,
    get_learning_engine,
    record_feedback,
)

from .memory_system import (
    MemorySystem,
    LongTermMemory,
    WorkingMemory,
    EpisodicMemory,
    MemoryItem,
    MemoryType,
    ContentType,
    MemoryImportance,
    get_memory_system,
    remember,
    recall,
)

from .manager import (
    AdvancedFeatureManager,
    AdvancedFeatureConfig,
    get_advanced_manager,
)

from .bootstrap import (
    initialize_advanced_features,
    is_initialized,
    get_status,
    auto_initialize,
)

__all__ = [
    # 智能任务编排
    "AgentWorkflow",
    "TaskPlan",
    "TaskStep",
    "TaskStatus",
    "StepType",
    "get_workflow",
    "run_task",
    "run_task_stream",

    # 性能监控
    "PerformanceMonitor",
    "ModelOptimizer",
    "HardwareMetrics",
    "InferenceMetrics",
    "DeviceType",
    "QuantizationType",
    "PerformanceLevel",
    "get_monitor",
    "get_optimizer",
    "get_performance_dashboard",

    # 增量学习
    "AdaptiveLearningEngine",
    "UserProfile",
    "PersonalKnowledgeGraph",
    "PromptOptimizer",
    "FeedbackType",
    "get_learning_engine",
    "record_feedback",

    # 记忆系统
    "MemorySystem",
    "LongTermMemory",
    "WorkingMemory",
    "EpisodicMemory",
    "MemoryItem",
    "MemoryType",
    "ContentType",
    "MemoryImportance",
    "get_memory_system",
    "remember",
    "recall",

    # 统一管理器
    "AdvancedFeatureManager",
    "AdvancedFeatureConfig",
    "get_advanced_manager",

    # 启动初始化
    "initialize_advanced_features",
    "is_initialized",
    "get_status",
    "auto_initialize",
]


# 版本信息
__version__ = "1.0.0"
__author__ = "EdgeAI Pro Team"
