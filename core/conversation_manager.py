"""
EdgeAI Pro - 对话管理器
管理多轮对话历史和上下文

集成功能：
- 记忆系统：对话自动同步到情景记忆
- 长期记忆检索：获取上下文时自动包含相关记忆
"""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path

# 记忆系统集成（延迟导入）
_memory_system = None
_memory_enabled = True


def _get_memory():
    """获取记忆系统"""
    global _memory_system
    if _memory_system is None and _memory_enabled:
        try:
            from core.advanced.memory_system import get_memory_system
            _memory_system = get_memory_system()
        except Exception:
            pass
    return _memory_system


def _sync_to_memory(role: str, content: str):
    """同步消息到记忆系统"""
    memory = _get_memory()
    if memory is None:
        return

    try:
        memory.add_message(role, content)
    except Exception:
        pass


def _get_memory_context(query: str, limit: int = 3) -> str:
    """从记忆系统获取相关上下文"""
    memory = _get_memory()
    if memory is None:
        return ""

    try:
        items = memory.recall(query, limit=limit)
        if not items:
            return ""

        parts = []
        for item in items:
            content = item.content[:100] + "..." if len(item.content) > 100 else item.content
            parts.append(f"- {content}")

        if parts:
            return "【历史相关记忆】\n" + "\n".join(parts)
    except Exception:
        pass

    return ""


@dataclass
class Message:
    """消息类"""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    image_path: Optional[str] = None
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "image_path": self.image_path,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        return cls(
            role=data["role"],
            content=data["content"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            image_path=data.get("image_path"),
            metadata=data.get("metadata", {})
        )


class Conversation:
    """单个对话会话"""

    def __init__(self, conversation_id: str = None, system_prompt: str = None):
        self.id = conversation_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.messages: List[Message] = []
        self.system_prompt = system_prompt
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.metadata: Dict = {}

    def add_message(self, role: str, content: str, image_path: str = None,
                    sync_memory: bool = True, **kwargs) -> Message:
        """添加消息（自动同步到记忆系统）"""
        message = Message(
            role=role,
            content=content,
            image_path=image_path,
            metadata=kwargs
        )
        self.messages.append(message)
        self.updated_at = datetime.now()

        # 同步到记忆系统
        if sync_memory:
            _sync_to_memory(role, content)

        return message

    def add_user_message(self, content: str, image_path: str = None) -> Message:
        """添加用户消息"""
        return self.add_message("user", content, image_path)

    def add_assistant_message(self, content: str) -> Message:
        """添加助手消息"""
        return self.add_message("assistant", content)

    def get_messages(self, include_system: bool = True) -> List[Dict[str, str]]:
        """获取消息列表（用于模型输入）"""
        messages = []

        if include_system and self.system_prompt:
            messages.append({"role": "system", "content": self.system_prompt})

        for msg in self.messages:
            messages.append({"role": msg.role, "content": msg.content})

        return messages

    def get_context(self, max_messages: int = 10, include_memory: bool = True) -> str:
        """
        获取对话上下文（文本形式）

        Args:
            max_messages: 最大消息数
            include_memory: 是否包含记忆系统中的相关记忆

        Returns:
            上下文字符串
        """
        context_parts = []

        # 取最近的消息
        recent_messages = self.messages[-max_messages:] if max_messages else self.messages

        for msg in recent_messages:
            role_name = "用户" if msg.role == "user" else "助手"
            context_parts.append(f"{role_name}: {msg.content}")

        context = "\n".join(context_parts)

        # 包含记忆系统的相关记忆
        if include_memory and recent_messages:
            # 用最后一条用户消息作为查询
            last_user_msg = None
            for msg in reversed(recent_messages):
                if msg.role == "user":
                    last_user_msg = msg.content
                    break

            if last_user_msg:
                memory_context = _get_memory_context(last_user_msg, limit=3)
                if memory_context:
                    context = memory_context + "\n\n" + context

        return context

    def clear(self):
        """清空对话"""
        self.messages = []
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "system_prompt": self.system_prompt,
            "messages": [msg.to_dict() for msg in self.messages],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Conversation":
        conv = cls(
            conversation_id=data["id"],
            system_prompt=data.get("system_prompt")
        )
        conv.messages = [Message.from_dict(m) for m in data.get("messages", [])]
        conv.created_at = datetime.fromisoformat(data["created_at"])
        conv.updated_at = datetime.fromisoformat(data["updated_at"])
        conv.metadata = data.get("metadata", {})
        return conv


class ConversationManager:
    """对话管理器"""

    def __init__(self, storage_dir: Path = None):
        self.storage_dir = storage_dir or Path.home() / ".edgeai_pro" / "conversations"
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.conversations: Dict[str, Conversation] = {}
        self.current_conversation: Optional[Conversation] = None

    def new_conversation(self, system_prompt: str = None) -> Conversation:
        """创建新对话（自动与记忆系统同步）"""
        conv = Conversation(system_prompt=system_prompt)
        self.conversations[conv.id] = conv
        self.current_conversation = conv

        # 在记忆系统中开始新会话
        memory = _get_memory()
        if memory:
            try:
                memory.start_conversation()
            except Exception:
                pass

        return conv

    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """获取指定对话"""
        if conversation_id in self.conversations:
            return self.conversations[conversation_id]

        # 尝试从存储加载
        file_path = self.storage_dir / f"{conversation_id}.json"
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                conv = Conversation.from_dict(data)
                self.conversations[conv.id] = conv
                return conv

        return None

    def get_or_create_conversation(self, conversation_id: str = None,
                                    system_prompt: str = None) -> Conversation:
        """获取或创建对话"""
        if conversation_id:
            conv = self.get_conversation(conversation_id)
            if conv:
                self.current_conversation = conv
                return conv

        return self.new_conversation(system_prompt)

    def set_current(self, conversation_id: str) -> Optional[Conversation]:
        """设置当前对话"""
        conv = self.get_conversation(conversation_id)
        if conv:
            self.current_conversation = conv
        return conv

    def get_current(self) -> Optional[Conversation]:
        """获取当前对话"""
        return self.current_conversation

    def save_conversation(self, conversation: Conversation = None):
        """保存对话到文件"""
        conv = conversation or self.current_conversation
        if not conv:
            return

        file_path = self.storage_dir / f"{conv.id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(conv.to_dict(), f, ensure_ascii=False, indent=2)

    def save_all(self):
        """保存所有对话"""
        for conv in self.conversations.values():
            self.save_conversation(conv)

    def list_conversations(self) -> List[Dict]:
        """列出所有对话"""
        conversations = []

        # 内存中的对话
        for conv in self.conversations.values():
            conversations.append({
                "id": conv.id,
                "created_at": conv.created_at,
                "updated_at": conv.updated_at,
                "message_count": len(conv.messages)
            })

        # 存储中的对话
        for file_path in self.storage_dir.glob("*.json"):
            conv_id = file_path.stem
            if conv_id not in self.conversations:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        conversations.append({
                            "id": data["id"],
                            "created_at": datetime.fromisoformat(data["created_at"]),
                            "updated_at": datetime.fromisoformat(data["updated_at"]),
                            "message_count": len(data.get("messages", []))
                        })
                except Exception:
                    pass

        # 按更新时间排序
        conversations.sort(key=lambda x: x["updated_at"], reverse=True)
        return conversations

    def delete_conversation(self, conversation_id: str):
        """删除对话"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]

        file_path = self.storage_dir / f"{conversation_id}.json"
        if file_path.exists():
            file_path.unlink()

        if self.current_conversation and self.current_conversation.id == conversation_id:
            self.current_conversation = None


# 全局对话管理器实例
_manager: Optional[ConversationManager] = None


def get_manager() -> ConversationManager:
    """获取对话管理器实例"""
    global _manager
    if _manager is None:
        _manager = ConversationManager()
    return _manager


if __name__ == "__main__":
    # 测试
    manager = get_manager()

    # 创建新对话
    conv = manager.new_conversation(system_prompt="你是一个有帮助的助手。")

    # 添加消息
    conv.add_user_message("你好！")
    conv.add_assistant_message("你好！有什么我可以帮助你的吗？")

    # 保存
    manager.save_conversation()

    print(f"对话 ID: {conv.id}")
    print(f"消息数: {len(conv.messages)}")
