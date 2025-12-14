"""
EdgeAI Pro - 增量学习与个性化适配系统

核心功能：
1. 用户画像构建 - 分析用户行为和偏好
2. 提示词自适应优化 - 根据反馈优化prompt
3. 个人知识图谱 - 构建用户专属知识库
4. 本地增量学习 - 基于反馈的模型适配
5. 偏好预测 - 预测用户需求

创新点：
- 端侧隐私保护的个性化学习
- 无需云端的本地适配能力
- 反馈驱动的持续优化
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import threading


class FeedbackType(Enum):
    """反馈类型"""
    POSITIVE = "positive"       # 正面反馈（点赞、采纳）
    NEGATIVE = "negative"       # 负面反馈（点踩、重新生成）
    EDIT = "edit"              # 用户编辑了输出
    COPY = "copy"              # 用户复制了内容
    REGENERATE = "regenerate"  # 用户要求重新生成
    IGNORE = "ignore"          # 用户忽略了输出


class PreferenceCategory(Enum):
    """偏好分类"""
    STYLE = "style"            # 输出风格偏好
    LENGTH = "length"          # 长度偏好
    DETAIL = "detail"          # 详细程度偏好
    LANGUAGE = "language"      # 语言偏好
    DOMAIN = "domain"          # 领域偏好
    FORMAT = "format"          # 格式偏好


@dataclass
class UserFeedback:
    """用户反馈记录"""
    id: str
    timestamp: float
    feature_key: str
    input_text: str
    output_text: str
    feedback_type: FeedbackType
    user_correction: Optional[str] = None  # 用户修正的内容
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class UserPreference:
    """用户偏好"""
    category: PreferenceCategory
    key: str
    value: Any
    confidence: float = 0.5    # 置信度 0-1
    sample_count: int = 0      # 样本数量
    last_updated: float = field(default_factory=time.time)


@dataclass
class UserProfile:
    """用户画像"""
    user_id: str
    created_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)

    # 使用统计
    total_interactions: int = 0
    feature_usage: Dict[str, int] = field(default_factory=dict)
    daily_active_count: Dict[str, int] = field(default_factory=dict)

    # 偏好
    preferences: Dict[str, UserPreference] = field(default_factory=dict)

    # 领域专长
    domain_expertise: Dict[str, float] = field(default_factory=dict)

    # 常用提示词模式
    prompt_patterns: List[str] = field(default_factory=list)

    # 反馈历史摘要
    positive_feedback_rate: float = 0.5
    avg_output_length_preference: int = 500

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "created_at": self.created_at,
            "last_active": self.last_active,
            "total_interactions": self.total_interactions,
            "feature_usage": self.feature_usage,
            "preferences": {k: v.__dict__ for k, v in self.preferences.items()},
            "domain_expertise": self.domain_expertise,
            "positive_feedback_rate": self.positive_feedback_rate,
            "avg_output_length_preference": self.avg_output_length_preference
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserProfile":
        profile = cls(user_id=data["user_id"])
        profile.created_at = data.get("created_at", time.time())
        profile.last_active = data.get("last_active", time.time())
        profile.total_interactions = data.get("total_interactions", 0)
        profile.feature_usage = data.get("feature_usage", {})
        profile.domain_expertise = data.get("domain_expertise", {})
        profile.positive_feedback_rate = data.get("positive_feedback_rate", 0.5)
        profile.avg_output_length_preference = data.get("avg_output_length_preference", 500)
        return profile


@dataclass
class KnowledgeNode:
    """知识节点"""
    id: str
    content: str
    node_type: str           # concept, entity, fact, etc.
    source: str              # 来源（用户输入、AI输出、文档等）
    created_at: float = field(default_factory=time.time)
    access_count: int = 0
    last_accessed: float = field(default_factory=time.time)
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class KnowledgeEdge:
    """知识边（关系）"""
    source_id: str
    target_id: str
    relation_type: str       # related_to, is_a, part_of, etc.
    weight: float = 1.0
    created_at: float = field(default_factory=time.time)


class PersonalKnowledgeGraph:
    """
    个人知识图谱

    功能：
    1. 从交互中提取知识
    2. 构建知识关联网络
    3. 支持知识检索和推理
    4. 知识遗忘机制
    """

    def __init__(self, storage_path: str = None):
        """
        初始化知识图谱

        Args:
            storage_path: 存储路径
        """
        self.storage_path = storage_path or self._default_storage_path()
        self._nodes: Dict[str, KnowledgeNode] = {}
        self._edges: List[KnowledgeEdge] = []
        self._index: Dict[str, Set[str]] = defaultdict(set)  # keyword -> node_ids
        self._lock = threading.Lock()

        self._load()

    def _default_storage_path(self) -> str:
        """默认存储路径"""
        base = Path.home() / ".edgeai_pro" / "knowledge"
        base.mkdir(parents=True, exist_ok=True)
        return str(base / "knowledge_graph.json")

    def add_node(self, content: str, node_type: str = "fact",
                 source: str = "user", metadata: Dict = None) -> KnowledgeNode:
        """添加知识节点"""
        node_id = self._generate_id(content)

        with self._lock:
            if node_id in self._nodes:
                # 更新已有节点
                self._nodes[node_id].access_count += 1
                self._nodes[node_id].last_accessed = time.time()
                return self._nodes[node_id]

            node = KnowledgeNode(
                id=node_id,
                content=content,
                node_type=node_type,
                source=source,
                metadata=metadata or {}
            )
            self._nodes[node_id] = node

            # 更新索引
            for keyword in self._extract_keywords(content):
                self._index[keyword.lower()].add(node_id)

            self._save()
            return node

    def add_edge(self, source_content: str, target_content: str,
                 relation_type: str = "related_to", weight: float = 1.0) -> Optional[KnowledgeEdge]:
        """添加知识关系"""
        source_id = self._generate_id(source_content)
        target_id = self._generate_id(target_content)

        if source_id not in self._nodes or target_id not in self._nodes:
            return None

        with self._lock:
            edge = KnowledgeEdge(
                source_id=source_id,
                target_id=target_id,
                relation_type=relation_type,
                weight=weight
            )
            self._edges.append(edge)
            self._save()
            return edge

    def search(self, query: str, limit: int = 10) -> List[KnowledgeNode]:
        """搜索相关知识"""
        keywords = self._extract_keywords(query)
        candidates: Dict[str, float] = {}

        with self._lock:
            for keyword in keywords:
                for node_id in self._index.get(keyword.lower(), set()):
                    candidates[node_id] = candidates.get(node_id, 0) + 1

            # 按相关度排序
            sorted_ids = sorted(candidates.keys(), key=lambda x: candidates[x], reverse=True)

            results = []
            for node_id in sorted_ids[:limit]:
                node = self._nodes.get(node_id)
                if node:
                    node.access_count += 1
                    node.last_accessed = time.time()
                    results.append(node)

            return results

    def get_related(self, content: str, depth: int = 1) -> List[KnowledgeNode]:
        """获取相关知识（基于图关系）"""
        node_id = self._generate_id(content)

        with self._lock:
            if node_id not in self._nodes:
                return []

            visited = {node_id}
            current_level = {node_id}

            for _ in range(depth):
                next_level = set()
                for nid in current_level:
                    for edge in self._edges:
                        if edge.source_id == nid and edge.target_id not in visited:
                            next_level.add(edge.target_id)
                        elif edge.target_id == nid and edge.source_id not in visited:
                            next_level.add(edge.source_id)
                visited.update(next_level)
                current_level = next_level

            return [self._nodes[nid] for nid in visited - {node_id} if nid in self._nodes]

    def extract_knowledge(self, text: str, model_engine=None) -> List[KnowledgeNode]:
        """从文本中提取知识"""
        nodes = []

        # 简单的实体提取（可以用模型增强）
        if model_engine:
            try:
                prompt = f"""请从以下文本中提取关键知识点，以JSON数组格式返回：
文本：{text[:1000]}

返回格式：
[{{"content": "知识点内容", "type": "concept/entity/fact"}}]"""

                response = model_engine.generate(prompt)
                # 解析JSON
                json_start = response.find('[')
                json_end = response.rfind(']') + 1
                if json_start >= 0 and json_end > json_start:
                    items = json.loads(response[json_start:json_end])
                    for item in items:
                        node = self.add_node(
                            content=item.get("content", ""),
                            node_type=item.get("type", "fact"),
                            source="extraction"
                        )
                        nodes.append(node)
            except Exception:
                pass

        # 备选：基于规则的简单提取
        if not nodes:
            # 提取可能的实体（大写开头的词组）
            import re
            entities = re.findall(r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*', text)
            for entity in set(entities):
                if len(entity) > 2:
                    node = self.add_node(entity, "entity", "rule_extraction")
                    nodes.append(node)

        return nodes

    def forget_old_knowledge(self, days_threshold: int = 30, min_access: int = 2) -> int:
        """遗忘机制：清理长期未访问的低价值知识"""
        threshold_time = time.time() - (days_threshold * 24 * 3600)
        removed_count = 0

        with self._lock:
            nodes_to_remove = []
            for node_id, node in self._nodes.items():
                if node.last_accessed < threshold_time and node.access_count < min_access:
                    nodes_to_remove.append(node_id)

            for node_id in nodes_to_remove:
                del self._nodes[node_id]
                # 清理相关边
                self._edges = [e for e in self._edges
                              if e.source_id != node_id and e.target_id != node_id]
                # 清理索引
                for keyword in list(self._index.keys()):
                    self._index[keyword].discard(node_id)
                removed_count += 1

            if removed_count > 0:
                self._save()

        return removed_count

    def get_stats(self) -> Dict[str, Any]:
        """获取知识图谱统计"""
        with self._lock:
            type_counts = defaultdict(int)
            for node in self._nodes.values():
                type_counts[node.node_type] += 1

            return {
                "total_nodes": len(self._nodes),
                "total_edges": len(self._edges),
                "node_types": dict(type_counts),
                "index_size": len(self._index)
            }

    def _generate_id(self, content: str) -> str:
        """生成内容ID"""
        return hashlib.md5(content.encode()).hexdigest()[:12]

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单的分词（可以用更高级的NLP工具）
        import re
        words = re.findall(r'\w+', text.lower())
        # 过滤停用词和短词
        stopwords = {'的', '是', '在', '了', '和', '与', 'the', 'a', 'an', 'is', 'are', 'to', 'of'}
        return [w for w in words if len(w) > 1 and w not in stopwords]

    def _save(self) -> None:
        """保存到文件"""
        data = {
            "nodes": {k: v.__dict__ for k, v in self._nodes.items()},
            "edges": [e.__dict__ for e in self._edges]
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

                for node_id, node_data in data.get("nodes", {}).items():
                    node = KnowledgeNode(**{k: v for k, v in node_data.items()
                                           if k in KnowledgeNode.__dataclass_fields__})
                    self._nodes[node_id] = node
                    for keyword in self._extract_keywords(node.content):
                        self._index[keyword.lower()].add(node_id)

                for edge_data in data.get("edges", []):
                    edge = KnowledgeEdge(**{k: v for k, v in edge_data.items()
                                           if k in KnowledgeEdge.__dataclass_fields__})
                    self._edges.append(edge)
        except Exception:
            pass


class PromptOptimizer:
    """
    提示词优化器

    功能：
    1. 基于反馈学习优化提示词
    2. A/B测试不同提示词效果
    3. 个性化提示词调整
    """

    def __init__(self, storage_path: str = None):
        self.storage_path = storage_path or self._default_storage_path()
        self._prompt_variants: Dict[str, List[Dict]] = {}  # feature_key -> variants
        self._prompt_scores: Dict[str, Dict[str, float]] = {}  # feature_key -> {variant_id: score}
        self._lock = threading.Lock()

        self._load()

    def _default_storage_path(self) -> str:
        base = Path.home() / ".edgeai_pro" / "learning"
        base.mkdir(parents=True, exist_ok=True)
        return str(base / "prompt_optimizer.json")

    def add_variant(self, feature_key: str, variant_prompt: str,
                    description: str = "") -> str:
        """添加提示词变体"""
        variant_id = hashlib.md5(variant_prompt.encode()).hexdigest()[:8]

        with self._lock:
            if feature_key not in self._prompt_variants:
                self._prompt_variants[feature_key] = []

            self._prompt_variants[feature_key].append({
                "id": variant_id,
                "prompt": variant_prompt,
                "description": description,
                "created_at": time.time()
            })

            if feature_key not in self._prompt_scores:
                self._prompt_scores[feature_key] = {}
            self._prompt_scores[feature_key][variant_id] = 0.5  # 初始分数

            self._save()
            return variant_id

    def record_feedback(self, feature_key: str, variant_id: str,
                        feedback_type: FeedbackType) -> None:
        """记录反馈更新分数"""
        score_delta = {
            FeedbackType.POSITIVE: 0.1,
            FeedbackType.COPY: 0.05,
            FeedbackType.NEGATIVE: -0.1,
            FeedbackType.REGENERATE: -0.05,
            FeedbackType.EDIT: -0.02,
            FeedbackType.IGNORE: -0.01
        }.get(feedback_type, 0)

        with self._lock:
            if feature_key in self._prompt_scores and variant_id in self._prompt_scores[feature_key]:
                current = self._prompt_scores[feature_key][variant_id]
                new_score = max(0, min(1, current + score_delta))  # 限制在0-1
                self._prompt_scores[feature_key][variant_id] = new_score
                self._save()

    def get_best_variant(self, feature_key: str) -> Optional[str]:
        """获取最优提示词变体"""
        with self._lock:
            if feature_key not in self._prompt_scores:
                return None

            scores = self._prompt_scores[feature_key]
            if not scores:
                return None

            best_id = max(scores.keys(), key=lambda x: scores[x])

            # 查找对应的prompt
            for variant in self._prompt_variants.get(feature_key, []):
                if variant["id"] == best_id:
                    return variant["prompt"]

            return None

    def get_variant_stats(self, feature_key: str) -> List[Dict[str, Any]]:
        """获取变体统计"""
        with self._lock:
            variants = self._prompt_variants.get(feature_key, [])
            scores = self._prompt_scores.get(feature_key, {})

            return [
                {
                    "id": v["id"],
                    "description": v.get("description", ""),
                    "score": scores.get(v["id"], 0.5),
                    "created_at": v.get("created_at")
                }
                for v in variants
            ]

    def _save(self) -> None:
        data = {
            "variants": self._prompt_variants,
            "scores": self._prompt_scores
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
                self._prompt_variants = data.get("variants", {})
                self._prompt_scores = data.get("scores", {})
        except Exception:
            pass


class AdaptiveLearningEngine:
    """
    自适应学习引擎

    核心能力：
    1. 用户画像构建与更新
    2. 反馈驱动的学习
    3. 个性化输出调整
    4. 知识积累与应用
    """

    def __init__(self, user_id: str = "default", storage_dir: str = None):
        """
        初始化学习引擎

        Args:
            user_id: 用户ID
            storage_dir: 存储目录
        """
        self.user_id = user_id
        self.storage_dir = storage_dir or str(Path.home() / ".edgeai_pro" / "learning")
        Path(self.storage_dir).mkdir(parents=True, exist_ok=True)

        # 组件初始化
        self.profile = self._load_profile()
        self.knowledge_graph = PersonalKnowledgeGraph(
            os.path.join(self.storage_dir, f"kg_{user_id}.json")
        )
        self.prompt_optimizer = PromptOptimizer(
            os.path.join(self.storage_dir, f"prompts_{user_id}.json")
        )

        # 反馈历史
        self._feedback_history: List[UserFeedback] = []
        self._load_feedback_history()

        # 模型引擎引用
        self._model_engine = None

    def _load_profile(self) -> UserProfile:
        """加载用户画像"""
        profile_path = os.path.join(self.storage_dir, f"profile_{self.user_id}.json")
        try:
            if os.path.exists(profile_path):
                with open(profile_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return UserProfile.from_dict(data)
        except Exception:
            pass
        return UserProfile(user_id=self.user_id)

    def _save_profile(self) -> None:
        """保存用户画像"""
        profile_path = os.path.join(self.storage_dir, f"profile_{self.user_id}.json")
        try:
            with open(profile_path, 'w', encoding='utf-8') as f:
                json.dump(self.profile.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_feedback_history(self) -> None:
        """加载反馈历史"""
        history_path = os.path.join(self.storage_dir, f"feedback_{self.user_id}.json")
        try:
            if os.path.exists(history_path):
                with open(history_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                for item in data[-1000:]:  # 只保留最近1000条
                    self._feedback_history.append(UserFeedback(
                        id=item["id"],
                        timestamp=item["timestamp"],
                        feature_key=item["feature_key"],
                        input_text=item["input_text"],
                        output_text=item["output_text"],
                        feedback_type=FeedbackType(item["feedback_type"]),
                        user_correction=item.get("user_correction")
                    ))
        except Exception:
            pass

    def _save_feedback_history(self) -> None:
        """保存反馈历史"""
        history_path = os.path.join(self.storage_dir, f"feedback_{self.user_id}.json")
        try:
            data = [
                {
                    "id": f.id,
                    "timestamp": f.timestamp,
                    "feature_key": f.feature_key,
                    "input_text": f.input_text,
                    "output_text": f.output_text,
                    "feedback_type": f.feedback_type.value,
                    "user_correction": f.user_correction
                }
                for f in self._feedback_history[-1000:]
            ]
            with open(history_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def record_interaction(self, feature_key: str, input_text: str,
                          output_text: str) -> None:
        """记录交互"""
        # 更新使用统计
        self.profile.total_interactions += 1
        self.profile.feature_usage[feature_key] = self.profile.feature_usage.get(feature_key, 0) + 1
        self.profile.last_active = time.time()

        # 更新日活统计
        today = datetime.now().strftime("%Y-%m-%d")
        self.profile.daily_active_count[today] = self.profile.daily_active_count.get(today, 0) + 1

        # 从交互中提取知识
        self.knowledge_graph.extract_knowledge(input_text, self._model_engine)
        self.knowledge_graph.extract_knowledge(output_text, self._model_engine)

        # 更新输出长度偏好
        output_length = len(output_text)
        alpha = 0.1  # 学习率
        self.profile.avg_output_length_preference = int(
            (1 - alpha) * self.profile.avg_output_length_preference + alpha * output_length
        )

        self._save_profile()

    def record_feedback(self, feature_key: str, input_text: str,
                        output_text: str, feedback_type: FeedbackType,
                        user_correction: str = None) -> None:
        """记录用户反馈"""
        feedback = UserFeedback(
            id=hashlib.md5(f"{time.time()}{input_text}".encode()).hexdigest()[:12],
            timestamp=time.time(),
            feature_key=feature_key,
            input_text=input_text,
            output_text=output_text,
            feedback_type=feedback_type,
            user_correction=user_correction
        )
        self._feedback_history.append(feedback)

        # 更新正面反馈率
        recent_feedback = [f for f in self._feedback_history[-100:]]
        if recent_feedback:
            positive_count = sum(1 for f in recent_feedback
                               if f.feedback_type in (FeedbackType.POSITIVE, FeedbackType.COPY))
            self.profile.positive_feedback_rate = positive_count / len(recent_feedback)

        # 如果有用户修正，学习修正模式
        if user_correction:
            self._learn_from_correction(feature_key, output_text, user_correction)

        # 通知提示词优化器
        # (这里需要知道当前使用的是哪个变体，简化处理)

        self._save_feedback_history()
        self._save_profile()

    def _learn_from_correction(self, feature_key: str,
                               original: str, corrected: str) -> None:
        """从用户修正中学习"""
        # 分析修正模式
        # 1. 长度变化
        length_change = len(corrected) - len(original)
        if abs(length_change) > 100:
            if length_change > 0:
                self._update_preference(PreferenceCategory.LENGTH, "longer", 0.1)
            else:
                self._update_preference(PreferenceCategory.LENGTH, "shorter", 0.1)

        # 2. 添加到知识图谱
        self.knowledge_graph.add_node(
            content=corrected,
            node_type="correction",
            source="user_feedback",
            metadata={"original": original[:200], "feature": feature_key}
        )

    def _update_preference(self, category: PreferenceCategory,
                          key: str, delta: float) -> None:
        """更新用户偏好"""
        pref_key = f"{category.value}_{key}"
        if pref_key not in self.profile.preferences:
            self.profile.preferences[pref_key] = UserPreference(
                category=category,
                key=key,
                value=True,
                confidence=0.5
            )

        pref = self.profile.preferences[pref_key]
        pref.confidence = min(1.0, pref.confidence + delta)
        pref.sample_count += 1
        pref.last_updated = time.time()

    def get_personalized_prompt_suffix(self, feature_key: str) -> str:
        """获取个性化提示词后缀"""
        parts = []

        # 基于偏好添加指导
        for pref_key, pref in self.profile.preferences.items():
            if pref.confidence > 0.6:
                if pref.category == PreferenceCategory.LENGTH:
                    if pref.key == "longer":
                        parts.append("请提供详细完整的回答。")
                    elif pref.key == "shorter":
                        parts.append("请提供简洁扼要的回答。")
                elif pref.category == PreferenceCategory.STYLE:
                    if pref.key == "formal":
                        parts.append("请使用正式的语言风格。")
                    elif pref.key == "casual":
                        parts.append("请使用轻松友好的语言风格。")

        # 基于相关知识添加上下文
        # (这里可以根据当前输入检索相关知识)

        return "\n".join(parts)

    def get_relevant_knowledge(self, query: str, limit: int = 5) -> List[str]:
        """获取相关知识"""
        nodes = self.knowledge_graph.search(query, limit)
        return [node.content for node in nodes]

    def predict_next_feature(self) -> Optional[str]:
        """预测用户可能使用的下一个功能"""
        if not self.profile.feature_usage:
            return None

        # 基于使用频率预测
        sorted_features = sorted(
            self.profile.feature_usage.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_features[0][0] if sorted_features else None

    def get_learning_stats(self) -> Dict[str, Any]:
        """获取学习统计"""
        return {
            "user_id": self.user_id,
            "profile": self.profile.to_dict(),
            "knowledge_graph": self.knowledge_graph.get_stats(),
            "feedback_count": len(self._feedback_history),
            "learning_progress": {
                "interactions": self.profile.total_interactions,
                "feedback_rate": self.profile.positive_feedback_rate,
                "knowledge_nodes": self.knowledge_graph.get_stats()["total_nodes"]
            }
        }

    def export_profile(self) -> Dict[str, Any]:
        """导出用户画像（用于迁移）"""
        return {
            "profile": self.profile.to_dict(),
            "knowledge_count": self.knowledge_graph.get_stats()["total_nodes"],
            "export_time": time.time()
        }


# 全局实例
_global_engine: Optional[AdaptiveLearningEngine] = None


def get_learning_engine(user_id: str = "default") -> AdaptiveLearningEngine:
    """获取学习引擎实例"""
    global _global_engine
    if _global_engine is None or _global_engine.user_id != user_id:
        _global_engine = AdaptiveLearningEngine(user_id)
    return _global_engine


def record_feedback(feature_key: str, input_text: str, output_text: str,
                   feedback_type: str, user_correction: str = None) -> None:
    """便捷的反馈记录函数"""
    engine = get_learning_engine()
    engine.record_feedback(
        feature_key, input_text, output_text,
        FeedbackType(feedback_type), user_correction
    )
