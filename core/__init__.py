"""
EdgeAI Pro - 核心模块

包含：
- model_engine: 多后端模型引擎
- multimodal_processor: 多模态处理器
- conversation_manager: 对话管理器
- advanced: 高级功能模块（创新功能）
"""
from .model_engine import ModelEngine, get_engine, generate, generate_stream
from .multimodal_processor import MultimodalProcessor, get_processor
from .conversation_manager import ConversationManager, Conversation, get_manager

# 高级功能模块
from . import advanced
