"""
EdgeAI Pro - 多模态记忆系统

核心功能：
1. 长期记忆 (Long-term Memory) - 跨会话的持久化记忆
2. 工作记忆 (Working Memory) - 当前任务上下文
3. 情景记忆 (Episodic Memory) - 图片、文档的语义索引
4. 语义记忆 (Semantic Memory) - 知识与概念存储
5. 记忆检索 - 基于相似度的智能检索

创新点：
- 多层次记忆架构，模拟人类记忆系统
- 端侧向量检索，保护隐私
- 自动记忆整合与遗忘机制
- 多模态内容统一索引
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import time
import threading
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional, Tuple, Union

from PIL import Image
import io
import base64


class MemoryType(Enum):
    """记忆类型"""
    LONG_TERM = "long_term"       # 长期记忆
    WORKING = "working"           # 工作记忆
    EPISODIC = "episodic"         # 情景记忆
    SEMANTIC = "semantic"         # 语义记忆


class ContentType(Enum):
    """内容类型"""
    TEXT = "text"
    IMAGE = "image"
    DOCUMENT = "document"
    CONVERSATION = "conversation"
    TASK = "task"


class MemoryImportance(Enum):
    """记忆重要性"""
    CRITICAL = 5    # 关键记忆，永不遗忘
    HIGH = 4        # 高重要性
    MEDIUM = 3      # 中等重要性
    LOW = 2         # 低重要性
    TRIVIAL = 1     # 琐碎记忆，可优先遗忘


@dataclass
class MemoryItem:
    """记忆项"""
    id: str
    content: str                              # 文本内容或描述
    content_type: ContentType
    memory_type: MemoryType
    importance: MemoryImportance = MemoryImportance.MEDIUM

    # 时间信息
    created_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    access_count: int = 0

    # 向量嵌入
    embedding: Optional[List[float]] = None

    # 关联数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    related_ids: List[str] = field(default_factory=list)

    # 多模态数据（Base64编码）
    image_data: Optional[str] = None
    document_path: Optional[str] = None

    # 记忆强度（用于遗忘曲线）
    strength: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "content": self.content,
            "content_type": self.content_type.value,
            "memory_type": self.memory_type.value,
            "importance": self.importance.value,
            "created_at": self.created_at,
            "last_accessed": self.last_accessed,
            "access_count": self.access_count,
            "metadata": self.metadata,
            "tags": self.tags,
            "related_ids": self.related_ids,
            "strength": self.strength,
            "document_path": self.document_path
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemoryItem":
        return cls(
            id=data["id"],
            content=data["content"],
            content_type=ContentType(data["content_type"]),
            memory_type=MemoryType(data["memory_type"]),
            importance=MemoryImportance(data.get("importance", 3)),
            created_at=data.get("created_at", time.time()),
            last_accessed=data.get("last_accessed", time.time()),
            access_count=data.get("access_count", 0),
            metadata=data.get("metadata", {}),
            tags=data.get("tags", []),
            related_ids=data.get("related_ids", []),
            strength=data.get("strength", 1.0),
            document_path=data.get("document_path")
        )

    def decay(self, time_factor: float = 0.01) -> None:
        """记忆衰减（遗忘曲线）"""
        time_elapsed = time.time() - self.last_accessed
        hours_elapsed = time_elapsed / 3600
        # 艾宾浩斯遗忘曲线简化版
        self.strength = self.strength * (1 / (1 + time_factor * hours_elapsed))

    def reinforce(self, boost: float = 0.2) -> None:
        """强化记忆（被访问时）"""
        self.access_count += 1
        self.last_accessed = time.time()
        self.strength = min(1.0, self.strength + boost)


@dataclass
class ConversationTurn:
    """对话轮次"""
    role: str                  # user / assistant / system
    content: str
    timestamp: float = field(default_factory=time.time)
    image: Optional[str] = None  # Base64
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Session:
    """会话"""
    id: str
    created_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)
    turns: List[ConversationTurn] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    summary: Optional[str] = None


class BaseMemory(ABC):
    """记忆基类"""

    @abstractmethod
    def add(self, item: MemoryItem) -> str:
        """添加记忆"""
        pass

    @abstractmethod
    def get(self, item_id: str) -> Optional[MemoryItem]:
        """获取记忆"""
        pass

    @abstractmethod
    def search(self, query: str, limit: int = 10) -> List[MemoryItem]:
        """搜索记忆"""
        pass

    @abstractmethod
    def delete(self, item_id: str) -> bool:
        """删除记忆"""
        pass

    @abstractmethod
    def clear(self) -> None:
        """清空记忆"""
        pass


class WorkingMemory(BaseMemory):
    """
    工作记忆

    特点：
    - 容量有限（模拟人类工作记忆的7±2项限制）
    - 快速访问
    - 会话结束后可选择性保存到长期记忆
    """

    def __init__(self, capacity: int = 10):
        self.capacity = capacity
        self._items: deque = deque(maxlen=capacity)
        self._index: Dict[str, MemoryItem] = {}
        self._current_task: Optional[str] = None
        self._context: Dict[str, Any] = {}
        self._lock = threading.Lock()

    def add(self, item: MemoryItem) -> str:
        """添加到工作记忆"""
        item.memory_type = MemoryType.WORKING

        with self._lock:
            # 如果已存在，更新
            if item.id in self._index:
                self._index[item.id] = item
                return item.id

            # 容量检查
            if len(self._items) >= self.capacity:
                # 移除最旧的低重要性记忆
                removed = self._items.popleft()
                if removed.id in self._index:
                    del self._index[removed.id]

            self._items.append(item)
            self._index[item.id] = item
            return item.id

    def get(self, item_id: str) -> Optional[MemoryItem]:
        with self._lock:
            item = self._index.get(item_id)
            if item:
                item.reinforce()
            return item

    def search(self, query: str, limit: int = 5) -> List[MemoryItem]:
        """简单的关键词搜索"""
        query_lower = query.lower()
        results = []

        with self._lock:
            for item in self._items:
                if query_lower in item.content.lower():
                    item.reinforce(0.1)
                    results.append(item)

        return results[:limit]

    def delete(self, item_id: str) -> bool:
        with self._lock:
            if item_id in self._index:
                del self._index[item_id]
                self._items = deque(
                    [i for i in self._items if i.id != item_id],
                    maxlen=self.capacity
                )
                return True
            return False

    def clear(self) -> None:
        with self._lock:
            self._items.clear()
            self._index.clear()
            self._context.clear()

    def set_context(self, key: str, value: Any) -> None:
        """设置上下文"""
        self._context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """获取上下文"""
        return self._context.get(key, default)

    def get_all(self) -> List[MemoryItem]:
        """获取所有工作记忆"""
        with self._lock:
            return list(self._items)

    def to_context_string(self) -> str:
        """将工作记忆转为上下文字符串"""
        parts = []
        for item in self._items:
            parts.append(f"- {item.content[:200]}")
        return "\n".join(parts) if parts else ""


class LongTermMemory(BaseMemory):
    """
    长期记忆

    特点：
    - 持久化存储
    - 支持向量相似度搜索
    - 自动遗忘机制
    """

    def __init__(self, storage_path: str = None, embedding_engine=None):
        self.storage_path = storage_path or self._default_storage_path()
        self._embedding_engine = embedding_engine
        self._items: Dict[str, MemoryItem] = {}
        self._embeddings: Dict[str, List[float]] = {}
        self._lock = threading.Lock()

        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _default_storage_path(self) -> str:
        base = Path.home() / ".edgeai_pro" / "memory"
        base.mkdir(parents=True, exist_ok=True)
        return str(base / "long_term.json")

    def add(self, item: MemoryItem) -> str:
        """添加到长期记忆"""
        item.memory_type = MemoryType.LONG_TERM

        # 生成嵌入向量
        if self._embedding_engine and item.embedding is None:
            try:
                item.embedding = self._get_embedding(item.content)
            except Exception:
                pass

        with self._lock:
            self._items[item.id] = item
            if item.embedding:
                self._embeddings[item.id] = item.embedding
            self._save()

        return item.id

    def get(self, item_id: str) -> Optional[MemoryItem]:
        with self._lock:
            item = self._items.get(item_id)
            if item:
                item.reinforce()
                self._save()
            return item

    def search(self, query: str, limit: int = 10) -> List[MemoryItem]:
        """搜索记忆（支持向量相似度）"""
        results = []

        # 尝试向量搜索
        if self._embedding_engine and self._embeddings:
            try:
                query_embedding = self._get_embedding(query)
                similarities = []

                with self._lock:
                    for item_id, embedding in self._embeddings.items():
                        sim = self._cosine_similarity(query_embedding, embedding)
                        similarities.append((item_id, sim))

                similarities.sort(key=lambda x: x[1], reverse=True)

                for item_id, sim in similarities[:limit]:
                    item = self._items.get(item_id)
                    if item and sim > 0.3:  # 相似度阈值
                        item.reinforce(0.1)
                        results.append(item)

                if results:
                    self._save()
                    return results
            except Exception:
                pass

        # 降级为关键词搜索
        query_lower = query.lower()
        with self._lock:
            for item in self._items.values():
                if query_lower in item.content.lower():
                    results.append(item)

        # 按重要性和访问频率排序
        results.sort(key=lambda x: (x.importance.value, x.access_count), reverse=True)
        return results[:limit]

    def search_by_tags(self, tags: List[str], limit: int = 10) -> List[MemoryItem]:
        """按标签搜索"""
        results = []
        tag_set = set(t.lower() for t in tags)

        with self._lock:
            for item in self._items.values():
                item_tags = set(t.lower() for t in item.tags)
                if tag_set & item_tags:  # 有交集
                    results.append(item)

        results.sort(key=lambda x: len(set(t.lower() for t in x.tags) & tag_set), reverse=True)
        return results[:limit]

    def delete(self, item_id: str) -> bool:
        with self._lock:
            if item_id in self._items:
                del self._items[item_id]
                self._embeddings.pop(item_id, None)
                self._save()
                return True
            return False

    def clear(self) -> None:
        with self._lock:
            self._items.clear()
            self._embeddings.clear()
            self._save()

    def apply_decay(self) -> int:
        """应用记忆衰减"""
        decayed_count = 0

        with self._lock:
            for item in self._items.values():
                old_strength = item.strength
                item.decay()
                if item.strength < old_strength:
                    decayed_count += 1

            self._save()

        return decayed_count

    def forget_weak_memories(self, threshold: float = 0.1,
                             protect_important: bool = True) -> int:
        """遗忘弱记忆"""
        forgotten_count = 0
        to_delete = []

        with self._lock:
            for item_id, item in self._items.items():
                if item.strength < threshold:
                    if protect_important and item.importance.value >= MemoryImportance.HIGH.value:
                        continue
                    to_delete.append(item_id)

            for item_id in to_delete:
                del self._items[item_id]
                self._embeddings.pop(item_id, None)
                forgotten_count += 1

            if forgotten_count > 0:
                self._save()

        return forgotten_count

    def _get_embedding(self, text: str) -> List[float]:
        """获取文本嵌入向量"""
        if self._embedding_engine:
            return self._embedding_engine.encode(text)

        # 简单的词袋向量（降级方案）
        words = text.lower().split()
        # 使用固定维度的简单哈希向量
        dim = 128
        vector = [0.0] * dim
        for word in words:
            idx = hash(word) % dim
            vector[idx] += 1.0

        # 归一化
        norm = sum(v * v for v in vector) ** 0.5
        if norm > 0:
            vector = [v / norm for v in vector]

        return vector

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """计算余弦相似度"""
        if len(a) != len(b):
            return 0.0

        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = sum(x * x for x in a) ** 0.5
        norm_b = sum(x * x for x in b) ** 0.5

        if norm_a == 0 or norm_b == 0:
            return 0.0

        return dot_product / (norm_a * norm_b)

    def _save(self) -> None:
        """保存到文件"""
        data = {
            "items": {k: v.to_dict() for k, v in self._items.items()},
            "embeddings": self._embeddings
        }
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load(self) -> None:
        """从文件加载"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                for item_id, item_data in data.get("items", {}).items():
                    self._items[item_id] = MemoryItem.from_dict(item_data)

                self._embeddings = data.get("embeddings", {})
        except Exception:
            pass

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        with self._lock:
            type_counts = {}
            importance_counts = {}
            total_strength = 0

            for item in self._items.values():
                ct = item.content_type.value
                type_counts[ct] = type_counts.get(ct, 0) + 1

                imp = item.importance.value
                importance_counts[imp] = importance_counts.get(imp, 0) + 1

                total_strength += item.strength

            return {
                "total_items": len(self._items),
                "total_embeddings": len(self._embeddings),
                "content_types": type_counts,
                "importance_distribution": importance_counts,
                "avg_strength": total_strength / len(self._items) if self._items else 0
            }


class EpisodicMemory(BaseMemory):
    """
    情景记忆

    特点：
    - 存储具体的经历和事件
    - 包含时间、地点、情境信息
    - 支持多模态内容（图片、文档）
    """

    def __init__(self, storage_path: str = None):
        self.storage_path = storage_path or self._default_storage_path()
        self._episodes: Dict[str, MemoryItem] = {}
        self._sessions: Dict[str, Session] = {}
        self._current_session: Optional[Session] = None
        self._lock = threading.Lock()

        Path(self.storage_path).parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _default_storage_path(self) -> str:
        base = Path.home() / ".edgeai_pro" / "memory"
        base.mkdir(parents=True, exist_ok=True)
        return str(base / "episodic.json")

    def start_session(self) -> Session:
        """开始新会话"""
        session_id = hashlib.md5(f"{time.time()}".encode()).hexdigest()[:12]
        session = Session(id=session_id)

        with self._lock:
            self._sessions[session_id] = session
            self._current_session = session
            self._save()

        return session

    def end_session(self, summarize: bool = True) -> Optional[str]:
        """结束当前会话"""
        if self._current_session is None:
            return None

        session = self._current_session

        # 生成会话摘要
        if summarize and session.turns:
            session.summary = self._generate_session_summary(session)

        # 将会话转为情景记忆
        episode = MemoryItem(
            id=f"session_{session.id}",
            content=session.summary or self._turns_to_text(session.turns),
            content_type=ContentType.CONVERSATION,
            memory_type=MemoryType.EPISODIC,
            importance=self._estimate_importance(session),
            metadata={
                "session_id": session.id,
                "turn_count": len(session.turns),
                "duration": time.time() - session.created_at
            }
        )

        with self._lock:
            self._episodes[episode.id] = episode
            self._current_session = None
            self._save()

        return episode.id

    def add_turn(self, role: str, content: str, image: Image.Image = None) -> None:
        """添加对话轮次"""
        if self._current_session is None:
            self.start_session()

        turn = ConversationTurn(
            role=role,
            content=content,
            image=self._image_to_base64(image) if image else None
        )

        with self._lock:
            self._current_session.turns.append(turn)
            self._current_session.last_active = time.time()

    def add(self, item: MemoryItem) -> str:
        """添加情景记忆"""
        item.memory_type = MemoryType.EPISODIC

        with self._lock:
            self._episodes[item.id] = item
            self._save()

        return item.id

    def add_image_memory(self, image: Image.Image, description: str,
                         tags: List[str] = None) -> str:
        """添加图片记忆"""
        item_id = hashlib.md5(f"{time.time()}{description}".encode()).hexdigest()[:12]

        item = MemoryItem(
            id=item_id,
            content=description,
            content_type=ContentType.IMAGE,
            memory_type=MemoryType.EPISODIC,
            image_data=self._image_to_base64(image),
            tags=tags or []
        )

        return self.add(item)

    def add_document_memory(self, document_path: str, summary: str,
                           tags: List[str] = None) -> str:
        """添加文档记忆"""
        item_id = hashlib.md5(f"{document_path}{time.time()}".encode()).hexdigest()[:12]

        item = MemoryItem(
            id=item_id,
            content=summary,
            content_type=ContentType.DOCUMENT,
            memory_type=MemoryType.EPISODIC,
            document_path=document_path,
            tags=tags or [],
            metadata={"original_path": document_path}
        )

        return self.add(item)

    def get(self, item_id: str) -> Optional[MemoryItem]:
        with self._lock:
            item = self._episodes.get(item_id)
            if item:
                item.reinforce()
            return item

    def search(self, query: str, limit: int = 10) -> List[MemoryItem]:
        """搜索情景记忆"""
        query_lower = query.lower()
        results = []

        with self._lock:
            for item in self._episodes.values():
                score = 0
                if query_lower in item.content.lower():
                    score += 2
                for tag in item.tags:
                    if query_lower in tag.lower():
                        score += 1

                if score > 0:
                    results.append((item, score))

        results.sort(key=lambda x: (x[1], x[0].last_accessed), reverse=True)
        return [r[0] for r in results[:limit]]

    def search_by_time_range(self, start_time: float, end_time: float) -> List[MemoryItem]:
        """按时间范围搜索"""
        results = []

        with self._lock:
            for item in self._episodes.values():
                if start_time <= item.created_at <= end_time:
                    results.append(item)

        results.sort(key=lambda x: x.created_at, reverse=True)
        return results

    def get_recent_sessions(self, limit: int = 10) -> List[Session]:
        """获取最近的会话"""
        with self._lock:
            sessions = list(self._sessions.values())

        sessions.sort(key=lambda x: x.last_active, reverse=True)
        return sessions[:limit]

    def get_current_context(self, max_turns: int = 10) -> List[Dict[str, str]]:
        """获取当前会话上下文"""
        if self._current_session is None:
            return []

        turns = self._current_session.turns[-max_turns:]
        return [{"role": t.role, "content": t.content} for t in turns]

    def delete(self, item_id: str) -> bool:
        with self._lock:
            if item_id in self._episodes:
                del self._episodes[item_id]
                self._save()
                return True
            return False

    def clear(self) -> None:
        with self._lock:
            self._episodes.clear()
            self._sessions.clear()
            self._current_session = None
            self._save()

    def _generate_session_summary(self, session: Session) -> str:
        """生成会话摘要"""
        if not session.turns:
            return ""

        # 简单摘要：提取用户问题
        user_questions = [t.content for t in session.turns if t.role == "user"]
        if user_questions:
            return f"会话主题：{user_questions[0][:100]}... (共{len(session.turns)}轮对话)"
        return f"会话，共{len(session.turns)}轮对话"

    def _turns_to_text(self, turns: List[ConversationTurn]) -> str:
        """将对话轮次转为文本"""
        parts = []
        for turn in turns[:10]:  # 限制长度
            role_name = "用户" if turn.role == "user" else "助手"
            parts.append(f"{role_name}: {turn.content[:200]}")
        return "\n".join(parts)

    def _estimate_importance(self, session: Session) -> MemoryImportance:
        """估计会话重要性"""
        if len(session.turns) > 10:
            return MemoryImportance.HIGH
        elif len(session.turns) > 5:
            return MemoryImportance.MEDIUM
        else:
            return MemoryImportance.LOW

    def _image_to_base64(self, image: Image.Image) -> str:
        """将图像转为Base64"""
        if image is None:
            return ""
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode()

    def _save(self) -> None:
        data = {
            "episodes": {k: v.to_dict() for k, v in self._episodes.items()},
            "sessions": {
                k: {
                    "id": v.id,
                    "created_at": v.created_at,
                    "last_active": v.last_active,
                    "summary": v.summary,
                    "turn_count": len(v.turns)
                }
                for k, v in self._sessions.items()
            }
        }
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load(self) -> None:
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                for item_id, item_data in data.get("episodes", {}).items():
                    self._episodes[item_id] = MemoryItem.from_dict(item_data)

                for session_id, session_data in data.get("sessions", {}).items():
                    self._sessions[session_id] = Session(
                        id=session_data["id"],
                        created_at=session_data.get("created_at", time.time()),
                        last_active=session_data.get("last_active", time.time()),
                        summary=session_data.get("summary")
                    )
        except Exception:
            pass


class MemorySystem:
    """
    统一记忆系统

    整合长期记忆、工作记忆、情景记忆，提供统一接口
    """

    def __init__(self, user_id: str = "default", storage_dir: str = None):
        """
        初始化记忆系统

        Args:
            user_id: 用户ID
            storage_dir: 存储目录
        """
        self.user_id = user_id
        self.storage_dir = storage_dir or str(Path.home() / ".edgeai_pro" / "memory" / user_id)
        Path(self.storage_dir).mkdir(parents=True, exist_ok=True)

        # 初始化各类记忆
        self.working = WorkingMemory(capacity=10)
        self.long_term = LongTermMemory(
            storage_path=os.path.join(self.storage_dir, "long_term.json")
        )
        self.episodic = EpisodicMemory(
            storage_path=os.path.join(self.storage_dir, "episodic.json")
        )

        # 嵌入引擎（可选）
        self._embedding_engine = None

    def set_embedding_engine(self, engine) -> None:
        """设置嵌入引擎"""
        self._embedding_engine = engine
        self.long_term._embedding_engine = engine

    def remember(self, content: str, content_type: ContentType = ContentType.TEXT,
                 importance: MemoryImportance = MemoryImportance.MEDIUM,
                 tags: List[str] = None, to_long_term: bool = True) -> str:
        """
        记住内容

        Args:
            content: 要记住的内容
            content_type: 内容类型
            importance: 重要性
            tags: 标签
            to_long_term: 是否存入长期记忆

        Returns:
            记忆ID
        """
        item_id = hashlib.md5(f"{time.time()}{content}".encode()).hexdigest()[:12]

        item = MemoryItem(
            id=item_id,
            content=content,
            content_type=content_type,
            memory_type=MemoryType.WORKING,
            importance=importance,
            tags=tags or []
        )

        # 先加入工作记忆
        self.working.add(item)

        # 根据需要加入长期记忆
        if to_long_term:
            item.memory_type = MemoryType.LONG_TERM
            self.long_term.add(item)

        return item_id

    def recall(self, query: str, limit: int = 10,
               include_working: bool = True,
               include_long_term: bool = True,
               include_episodic: bool = True) -> List[MemoryItem]:
        """
        回忆相关内容

        Args:
            query: 查询内容
            limit: 返回数量限制
            include_working: 是否包含工作记忆
            include_long_term: 是否包含长期记忆
            include_episodic: 是否包含情景记忆

        Returns:
            相关记忆列表
        """
        results = []

        if include_working:
            results.extend(self.working.search(query, limit))

        if include_long_term:
            results.extend(self.long_term.search(query, limit))

        if include_episodic:
            results.extend(self.episodic.search(query, limit))

        # 去重并排序
        seen_ids = set()
        unique_results = []
        for item in results:
            if item.id not in seen_ids:
                seen_ids.add(item.id)
                unique_results.append(item)

        # 按相关度和重要性排序
        unique_results.sort(
            key=lambda x: (x.importance.value, x.strength, x.access_count),
            reverse=True
        )

        return unique_results[:limit]

    def forget(self, item_id: str) -> bool:
        """
        遗忘特定记忆

        Returns:
            是否成功遗忘
        """
        success = False
        success = self.working.delete(item_id) or success
        success = self.long_term.delete(item_id) or success
        success = self.episodic.delete(item_id) or success
        return success

    def consolidate(self) -> Dict[str, int]:
        """
        记忆整合（将工作记忆中重要的内容转移到长期记忆）

        Returns:
            整合统计
        """
        consolidated = 0
        items = self.working.get_all()

        for item in items:
            # 根据访问次数和重要性决定是否整合
            if item.access_count >= 2 or item.importance.value >= MemoryImportance.HIGH.value:
                item.memory_type = MemoryType.LONG_TERM
                self.long_term.add(item)
                consolidated += 1

        return {"consolidated": consolidated}

    def apply_forgetting_curve(self) -> Dict[str, int]:
        """
        应用遗忘曲线

        Returns:
            遗忘统计
        """
        decayed = self.long_term.apply_decay()
        forgotten = self.long_term.forget_weak_memories(threshold=0.1)

        return {
            "decayed": decayed,
            "forgotten": forgotten
        }

    def get_context_for_prompt(self, query: str, max_items: int = 5) -> str:
        """
        获取用于提示词的上下文

        Args:
            query: 当前查询
            max_items: 最大记忆条数

        Returns:
            格式化的上下文字符串
        """
        # 获取相关记忆
        memories = self.recall(query, limit=max_items)

        if not memories:
            return ""

        parts = ["【相关记忆】"]
        for i, item in enumerate(memories, 1):
            parts.append(f"{i}. {item.content[:200]}")

        return "\n".join(parts)

    def start_conversation(self) -> str:
        """开始新对话"""
        session = self.episodic.start_session()
        return session.id

    def add_message(self, role: str, content: str, image: Image.Image = None) -> None:
        """添加对话消息"""
        self.episodic.add_turn(role, content, image)

        # 同时加入工作记忆
        if role == "user":
            self.remember(content, ContentType.TEXT, MemoryImportance.MEDIUM, to_long_term=False)

    def end_conversation(self) -> Optional[str]:
        """结束对话"""
        return self.episodic.end_session()

    def get_conversation_context(self, max_turns: int = 10) -> List[Dict[str, str]]:
        """获取对话上下文"""
        return self.episodic.get_current_context(max_turns)

    def get_stats(self) -> Dict[str, Any]:
        """获取记忆系统统计"""
        return {
            "working_memory": {
                "count": len(self.working.get_all()),
                "capacity": self.working.capacity
            },
            "long_term_memory": self.long_term.get_stats(),
            "episodic_memory": {
                "episodes": len(self.episodic._episodes),
                "sessions": len(self.episodic._sessions)
            }
        }

    def export_memories(self, filepath: str = None) -> Dict[str, Any]:
        """导出所有记忆"""
        data = {
            "user_id": self.user_id,
            "exported_at": time.time(),
            "stats": self.get_stats(),
            "working": [item.to_dict() for item in self.working.get_all()],
            "long_term": [item.to_dict() for item in self.long_term._items.values()],
            "episodic": [item.to_dict() for item in self.episodic._episodes.values()]
        }

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

        return data


# 全局实例
_global_memory: Optional[MemorySystem] = None


def get_memory_system(user_id: str = "default") -> MemorySystem:
    """获取记忆系统实例"""
    global _global_memory
    if _global_memory is None or _global_memory.user_id != user_id:
        _global_memory = MemorySystem(user_id)
    return _global_memory


def remember(content: str, **kwargs) -> str:
    """便捷的记忆函数"""
    return get_memory_system().remember(content, **kwargs)


def recall(query: str, **kwargs) -> List[MemoryItem]:
    """便捷的回忆函数"""
    return get_memory_system().recall(query, **kwargs)
