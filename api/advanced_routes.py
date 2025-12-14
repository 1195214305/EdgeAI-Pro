"""
EdgeAI Pro - 高级功能 API 路由

提供四大创新功能的 RESTful API 接口：
1. /workflow/* - 智能任务编排
2. /performance/* - 性能监控
3. /learning/* - 增量学习
4. /memory/* - 记忆系统
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.advanced import (
    get_workflow, get_monitor, get_optimizer, get_learning_engine,
    get_memory_system, get_advanced_manager,
    FeedbackType, PerformanceLevel, ContentType, MemoryImportance
)

router = APIRouter(prefix="/api/v1/advanced", tags=["高级功能"])


# ==================== 数据模型 ====================

class TaskRequest(BaseModel):
    """任务请求"""
    task: str = Field(..., description="任务描述")
    file_path: Optional[str] = Field(None, description="文件路径")
    context: Optional[Dict[str, Any]] = Field(None, description="上下文信息")


class TaskPlanResponse(BaseModel):
    """任务计划响应"""
    plan_id: str
    goal: str
    steps: List[Dict[str, Any]]
    status: str


class FeedbackRequest(BaseModel):
    """反馈请求"""
    feature_key: str = Field(..., description="功能key")
    input_text: str = Field(..., description="输入文本")
    output_text: str = Field(..., description="输出文本")
    feedback_type: str = Field(..., description="反馈类型: positive/negative/edit/copy/regenerate/ignore")
    correction: Optional[str] = Field(None, description="用户修正内容")


class MemoryRequest(BaseModel):
    """记忆请求"""
    content: str = Field(..., description="要记住的内容")
    importance: str = Field("medium", description="重要性: critical/high/medium/low/trivial")
    tags: Optional[List[str]] = Field(None, description="标签")


class RecallRequest(BaseModel):
    """回忆请求"""
    query: str = Field(..., description="查询内容")
    limit: int = Field(10, description="返回数量限制")
    include_working: bool = Field(True, description="包含工作记忆")
    include_long_term: bool = Field(True, description="包含长期记忆")
    include_episodic: bool = Field(True, description="包含情景记忆")


class MessageRequest(BaseModel):
    """消息请求"""
    role: str = Field(..., description="角色: user/assistant")
    content: str = Field(..., description="消息内容")


class PerformanceLevelRequest(BaseModel):
    """性能级别请求"""
    level: str = Field(..., description="性能级别: high/balanced/efficient/power_save")


# ==================== 智能任务编排 API ====================

@router.post("/workflow/plan", response_model=TaskPlanResponse, summary="创建任务计划")
async def create_task_plan(request: TaskRequest):
    """
    创建任务执行计划

    将复杂任务分解为可执行的步骤序列，但不立即执行。
    用于预览任务将如何被处理。
    """
    try:
        workflow = get_workflow()
        plan = workflow.create_plan(request.task, request.context)

        return TaskPlanResponse(
            plan_id=plan.id,
            goal=plan.goal,
            steps=[
                {
                    "id": step.id,
                    "name": step.name,
                    "description": step.description,
                    "feature": step.feature_key,
                    "dependencies": step.dependencies,
                    "status": step.status.value
                }
                for step in plan.steps
            ],
            status=plan.status.value
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/workflow/execute", summary="执行任务")
async def execute_task(request: TaskRequest):
    """
    执行复杂任务

    AI Agent 自动分解任务并串联执行多个功能模块。
    返回最终执行结果。
    """
    try:
        workflow = get_workflow()
        result = workflow.run(request.task, file_path=request.file_path, context=request.context)

        return {
            "success": True,
            "result": result,
            "timestamp": time.time()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/workflow/execute/stream", summary="流式执行任务")
async def execute_task_stream(request: TaskRequest):
    """
    流式执行复杂任务

    实时返回每个步骤的执行状态和结果。
    """
    def generate():
        workflow = get_workflow()
        for event in workflow.run_stream(request.task, file_path=request.file_path, context=request.context):
            yield f"data: {event}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/workflow/plans", summary="获取所有计划")
async def list_plans():
    """列出所有任务计划"""
    workflow = get_workflow()
    plans = workflow.list_plans()

    return {
        "plans": [
            {
                "id": p.id,
                "goal": p.goal,
                "status": p.status.value,
                "created_at": p.created_at,
                "step_count": len(p.steps)
            }
            for p in plans
        ]
    }


@router.get("/workflow/plan/{plan_id}", summary="获取计划详情")
async def get_plan(plan_id: str):
    """获取特定计划的详细信息"""
    workflow = get_workflow()
    plan = workflow.get_plan(plan_id)

    if not plan:
        raise HTTPException(status_code=404, detail="计划不存在")

    return {
        "id": plan.id,
        "user_query": plan.user_query,
        "goal": plan.goal,
        "status": plan.status.value,
        "created_at": plan.created_at,
        "completed_at": plan.completed_at,
        "final_result": plan.final_result,
        "steps": [
            {
                "id": step.id,
                "name": step.name,
                "description": step.description,
                "feature": step.feature_key,
                "status": step.status.value,
                "result": step.result,
                "error": step.error,
                "duration": step.duration
            }
            for step in plan.steps
        ]
    }


@router.delete("/workflow/plan/{plan_id}", summary="取消计划")
async def cancel_plan(plan_id: str):
    """取消正在执行的计划"""
    workflow = get_workflow()
    success = workflow.cancel_plan(plan_id)

    if not success:
        raise HTTPException(status_code=400, detail="无法取消计划（可能已完成或不存在）")

    return {"success": True, "message": "计划已取消"}


# ==================== 性能监控 API ====================

@router.get("/performance/dashboard", summary="性能仪表盘")
async def get_performance_dashboard():
    """
    获取性能仪表盘数据

    包含当前指标、配置信息、优化建议等。
    """
    try:
        from core.advanced import get_performance_dashboard
        return get_performance_dashboard()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/metrics", summary="获取性能指标")
async def get_metrics():
    """获取实时性能指标"""
    try:
        monitor = get_monitor()
        return {
            "hardware": monitor.get_hardware_stats(),
            "inference": monitor.get_inference_stats(),
            "current": monitor.get_current_metrics()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/hardware", summary="获取硬件指标")
async def get_hardware_metrics():
    """获取当前硬件资源使用情况"""
    try:
        monitor = get_monitor()
        metrics = monitor.collect_hardware_metrics()
        return metrics.to_dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/suggestions", summary="获取优化建议")
async def get_optimization_suggestions():
    """获取系统优化建议"""
    try:
        optimizer = get_optimizer()
        return {
            "suggestions": optimizer.get_optimization_suggestions(),
            "config_comparison": optimizer.get_config_comparison()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/performance/level", summary="设置性能级别")
async def set_performance_level(request: PerformanceLevelRequest):
    """
    设置系统性能级别

    - high: 高性能模式，最佳质量
    - balanced: 平衡模式
    - efficient: 高效模式，注重速度
    - power_save: 省电模式
    """
    try:
        optimizer = get_optimizer()
        level_map = {
            "high": PerformanceLevel.HIGH,
            "balanced": PerformanceLevel.BALANCED,
            "efficient": PerformanceLevel.EFFICIENT,
            "power_save": PerformanceLevel.POWER_SAVE
        }

        if request.level not in level_map:
            raise HTTPException(status_code=400, detail="无效的性能级别")

        optimizer.set_performance_level(level_map[request.level])

        return {
            "success": True,
            "current_level": request.level,
            "config": optimizer.get_current_config().__dict__ if optimizer.get_current_config() else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/report", summary="导出性能报告")
async def export_performance_report():
    """导出完整的性能分析报告"""
    try:
        monitor = get_monitor()
        return monitor.export_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 增量学习 API ====================

@router.post("/learning/feedback", summary="记录用户反馈")
async def record_user_feedback(request: FeedbackRequest):
    """
    记录用户反馈

    系统会根据反馈调整和优化输出。
    """
    try:
        engine = get_learning_engine()

        feedback_type = FeedbackType(request.feedback_type)
        engine.record_feedback(
            request.feature_key,
            request.input_text,
            request.output_text,
            feedback_type,
            request.correction
        )

        return {
            "success": True,
            "feedback_type": request.feedback_type,
            "timestamp": time.time()
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"无效的反馈类型: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning/profile", summary="获取用户画像")
async def get_user_profile(user_id: str = "default"):
    """获取用户学习画像"""
    try:
        engine = get_learning_engine(user_id)
        return engine.get_learning_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning/context", summary="获取个性化上下文")
async def get_personalized_context(query: str, user_id: str = "default"):
    """
    获取个性化上下文

    根据用户画像和知识图谱返回相关上下文。
    """
    try:
        engine = get_learning_engine(user_id)

        context = engine.get_personalized_prompt_suffix("")
        knowledge = engine.get_relevant_knowledge(query, limit=5)

        return {
            "personalized_suffix": context,
            "relevant_knowledge": knowledge
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning/knowledge/search", summary="搜索知识图谱")
async def search_knowledge(query: str, limit: int = 10, user_id: str = "default"):
    """在个人知识图谱中搜索"""
    try:
        engine = get_learning_engine(user_id)
        nodes = engine.knowledge_graph.search(query, limit)

        return {
            "results": [
                {
                    "id": node.id,
                    "content": node.content,
                    "type": node.node_type,
                    "source": node.source,
                    "access_count": node.access_count
                }
                for node in nodes
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/learning/knowledge/stats", summary="知识图谱统计")
async def get_knowledge_stats(user_id: str = "default"):
    """获取知识图谱统计信息"""
    try:
        engine = get_learning_engine(user_id)
        return engine.knowledge_graph.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 记忆系统 API ====================

@router.post("/memory/remember", summary="记住内容")
async def remember_content(request: MemoryRequest, user_id: str = "default"):
    """
    将内容存入记忆系统

    支持设置重要性和标签。
    """
    try:
        memory = get_memory_system(user_id)

        importance_map = {
            "critical": MemoryImportance.CRITICAL,
            "high": MemoryImportance.HIGH,
            "medium": MemoryImportance.MEDIUM,
            "low": MemoryImportance.LOW,
            "trivial": MemoryImportance.TRIVIAL
        }

        memory_id = memory.remember(
            request.content,
            ContentType.TEXT,
            importance_map.get(request.importance, MemoryImportance.MEDIUM),
            tags=request.tags
        )

        return {
            "success": True,
            "memory_id": memory_id,
            "timestamp": time.time()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/recall", summary="回忆内容")
async def recall_content(request: RecallRequest, user_id: str = "default"):
    """
    从记忆系统中检索相关内容

    支持指定搜索范围（工作记忆、长期记忆、情景记忆）。
    """
    try:
        memory = get_memory_system(user_id)

        items = memory.recall(
            request.query,
            request.limit,
            request.include_working,
            request.include_long_term,
            request.include_episodic
        )

        return {
            "results": [
                {
                    "id": item.id,
                    "content": item.content,
                    "content_type": item.content_type.value,
                    "memory_type": item.memory_type.value,
                    "importance": item.importance.name,
                    "created_at": item.created_at,
                    "access_count": item.access_count,
                    "strength": item.strength,
                    "tags": item.tags
                }
                for item in items
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/memory/{memory_id}", summary="遗忘记忆")
async def forget_memory(memory_id: str, user_id: str = "default"):
    """删除特定记忆"""
    try:
        memory = get_memory_system(user_id)
        success = memory.forget(memory_id)

        if not success:
            raise HTTPException(status_code=404, detail="记忆不存在")

        return {"success": True, "message": "记忆已删除"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/conversation/start", summary="开始对话")
async def start_conversation(user_id: str = "default"):
    """开始新的对话会话"""
    try:
        memory = get_memory_system(user_id)
        session_id = memory.start_conversation()

        return {
            "success": True,
            "session_id": session_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/conversation/message", summary="添加消息")
async def add_conversation_message(request: MessageRequest, user_id: str = "default"):
    """添加对话消息"""
    try:
        memory = get_memory_system(user_id)
        memory.add_message(request.role, request.content)

        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/conversation/end", summary="结束对话")
async def end_conversation(user_id: str = "default"):
    """结束当前对话会话"""
    try:
        memory = get_memory_system(user_id)
        episode_id = memory.end_conversation()

        return {
            "success": True,
            "episode_id": episode_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/conversation/history", summary="获取对话历史")
async def get_conversation_history(limit: int = 10, user_id: str = "default"):
    """获取当前对话历史"""
    try:
        memory = get_memory_system(user_id)
        history = memory.get_conversation_context(limit)

        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/stats", summary="记忆统计")
async def get_memory_stats(user_id: str = "default"):
    """获取记忆系统统计信息"""
    try:
        memory = get_memory_system(user_id)
        return memory.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/consolidate", summary="整合记忆")
async def consolidate_memories(user_id: str = "default"):
    """
    将工作记忆中的重要内容整合到长期记忆

    类似于人类睡眠时的记忆整合过程。
    """
    try:
        memory = get_memory_system(user_id)
        result = memory.consolidate()

        return {
            "success": True,
            "consolidated": result["consolidated"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/decay", summary="应用遗忘曲线")
async def apply_forgetting_curve(user_id: str = "default"):
    """
    应用遗忘曲线

    模拟人类记忆的自然衰减过程。
    """
    try:
        memory = get_memory_system(user_id)
        result = memory.apply_forgetting_curve()

        return {
            "success": True,
            "decayed": result["decayed"],
            "forgotten": result["forgotten"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 综合 API ====================

@router.get("/status", summary="系统状态")
async def get_system_status(user_id: str = "default"):
    """获取高级功能系统整体状态"""
    try:
        manager = get_advanced_manager(user_id)
        return manager.get_system_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report", summary="系统报告")
async def get_system_report(user_id: str = "default"):
    """获取系统综合报告"""
    try:
        manager = get_advanced_manager(user_id)
        return manager.get_system_report()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
