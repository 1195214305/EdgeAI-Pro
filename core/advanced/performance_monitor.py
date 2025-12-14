"""
EdgeAI Pro - 性能监控与模型热切换系统

核心功能：
1. 硬件资源监控 - CPU/GPU/NPU/内存实时监控
2. 推理性能追踪 - 延迟、吞吐量、token/s
3. 智能模型切换 - 根据负载自动选择最优配置
4. 量化精度调整 - INT4/INT8/FP16 动态切换
5. 性能分析报告 - 可视化数据输出

创新点：
- 端侧AI性能优化的智能决策
- 无感知的模型热切换
- 资源预测与预分配
"""

from __future__ import annotations

import json
import os
import platform
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


class DeviceType(Enum):
    """设备类型"""
    CPU = "cpu"
    GPU = "gpu"
    NPU = "npu"
    AUTO = "auto"


class QuantizationType(Enum):
    """量化类型"""
    FP32 = "fp32"
    FP16 = "fp16"
    INT8 = "int8"
    INT4 = "int4"


class PerformanceLevel(Enum):
    """性能级别"""
    HIGH = "high"           # 高性能模式：最佳质量，高资源消耗
    BALANCED = "balanced"   # 平衡模式：质量与速度平衡
    EFFICIENT = "efficient" # 高效模式：注重速度，适度降低质量
    POWER_SAVE = "power_save"  # 省电模式：最低资源消耗


@dataclass
class HardwareMetrics:
    """硬件指标"""
    timestamp: float = field(default_factory=time.time)

    # CPU
    cpu_percent: float = 0.0
    cpu_freq_mhz: float = 0.0
    cpu_temp_celsius: Optional[float] = None

    # 内存
    memory_total_gb: float = 0.0
    memory_used_gb: float = 0.0
    memory_percent: float = 0.0

    # GPU (Intel/NVIDIA)
    gpu_percent: Optional[float] = None
    gpu_memory_used_gb: Optional[float] = None
    gpu_memory_total_gb: Optional[float] = None
    gpu_temp_celsius: Optional[float] = None

    # NPU (Intel AI Boost)
    npu_percent: Optional[float] = None
    npu_available: bool = False

    # 磁盘IO
    disk_read_mb_s: float = 0.0
    disk_write_mb_s: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "cpu": {
                "percent": self.cpu_percent,
                "freq_mhz": self.cpu_freq_mhz,
                "temp_celsius": self.cpu_temp_celsius
            },
            "memory": {
                "total_gb": self.memory_total_gb,
                "used_gb": self.memory_used_gb,
                "percent": self.memory_percent
            },
            "gpu": {
                "percent": self.gpu_percent,
                "memory_used_gb": self.gpu_memory_used_gb,
                "memory_total_gb": self.gpu_memory_total_gb,
                "temp_celsius": self.gpu_temp_celsius
            },
            "npu": {
                "percent": self.npu_percent,
                "available": self.npu_available
            },
            "disk": {
                "read_mb_s": self.disk_read_mb_s,
                "write_mb_s": self.disk_write_mb_s
            }
        }


@dataclass
class InferenceMetrics:
    """推理性能指标"""
    request_id: str
    timestamp: float = field(default_factory=time.time)

    # 时间指标
    total_latency_ms: float = 0.0
    first_token_latency_ms: float = 0.0
    model_load_time_ms: float = 0.0

    # Token 统计
    input_tokens: int = 0
    output_tokens: int = 0
    tokens_per_second: float = 0.0

    # 模型配置
    model_name: str = ""
    device: str = ""
    quantization: str = ""

    # 资源消耗
    peak_memory_mb: float = 0.0
    avg_cpu_percent: float = 0.0
    avg_gpu_percent: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "timestamp": self.timestamp,
            "latency": {
                "total_ms": self.total_latency_ms,
                "first_token_ms": self.first_token_latency_ms,
                "model_load_ms": self.model_load_time_ms
            },
            "tokens": {
                "input": self.input_tokens,
                "output": self.output_tokens,
                "per_second": self.tokens_per_second
            },
            "model": {
                "name": self.model_name,
                "device": self.device,
                "quantization": self.quantization
            },
            "resources": {
                "peak_memory_mb": self.peak_memory_mb,
                "avg_cpu_percent": self.avg_cpu_percent,
                "avg_gpu_percent": self.avg_gpu_percent
            }
        }


@dataclass
class ModelConfig:
    """模型配置"""
    name: str
    device: DeviceType
    quantization: QuantizationType
    max_tokens: int = 2048
    batch_size: int = 1

    # 性能特征（预估值）
    estimated_memory_gb: float = 4.0
    estimated_tokens_per_second: float = 30.0
    quality_score: float = 1.0  # 0-1，1表示最高质量


class PerformanceMonitor:
    """
    性能监控器

    功能：
    1. 实时采集硬件指标
    2. 记录推理性能数据
    3. 生成性能报告
    4. 提供历史数据查询
    """

    def __init__(self, history_size: int = 1000, sample_interval: float = 1.0):
        """
        初始化性能监控器

        Args:
            history_size: 历史记录保留数量
            sample_interval: 采样间隔（秒）
        """
        self.history_size = history_size
        self.sample_interval = sample_interval

        # 历史数据
        self._hardware_history: deque = deque(maxlen=history_size)
        self._inference_history: deque = deque(maxlen=history_size)

        # 监控线程
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()

        # 回调函数
        self._callbacks: List[Callable[[HardwareMetrics], None]] = []

        # 告警阈值
        self.alert_thresholds = {
            "cpu_percent": 90.0,
            "memory_percent": 85.0,
            "gpu_percent": 95.0,
            "latency_ms": 5000.0
        }

    def start(self) -> None:
        """启动后台监控"""
        if self._monitoring:
            return

        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop(self) -> None:
        """停止监控"""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)

    def _monitor_loop(self) -> None:
        """监控主循环"""
        while self._monitoring:
            try:
                metrics = self.collect_hardware_metrics()
                with self._lock:
                    self._hardware_history.append(metrics)

                # 检查告警
                self._check_alerts(metrics)

                # 调用回调
                for callback in self._callbacks:
                    try:
                        callback(metrics)
                    except Exception:
                        pass

            except Exception:
                pass

            time.sleep(self.sample_interval)

    def register_callback(self, callback: Callable[[HardwareMetrics], None]) -> None:
        """注册监控回调"""
        self._callbacks.append(callback)

    def collect_hardware_metrics(self) -> HardwareMetrics:
        """采集硬件指标"""
        metrics = HardwareMetrics()

        try:
            import psutil

            # CPU
            metrics.cpu_percent = psutil.cpu_percent(interval=None)
            cpu_freq = psutil.cpu_freq()
            if cpu_freq:
                metrics.cpu_freq_mhz = cpu_freq.current

            # 内存
            mem = psutil.virtual_memory()
            metrics.memory_total_gb = mem.total / (1024 ** 3)
            metrics.memory_used_gb = mem.used / (1024 ** 3)
            metrics.memory_percent = mem.percent

            # 尝试获取CPU温度
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    for name, entries in temps.items():
                        if entries:
                            metrics.cpu_temp_celsius = entries[0].current
                            break
            except Exception:
                pass

            # 磁盘IO
            try:
                disk_io = psutil.disk_io_counters()
                if disk_io:
                    # 简化处理：获取瞬时值
                    metrics.disk_read_mb_s = disk_io.read_bytes / (1024 ** 2)
                    metrics.disk_write_mb_s = disk_io.write_bytes / (1024 ** 2)
            except Exception:
                pass

        except ImportError:
            pass

        # GPU 监控 (尝试多种方式)
        metrics = self._collect_gpu_metrics(metrics)

        # NPU 监控 (Intel AI Boost)
        metrics = self._collect_npu_metrics(metrics)

        return metrics

    def _collect_gpu_metrics(self, metrics: HardwareMetrics) -> HardwareMetrics:
        """采集GPU指标"""
        # 尝试 NVIDIA GPU
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)

            metrics.gpu_percent = util.gpu
            metrics.gpu_memory_used_gb = mem_info.used / (1024 ** 3)
            metrics.gpu_memory_total_gb = mem_info.total / (1024 ** 3)
            metrics.gpu_temp_celsius = temp
            pynvml.nvmlShutdown()
            return metrics
        except Exception:
            pass

        # 尝试 Intel GPU (通过 OpenVINO)
        try:
            import openvino as ov
            core = ov.Core()
            devices = core.available_devices
            if "GPU" in devices:
                # Intel GPU 存在，但详细指标需要通过其他方式获取
                metrics.gpu_percent = 0.0  # 占位
        except Exception:
            pass

        return metrics

    def _collect_npu_metrics(self, metrics: HardwareMetrics) -> HardwareMetrics:
        """采集NPU指标 (Intel AI Boost)"""
        try:
            import openvino as ov
            core = ov.Core()
            devices = core.available_devices

            # 检查是否有NPU设备
            if "NPU" in devices:
                metrics.npu_available = True
                # NPU 使用率需要通过特定API获取
                # 目前 OpenVINO 没有直接暴露NPU利用率的API
                metrics.npu_percent = None
        except Exception:
            pass

        return metrics

    def record_inference(self, metrics: InferenceMetrics) -> None:
        """记录推理性能"""
        with self._lock:
            self._inference_history.append(metrics)

        # 检查延迟告警
        if metrics.total_latency_ms > self.alert_thresholds["latency_ms"]:
            self._on_alert("high_latency", metrics)

    def _check_alerts(self, metrics: HardwareMetrics) -> None:
        """检查告警条件"""
        if metrics.cpu_percent > self.alert_thresholds["cpu_percent"]:
            self._on_alert("high_cpu", metrics)
        if metrics.memory_percent > self.alert_thresholds["memory_percent"]:
            self._on_alert("high_memory", metrics)
        if metrics.gpu_percent and metrics.gpu_percent > self.alert_thresholds["gpu_percent"]:
            self._on_alert("high_gpu", metrics)

    def _on_alert(self, alert_type: str, data: Any) -> None:
        """处理告警"""
        # 可以扩展为发送通知等
        pass

    def get_hardware_stats(self, last_n: int = 60) -> Dict[str, Any]:
        """获取硬件统计摘要"""
        with self._lock:
            data = list(self._hardware_history)[-last_n:]

        if not data:
            return {}

        cpu_values = [m.cpu_percent for m in data]
        mem_values = [m.memory_percent for m in data]
        gpu_values = [m.gpu_percent for m in data if m.gpu_percent is not None]

        return {
            "period_seconds": len(data) * self.sample_interval,
            "samples": len(data),
            "cpu": {
                "avg": sum(cpu_values) / len(cpu_values) if cpu_values else 0,
                "max": max(cpu_values) if cpu_values else 0,
                "min": min(cpu_values) if cpu_values else 0
            },
            "memory": {
                "avg": sum(mem_values) / len(mem_values) if mem_values else 0,
                "max": max(mem_values) if mem_values else 0,
                "current_gb": data[-1].memory_used_gb if data else 0
            },
            "gpu": {
                "avg": sum(gpu_values) / len(gpu_values) if gpu_values else None,
                "max": max(gpu_values) if gpu_values else None
            },
            "npu_available": data[-1].npu_available if data else False
        }

    def get_inference_stats(self, last_n: int = 100) -> Dict[str, Any]:
        """获取推理性能统计"""
        with self._lock:
            data = list(self._inference_history)[-last_n:]

        if not data:
            return {}

        latencies = [m.total_latency_ms for m in data]
        tokens_per_sec = [m.tokens_per_second for m in data if m.tokens_per_second > 0]

        return {
            "total_requests": len(data),
            "latency_ms": {
                "avg": sum(latencies) / len(latencies),
                "p50": sorted(latencies)[len(latencies) // 2],
                "p95": sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) > 1 else latencies[0],
                "max": max(latencies)
            },
            "throughput": {
                "avg_tokens_per_second": sum(tokens_per_sec) / len(tokens_per_sec) if tokens_per_sec else 0,
                "total_tokens": sum(m.output_tokens for m in data)
            }
        }

    def get_current_metrics(self) -> Dict[str, Any]:
        """获取当前实时指标"""
        hw = self.collect_hardware_metrics()
        return {
            "hardware": hw.to_dict(),
            "hardware_stats": self.get_hardware_stats(60),
            "inference_stats": self.get_inference_stats(100)
        }

    def export_report(self, filepath: str = None) -> Dict[str, Any]:
        """导出性能报告"""
        report = {
            "generated_at": time.time(),
            "system_info": self._get_system_info(),
            "hardware_summary": self.get_hardware_stats(),
            "inference_summary": self.get_inference_stats(),
            "recommendations": self._generate_recommendations()
        }

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

        return report

    def _get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        info = {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "processor": platform.processor(),
            "python_version": platform.python_version()
        }

        try:
            import psutil
            info["cpu_count"] = psutil.cpu_count()
            info["cpu_count_physical"] = psutil.cpu_count(logical=False)
            mem = psutil.virtual_memory()
            info["memory_total_gb"] = round(mem.total / (1024 ** 3), 2)
        except ImportError:
            pass

        # 检测可用设备
        try:
            import openvino as ov
            core = ov.Core()
            info["openvino_devices"] = core.available_devices
        except Exception:
            info["openvino_devices"] = []

        return info

    def _generate_recommendations(self) -> List[str]:
        """生成优化建议"""
        recommendations = []
        hw_stats = self.get_hardware_stats()
        inf_stats = self.get_inference_stats()

        if hw_stats.get("cpu", {}).get("avg", 0) > 80:
            recommendations.append("CPU使用率较高，建议启用NPU或GPU加速")

        if hw_stats.get("memory", {}).get("avg", 0) > 80:
            recommendations.append("内存使用率较高，建议使用INT4量化减少内存占用")

        if inf_stats.get("latency_ms", {}).get("avg", 0) > 3000:
            recommendations.append("推理延迟较高，建议切换到更高效的量化配置")

        if hw_stats.get("npu_available") and hw_stats.get("gpu", {}).get("avg") is None:
            recommendations.append("检测到NPU可用，建议将推理任务迁移到NPU以获得更好的能效比")

        if not recommendations:
            recommendations.append("系统运行状态良好")

        return recommendations


class ModelOptimizer:
    """
    模型优化器

    功能：
    1. 根据性能指标自动选择最优配置
    2. 实现无感知的模型热切换
    3. 量化精度动态调整
    4. 资源预测与预分配
    """

    def __init__(self, monitor: PerformanceMonitor = None):
        """
        初始化优化器

        Args:
            monitor: 性能监控器实例
        """
        self.monitor = monitor or PerformanceMonitor()
        self._current_config: Optional[ModelConfig] = None
        self._available_configs: List[ModelConfig] = []
        self._performance_level = PerformanceLevel.BALANCED

        # 配置切换阈值
        self.switch_thresholds = {
            "memory_critical": 90.0,  # 内存临界值
            "latency_high": 5000.0,   # 延迟高阈值(ms)
            "latency_low": 1000.0,    # 延迟低阈值(ms)
        }

        # 初始化可用配置
        self._init_available_configs()

    def _init_available_configs(self) -> None:
        """初始化可用的模型配置"""
        # OpenVINO 配置
        self._available_configs = [
            ModelConfig(
                name="Qwen2-VL-7B-INT4",
                device=DeviceType.NPU,
                quantization=QuantizationType.INT4,
                estimated_memory_gb=4.0,
                estimated_tokens_per_second=50.0,
                quality_score=0.85
            ),
            ModelConfig(
                name="Qwen2-VL-7B-INT8",
                device=DeviceType.NPU,
                quantization=QuantizationType.INT8,
                estimated_memory_gb=8.0,
                estimated_tokens_per_second=35.0,
                quality_score=0.92
            ),
            ModelConfig(
                name="Qwen2-VL-7B-FP16",
                device=DeviceType.GPU,
                quantization=QuantizationType.FP16,
                estimated_memory_gb=14.0,
                estimated_tokens_per_second=25.0,
                quality_score=0.98
            ),
            ModelConfig(
                name="Qwen2-VL-7B-INT4-CPU",
                device=DeviceType.CPU,
                quantization=QuantizationType.INT4,
                estimated_memory_gb=4.0,
                estimated_tokens_per_second=15.0,
                quality_score=0.85
            ),
        ]

    def set_performance_level(self, level: PerformanceLevel) -> None:
        """设置性能级别"""
        self._performance_level = level
        self._auto_select_config()

    def get_performance_level(self) -> PerformanceLevel:
        """获取当前性能级别"""
        return self._performance_level

    def _auto_select_config(self) -> ModelConfig:
        """根据性能级别自动选择配置"""
        hw_stats = self.monitor.get_hardware_stats()
        available_memory_gb = hw_stats.get("memory", {}).get("current_gb", 8)

        # 过滤出内存足够的配置
        viable_configs = [
            c for c in self._available_configs
            if c.estimated_memory_gb <= available_memory_gb * 0.8
        ]

        if not viable_configs:
            viable_configs = self._available_configs

        # 根据性能级别排序
        if self._performance_level == PerformanceLevel.HIGH:
            # 优先质量
            viable_configs.sort(key=lambda c: c.quality_score, reverse=True)
        elif self._performance_level == PerformanceLevel.EFFICIENT:
            # 优先速度
            viable_configs.sort(key=lambda c: c.estimated_tokens_per_second, reverse=True)
        elif self._performance_level == PerformanceLevel.POWER_SAVE:
            # 优先低内存
            viable_configs.sort(key=lambda c: c.estimated_memory_gb)
        else:
            # 平衡模式：综合评分
            viable_configs.sort(
                key=lambda c: c.quality_score * 0.4 + (c.estimated_tokens_per_second / 50) * 0.4 + (1 - c.estimated_memory_gb / 16) * 0.2,
                reverse=True
            )

        selected = viable_configs[0]
        self._current_config = selected
        return selected

    def get_current_config(self) -> Optional[ModelConfig]:
        """获取当前配置"""
        if self._current_config is None:
            self._auto_select_config()
        return self._current_config

    def should_switch_config(self) -> Tuple[bool, Optional[ModelConfig], str]:
        """
        判断是否需要切换配置

        Returns:
            (是否需要切换, 建议的新配置, 原因)
        """
        hw_stats = self.monitor.get_hardware_stats()
        inf_stats = self.monitor.get_inference_stats()

        current = self._current_config
        if current is None:
            new_config = self._auto_select_config()
            return True, new_config, "初始化配置"

        # 内存压力检查
        memory_percent = hw_stats.get("memory", {}).get("avg", 0)
        if memory_percent > self.switch_thresholds["memory_critical"]:
            # 需要切换到更轻量的配置
            lighter_configs = [
                c for c in self._available_configs
                if c.estimated_memory_gb < current.estimated_memory_gb
            ]
            if lighter_configs:
                lighter_configs.sort(key=lambda c: c.estimated_memory_gb)
                return True, lighter_configs[0], f"内存压力过大({memory_percent:.1f}%)"

        # 延迟检查
        avg_latency = inf_stats.get("latency_ms", {}).get("avg", 0)
        if avg_latency > self.switch_thresholds["latency_high"]:
            # 延迟过高，切换到更快的配置
            faster_configs = [
                c for c in self._available_configs
                if c.estimated_tokens_per_second > current.estimated_tokens_per_second
            ]
            if faster_configs:
                faster_configs.sort(key=lambda c: c.estimated_tokens_per_second, reverse=True)
                return True, faster_configs[0], f"延迟过高({avg_latency:.0f}ms)"

        # 延迟很低且在高效模式下，可以切换到更高质量配置
        if (avg_latency < self.switch_thresholds["latency_low"] and
            self._performance_level == PerformanceLevel.HIGH):
            better_configs = [
                c for c in self._available_configs
                if c.quality_score > current.quality_score
            ]
            if better_configs:
                better_configs.sort(key=lambda c: c.quality_score, reverse=True)
                return True, better_configs[0], "性能充足，提升质量"

        return False, None, "当前配置最优"

    def apply_config(self, config: ModelConfig) -> bool:
        """
        应用新配置（热切换）

        Args:
            config: 新的模型配置

        Returns:
            是否成功应用
        """
        try:
            # 记录切换前的状态
            old_config = self._current_config

            # 更新配置
            self._current_config = config

            # 通知模型引擎重新加载
            self._notify_engine_reload(config)

            return True
        except Exception:
            # 回滚
            self._current_config = old_config
            return False

    def _notify_engine_reload(self, config: ModelConfig) -> None:
        """通知模型引擎重新加载配置"""
        # 这里需要与 model_engine.py 集成
        # 实际实现时，应该调用模型引擎的重新加载方法
        pass

    def get_optimization_suggestions(self) -> List[Dict[str, Any]]:
        """获取优化建议"""
        suggestions = []
        hw_stats = self.monitor.get_hardware_stats()
        inf_stats = self.monitor.get_inference_stats()

        # NPU 建议
        if hw_stats.get("npu_available"):
            if self._current_config and self._current_config.device != DeviceType.NPU:
                suggestions.append({
                    "type": "device",
                    "priority": "high",
                    "title": "启用NPU加速",
                    "description": "检测到Intel NPU可用，建议将推理任务迁移到NPU以获得更好的能效比",
                    "action": "switch_to_npu"
                })

        # 量化建议
        memory_percent = hw_stats.get("memory", {}).get("avg", 0)
        if memory_percent > 70:
            suggestions.append({
                "type": "quantization",
                "priority": "medium",
                "title": "优化内存使用",
                "description": f"当前内存使用率{memory_percent:.1f}%，建议使用INT4量化减少内存占用",
                "action": "use_int4"
            })

        # 批处理建议
        avg_latency = inf_stats.get("latency_ms", {}).get("avg", 0)
        if avg_latency > 2000:
            suggestions.append({
                "type": "performance",
                "priority": "medium",
                "title": "优化推理延迟",
                "description": f"平均推理延迟{avg_latency:.0f}ms，建议启用KV Cache或使用更高效的量化",
                "action": "optimize_latency"
            })

        return suggestions

    def get_config_comparison(self) -> List[Dict[str, Any]]:
        """获取配置对比信息"""
        return [
            {
                "name": c.name,
                "device": c.device.value,
                "quantization": c.quantization.value,
                "memory_gb": c.estimated_memory_gb,
                "tokens_per_second": c.estimated_tokens_per_second,
                "quality_score": c.quality_score,
                "is_current": c == self._current_config
            }
            for c in self._available_configs
        ]


# 全局实例
_global_monitor: Optional[PerformanceMonitor] = None
_global_optimizer: Optional[ModelOptimizer] = None


def get_monitor() -> PerformanceMonitor:
    """获取全局性能监控器"""
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = PerformanceMonitor()
        _global_monitor.start()
    return _global_monitor


def get_optimizer() -> ModelOptimizer:
    """获取全局模型优化器"""
    global _global_optimizer
    if _global_optimizer is None:
        _global_optimizer = ModelOptimizer(get_monitor())
    return _global_optimizer


def get_performance_dashboard() -> Dict[str, Any]:
    """获取性能仪表盘数据"""
    monitor = get_monitor()
    optimizer = get_optimizer()

    return {
        "current_metrics": monitor.get_current_metrics(),
        "current_config": optimizer.get_current_config().__dict__ if optimizer.get_current_config() else None,
        "performance_level": optimizer.get_performance_level().value,
        "suggestions": optimizer.get_optimization_suggestions(),
        "config_comparison": optimizer.get_config_comparison()
    }
