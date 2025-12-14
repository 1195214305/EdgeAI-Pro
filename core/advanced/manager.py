"""
EdgeAI Pro - 高级功能统一管理器

整合四大创新功能，提供统一的管理和调用接口
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, Generator, List, Optional

from PIL import Image

from .agent_workflow import AgentWorkflow, TaskPlan, get_workflow
from .performance_monitor import (
    PerformanceMonitor, ModelOptimizer, PerformanceLevel,
    get_monitor, get_optimizer, get_performance_dashboard
)
from .adaptive_learning import (
    AdaptiveLearningEngine, FeedbackType, get_learning_engine
)
from .memory_system import (
    MemorySystem, ContentType, MemoryImportance, get_memory_system
)


@dataclass
class AdvancedFeatureConfig:
    """高级功能配置"""
    # 任务编排
    enable_agent_workflow: bool = True
    max_workflow_steps: int = 10

    # 性能监控
    enable_performance_monitor: bool = True
    monitor_interval: float = 1.0
    auto_optimize: bool = True

    # 增量学习
    enable_adaptive_learning: bool = True
    learning_rate: float = 0.1
    auto_feedback: bool = True

    # 记忆系统
    enable_memory_system: bool = True
    working_memory_capacity: int = 10
    auto_consolidate: bool = True
    forgetting_enabled: bool = True


class AdvancedFeatureManager:
    """
    高级功能统一管理器

    职责：
    1. 统一管理四大创新功能
    2. 协调各功能间的数据流
    3. 提供简化的调用接口
    4. 处理功能间的联动
    """

    def __init__(self, user_id: str = "default", config: AdvancedFeatureConfig = None):
        """
        初始化管理器

        Args:
            user_id: 用户ID
            config: 功能配置
        """
        self.user_id = user_id
        self.config = config or AdvancedFeatureConfig()

        # 初始化各组件
        self._workflow: Optional[AgentWorkflow] = None
        self._monitor: Optional[PerformanceMonitor] = None
        self._optimizer: Optional[ModelOptimizer] = None
        self._learning: Optional[AdaptiveLearningEngine] = None
        self._memory: Optional[MemorySystem] = None

        self._initialize_components()

    def _initialize_components(self) -> None:
        """初始化各组件"""
        if self.config.enable_agent_workflow:
            self._workflow = get_workflow()

        if self.config.enable_performance_monitor:
            self._monitor = get_monitor()
            self._optimizer = get_optimizer()
            self._monitor.start()

        if self.config.enable_adaptive_learning:
            self._learning = get_learning_engine(self.user_id)

        if self.config.enable_memory_system:
            self._memory = get_memory_system(self.user_id)

    # ==================== 智能任务编排 ====================

    def execute_complex_task(self, task_description: str,
                             image: Optional[Image.Image] = None,
                             file_path: Optional[str] = None,
                             stream: bool = False) -> Any:
        """
        执行复杂任务（自动编排）

        Args:
            task_description: 任务描述
            image: 可选图像
            file_path: 可选文件路径
            stream: 是否流式输出

        Returns:
            任务执行结果
        """
        if not self._workflow:
            raise RuntimeError("任务编排功能未启用")

        # 记录到记忆系统
        if self._memory:
            self._memory.remember(
                f"任务: {task_description}",
                ContentType.TASK,
                MemoryImportance.HIGH,
                tags=["task", "workflow"]
            )

        # 执行任务
        if stream:
            return self._workflow.run_stream(
                task_description, image=image, file_path=file_path
            )
        else:
            result = self._workflow.run(
                task_description, image=image, file_path=file_path
            )

            # 记录结果
            if self._memory:
                self._memory.remember(
                    f"任务结果: {result[:500]}",
                    ContentType.TEXT,
                    MemoryImportance.MEDIUM,
                    tags=["result", "workflow"]
                )

            return result

    def get_task_plan(self, task_description: str) -> TaskPlan:
        """获取任务执行计划（不执行）"""
        if not self._workflow:
            raise RuntimeError("任务编排功能未启用")

        return self._workflow.create_plan(task_description)

    # ==================== 性能监控 ====================

    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        status = {
            "timestamp": time.time(),
            "components": {
                "workflow": self._workflow is not None,
                "monitor": self._monitor is not None,
                "learning": self._learning is not None,
                "memory": self._memory is not None
            }
        }

        if self._monitor:
            status["performance"] = get_performance_dashboard()

        if self._memory:
            status["memory"] = self._memory.get_stats()

        if self._learning:
            status["learning"] = self._learning.get_learning_stats()

        return status

    def get_performance_metrics(self) -> Dict[str, Any]:
        """获取性能指标"""
        if not self._monitor:
            return {}

        return {
            "hardware": self._monitor.get_hardware_stats(),
            "inference": self._monitor.get_inference_stats(),
            "current": self._monitor.get_current_metrics()
        }

    def set_performance_level(self, level: str) -> None:
        """设置性能级别"""
        if self._optimizer:
            level_map = {
                "high": PerformanceLevel.HIGH,
                "balanced": PerformanceLevel.BALANCED,
                "efficient": PerformanceLevel.EFFICIENT,
                "power_save": PerformanceLevel.POWER_SAVE
            }
            if level in level_map:
                self._optimizer.set_performance_level(level_map[level])

    def get_optimization_suggestions(self) -> List[Dict[str, Any]]:
        """获取优化建议"""
        if self._optimizer:
            return self._optimizer.get_optimization_suggestions()
        return []

    # ==================== 增量学习 ====================

    def record_user_feedback(self, feature_key: str, input_text: str,
                             output_text: str, feedback: str,
                             correction: str = None) -> None:
        """
        记录用户反馈

        Args:
            feature_key: 功能key
            input_text: 输入文本
            output_text: 输出文本
            feedback: 反馈类型 (positive/negative/edit/copy/regenerate/ignore)
            correction: 用户修正内容
        """
        if not self._learning:
            return

        feedback_type = FeedbackType(feedback)
        self._learning.record_feedback(
            feature_key, input_text, output_text,
            feedback_type, correction
        )

        # 同时记录到记忆系统
        if self._memory and feedback_type == FeedbackType.POSITIVE:
            self._memory.remember(
                output_text,
                ContentType.TEXT,
                MemoryImportance.HIGH,
                tags=[feature_key, "positive_feedback"]
            )

    def get_personalized_context(self, query: str) -> str:
        """获取个性化上下文"""
        parts = []

        # 从学习引擎获取个性化提示
        if self._learning:
            suffix = self._learning.get_personalized_prompt_suffix("")
            if suffix:
                parts.append(suffix)

            # 获取相关知识
            knowledge = self._learning.get_relevant_knowledge(query, limit=3)
            if knowledge:
                parts.append("【相关知识】")
                parts.extend([f"- {k}" for k in knowledge])

        # 从记忆系统获取上下文
        if self._memory:
            memory_context = self._memory.get_context_for_prompt(query, max_items=3)
            if memory_context:
                parts.append(memory_context)

        return "\n".join(parts)

    def get_user_profile(self) -> Dict[str, Any]:
        """获取用户画像"""
        if self._learning:
            return self._learning.get_learning_stats()
        return {}

    # ==================== 记忆系统 ====================

    def remember(self, content: str, importance: str = "medium",
                 tags: List[str] = None) -> str:
        """
        记住内容

        Args:
            content: 要记住的内容
            importance: 重要性 (critical/high/medium/low/trivial)
            tags: 标签

        Returns:
            记忆ID
        """
        if not self._memory:
            return ""

        importance_map = {
            "critical": MemoryImportance.CRITICAL,
            "high": MemoryImportance.HIGH,
            "medium": MemoryImportance.MEDIUM,
            "low": MemoryImportance.LOW,
            "trivial": MemoryImportance.TRIVIAL
        }

        return self._memory.remember(
            content,
            ContentType.TEXT,
            importance_map.get(importance, MemoryImportance.MEDIUM),
            tags=tags
        )

    def recall(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        回忆相关内容

        Args:
            query: 查询
            limit: 数量限制

        Returns:
            相关记忆列表
        """
        if not self._memory:
            return []

        items = self._memory.recall(query, limit)
        return [
            {
                "id": item.id,
                "content": item.content,
                "importance": item.importance.name,
                "created_at": item.created_at,
                "access_count": item.access_count
            }
            for item in items
        ]

    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """获取对话历史"""
        if self._memory:
            return self._memory.get_conversation_context(limit)
        return []

    def start_conversation(self) -> str:
        """开始新对话"""
        if self._memory:
            return self._memory.start_conversation()
        return ""

    def add_message(self, role: str, content: str,
                    image: Optional[Image.Image] = None) -> None:
        """添加对话消息"""
        if self._memory:
            self._memory.add_message(role, content, image)

    def end_conversation(self) -> Optional[str]:
        """结束对话"""
        if self._memory:
            return self._memory.end_conversation()
        return None

    # ==================== 综合功能 ====================

    def smart_process(self, user_input: str,
                      image: Optional[Image.Image] = None,
                      file_path: Optional[str] = None,
                      feature_key: str = None) -> Dict[str, Any]:
        """
        智能处理用户输入（综合所有高级功能）

        流程：
        1. 记录输入到记忆系统
        2. 获取相关上下文
        3. 判断是否需要任务编排
        4. 执行并记录性能
        5. 返回增强后的响应

        Args:
            user_input: 用户输入
            image: 可选图像
            file_path: 可选文件
            feature_key: 指定的功能（可选）

        Returns:
            处理结果
        """
        result = {
            "input": user_input,
            "context": "",
            "output": "",
            "metadata": {
                "timestamp": time.time(),
                "feature_key": feature_key
            }
        }

        # 1. 记录输入
        if self._memory:
            self._memory.add_message("user", user_input, image)

        # 2. 获取上下文
        context = self.get_personalized_context(user_input)
        result["context"] = context

        # 3. 判断任务复杂度
        is_complex = self._is_complex_task(user_input)

        # 4. 执行
        start_time = time.time()

        if is_complex and self._workflow:
            # 使用任务编排
            output = self.execute_complex_task(user_input, image, file_path)
            result["metadata"]["workflow_used"] = True
        else:
            # 简单任务直接返回（这里需要调用实际的功能模块）
            output = f"[需要调用功能模块处理: {feature_key or 'auto'}]"
            result["metadata"]["workflow_used"] = False

        result["output"] = output
        result["metadata"]["duration_ms"] = (time.time() - start_time) * 1000

        # 5. 记录输出
        if self._memory:
            self._memory.add_message("assistant", str(output))

        return result

    def _is_complex_task(self, text: str) -> bool:
        """判断是否为复杂任务"""
        # 简单的启发式判断
        complex_indicators = [
            "然后", "接着", "首先", "最后",
            "并且", "同时", "以及",
            "分析", "比较", "整合", "汇总",
            "多个", "所有", "批量"
        ]
        return any(ind in text for ind in complex_indicators)

    def get_system_report(self) -> Dict[str, Any]:
        """获取系统综合报告"""
        report = {
            "generated_at": time.time(),
            "user_id": self.user_id,
            "config": self.config.__dict__
        }

        if self._monitor:
            report["performance_report"] = self._monitor.export_report()

        if self._learning:
            report["learning_stats"] = self._learning.get_learning_stats()

        if self._memory:
            report["memory_stats"] = self._memory.get_stats()

        return report

    def cleanup(self) -> None:
        """清理资源"""
        if self._monitor:
            self._monitor.stop()

        if self._memory and self.config.auto_consolidate:
            self._memory.consolidate()

        if self._memory and self.config.forgetting_enabled:
            self._memory.apply_forgetting_curve()


# 全局实例
_global_manager: Optional[AdvancedFeatureManager] = None


def get_advanced_manager(user_id: str = "default") -> AdvancedFeatureManager:
    """获取高级功能管理器实例"""
    global _global_manager
    if _global_manager is None or _global_manager.user_id != user_id:
        _global_manager = AdvancedFeatureManager(user_id)
    return _global_manager
