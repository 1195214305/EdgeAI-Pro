"""
EdgeAI Pro - 高级功能启动模块

负责在系统启动时初始化所有高级功能组件：
- 性能监控器（后台运行）
- 记忆系统
- 学习引擎
- 任务编排引擎

使用方法：
    from core.advanced.bootstrap import initialize_advanced_features
    initialize_advanced_features()
"""

from __future__ import annotations

import atexit
import threading
from typing import Optional

# 全局状态
_initialized = False
_init_lock = threading.Lock()


def initialize_advanced_features(
    user_id: str = "default",
    start_monitor: bool = True,
    enable_learning: bool = True,
    enable_memory: bool = True,
    verbose: bool = False
) -> dict:
    """
    初始化所有高级功能

    Args:
        user_id: 用户ID
        start_monitor: 是否启动性能监控
        enable_learning: 是否启用学习系统
        enable_memory: 是否启用记忆系统
        verbose: 是否打印初始化信息

    Returns:
        初始化结果字典
    """
    global _initialized

    with _init_lock:
        if _initialized:
            return {"status": "already_initialized"}

        result = {
            "status": "initializing",
            "components": {}
        }

        # 1. 初始化性能监控
        if start_monitor:
            try:
                from .performance_monitor import get_monitor
                monitor = get_monitor()
                monitor.start()
                result["components"]["performance_monitor"] = "started"
                if verbose:
                    print("[EdgeAI Pro] 性能监控器已启动")
            except Exception as e:
                result["components"]["performance_monitor"] = f"failed: {e}"

        # 2. 初始化记忆系统
        if enable_memory:
            try:
                from .memory_system import get_memory_system
                memory = get_memory_system(user_id)
                result["components"]["memory_system"] = "initialized"
                result["memory_stats"] = memory.get_stats()
                if verbose:
                    print(f"[EdgeAI Pro] 记忆系统已初始化 (用户: {user_id})")
            except Exception as e:
                result["components"]["memory_system"] = f"failed: {e}"

        # 3. 初始化学习引擎
        if enable_learning:
            try:
                from .adaptive_learning import get_learning_engine
                learning = get_learning_engine(user_id)
                result["components"]["learning_engine"] = "initialized"
                if verbose:
                    print(f"[EdgeAI Pro] 学习引擎已初始化 (用户: {user_id})")
            except Exception as e:
                result["components"]["learning_engine"] = f"failed: {e}"

        # 4. 初始化任务编排引擎
        try:
            from .agent_workflow import get_workflow
            workflow = get_workflow()
            result["components"]["workflow_engine"] = "initialized"
            if verbose:
                print("[EdgeAI Pro] 任务编排引擎已初始化")
        except Exception as e:
            result["components"]["workflow_engine"] = f"failed: {e}"

        # 注册退出清理函数
        atexit.register(_cleanup)

        _initialized = True
        result["status"] = "initialized"

        if verbose:
            print("[EdgeAI Pro] 高级功能初始化完成")

        return result


def _cleanup():
    """清理函数（程序退出时调用）"""
    try:
        # 停止性能监控
        from .performance_monitor import get_monitor
        monitor = get_monitor()
        monitor.stop()
    except Exception:
        pass

    try:
        # 整合记忆
        from .memory_system import get_memory_system
        memory = get_memory_system()
        memory.consolidate()
    except Exception:
        pass


def is_initialized() -> bool:
    """检查是否已初始化"""
    return _initialized


def get_status() -> dict:
    """获取当前状态"""
    if not _initialized:
        return {"status": "not_initialized"}

    status = {"status": "running", "components": {}}

    try:
        from .performance_monitor import get_monitor
        monitor = get_monitor()
        status["components"]["performance_monitor"] = {
            "running": monitor._monitoring,
            "stats": monitor.get_hardware_stats()
        }
    except Exception:
        status["components"]["performance_monitor"] = "unavailable"

    try:
        from .memory_system import get_memory_system
        memory = get_memory_system()
        status["components"]["memory_system"] = memory.get_stats()
    except Exception:
        status["components"]["memory_system"] = "unavailable"

    try:
        from .adaptive_learning import get_learning_engine
        learning = get_learning_engine()
        status["components"]["learning_engine"] = learning.get_learning_stats()
    except Exception:
        status["components"]["learning_engine"] = "unavailable"

    return status


# 自动初始化（可选，导入时不自动执行）
def auto_initialize():
    """
    自动初始化（静默模式）

    可以在 app.py 或其他入口点调用此函数
    """
    if not _initialized:
        initialize_advanced_features(verbose=False)
