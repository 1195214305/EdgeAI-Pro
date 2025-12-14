"""
EdgeAI Pro - 全局配置文件
"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 自动加载 .env 文件
_env_file = PROJECT_ROOT / ".env"
if _env_file.exists():
    with open(_env_file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())

DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
CACHE_DIR = DATA_DIR / "cache"

# 确保目录存在
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# 模型配置
# 说明：
# - 比赛/Intel 云机建议优先使用 OpenVINO（本地推理 + NPU/GPU/CPU 异构）
# - 通过环境变量可快速切换后端与模型（便于你在云机/本机之间切换）
MODEL_CONFIG = {
    # 可选: "openvino", "ollama", "transformers", "openai_compatible"
    "provider": os.getenv("EDGEAI_PROVIDER", "openvino"),

    # OpenVINO 配置（推荐：使用魔搭 OpenVINO 专区的 Qwen 优化模型）
    # - model_id 可以是：模型 Hub ID 或本地目录路径
    # - processor_id 通常指向原始 Transformers 模型（用于 tokenizer/processor）
    "openvino": {
        "model_id": os.getenv("EDGEAI_OV_MODEL_ID", "OpenVINO/Qwen2-VL-7B-Instruct-int4-ov"),
        "processor_id": os.getenv("EDGEAI_OV_PROCESSOR_ID", "Qwen/Qwen2-VL-7B-Instruct"),
        "device": os.getenv("EDGEAI_OV_DEVICE", "AUTO"),  # "NPU" / "GPU" / "CPU" / "AUTO"
        "task": os.getenv("EDGEAI_OV_TASK", "vlm"),  # "llm"（纯文本）/ "vlm"（图文多模态）
    },

    # Ollama 配置
    "ollama": {
        "base_url": "http://localhost:11434",
        "model": "qwen2.5:7b",  # 或 "qwen2.5-vl:7b" 多模态版本
        "vision_model": "llava:7b",  # 视觉模型备选
    },

    # Transformers 配置 (直接加载模型)
    "transformers": {
        "model_name": "Qwen/Qwen2.5-7B-Instruct",
        "vision_model": "Qwen/Qwen2-VL-7B-Instruct",
        "device": "cuda",  # "cuda", "cpu", "auto"
        "load_in_4bit": True,
        "load_in_8bit": False,
    },

    # OpenAI 兼容 API 配置 (如 vLLM, LocalAI 等)
    "openai_compatible": {
        "base_url": "http://localhost:8000/v1",
        "api_key": "not-needed",
        "model": "qwen2.5-7b",
    }
}

# 生成配置
GENERATION_CONFIG = {
    "max_new_tokens": 2048,
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 50,
    "repetition_penalty": 1.1,
    "do_sample": True,
}

# UI 配置
UI_CONFIG = {
    "title": "EdgeAI Pro - 端侧全能智能助手",
    "description": "基于端侧AI的120功能智能助手系统，数据本地处理，隐私安全",
    "theme": "soft",  # gradio 主题
    "share": False,
    "server_port": 7888,
}

# 功能模块配置
MODULES_CONFIG = {
    "document": {
        "enabled": True,
        "max_file_size_mb": 50,
        "supported_formats": [".pdf", ".docx", ".doc", ".txt", ".md", ".xlsx", ".xls", ".pptx"],
    },
    "office": {
        "enabled": True,
    },
    "learning": {
        "enabled": True,
    },
    "creative": {
        "enabled": True,
    },
    "life": {
        "enabled": True,
    },
    "professional": {
        "enabled": True,
    },
    "vision": {
        "enabled": True,
        "max_image_size_mb": 20,
        "supported_formats": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
    },
    "chat": {
        "enabled": True,
        "history_length": 20,
    },
}

# 日志配置
LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": PROJECT_ROOT / "logs" / "app.log",
}
