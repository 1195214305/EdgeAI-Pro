"""
Embedding 后端（用于本地知识库/RAG）

设计目标：
- 端侧离线可用：默认提供无需下载模型的 `HashEmbeddingBackend`（用于跑通流程/测试）
- 可替换为真实 Embedding：提供 Transformers/OpenVINO 两种实现（需要自行下载对应模型）
"""

from __future__ import annotations

import hashlib
import os
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

import numpy as np


class EmbeddingBackend(ABC):
    """Embedding 后端抽象。"""

    dim: int

    @abstractmethod
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """将一批文本编码为 (n, dim) 的 float32 矩阵。"""


def _l2_normalize(x: np.ndarray, *, eps: float = 1e-12) -> np.ndarray:
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    norms = np.maximum(norms, eps)
    return x / norms


class HashEmbeddingBackend(EmbeddingBackend):
    """
    无模型依赖的哈希向量（仅用于流程跑通/测试）。

    原理：
    - 以 token 为单位做 signed hashing 到固定维度的稀疏向量
    - 再做 L2 normalize，配合内积相似度近似余弦相似度
    """

    def __init__(self, dim: int = 384):
        self.dim = int(dim)
        if self.dim <= 0:
            raise ValueError("dim must be positive")

    def _tokenize(self, text: str) -> List[str]:
        # 兼容中英文：英文按 \w+，中文会被拆成单字（不完美但够用）
        if not text:
            return []
        return re.findall(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]", text.lower())

    def _hash_token(self, token: str) -> int:
        h = hashlib.md5(token.encode("utf-8")).digest()
        return int.from_bytes(h, "big", signed=False)

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        mat = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for tok in self._tokenize(t):
                hv = self._hash_token(tok)
                idx = hv % self.dim
                sign = 1.0 if ((hv >> 1) & 1) == 0 else -1.0
                mat[i, idx] += sign
        return _l2_normalize(mat)


class TransformersEmbeddingBackend(EmbeddingBackend):
    """基于 Transformers 的通用文本向量化（需要下载 embedding 模型）。"""

    def __init__(self, model_id: str, *, device: str = "cpu", normalize: bool = True):
        self.model_id = model_id
        self.device = device
        self.normalize = normalize

        self._tokenizer = None
        self._model = None
        self.dim = 0

    def _lazy_load(self) -> None:
        if self._model is not None:
            return

        import torch
        from transformers import AutoModel, AutoTokenizer

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_id, trust_remote_code=True)
        self._model = AutoModel.from_pretrained(self.model_id, trust_remote_code=True)
        self._model.eval()
        self._model.to(self.device)

        # 尝试从 config 推断维度
        hidden = getattr(self._model.config, "hidden_size", None)
        if hidden is None:
            # 兜底：跑一次空输入
            with torch.no_grad():
                inputs = self._tokenizer(["hello"], return_tensors="pt", padding=True, truncation=True).to(self.device)
                out = self._model(**inputs)
                hidden = out.last_hidden_state.shape[-1]
        self.dim = int(hidden)

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        self._lazy_load()
        assert self._tokenizer is not None
        assert self._model is not None

        import torch

        # batch encode
        inputs = self._tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        ).to(self.device)

        with torch.no_grad():
            out = self._model(**inputs)
            last_hidden = out.last_hidden_state  # (b, s, h)
            mask = inputs.get("attention_mask")
            if mask is None:
                pooled = last_hidden.mean(dim=1)
            else:
                mask = mask.unsqueeze(-1).type_as(last_hidden)  # (b, s, 1)
                summed = (last_hidden * mask).sum(dim=1)
                denom = mask.sum(dim=1).clamp(min=1e-9)
                pooled = summed / denom

        vecs = pooled.detach().cpu().numpy().astype(np.float32, copy=False)
        if self.normalize:
            vecs = _l2_normalize(vecs)
        return vecs


class OpenVINOEmbeddingBackend(EmbeddingBackend):
    """
    基于 Optimum-Intel OpenVINO 的向量化（需要下载并导出为 OpenVINO 的 embedding 模型）。

    说明：
    - 该实现依赖 `optimum-intel[openvino]`
    - 不同模型的输出字段可能不同；若遇到不兼容可切换到 TransformersEmbeddingBackend
    """

    def __init__(self, model_id: str, *, device: str = "CPU", normalize: bool = True):
        self.model_id = model_id
        self.device = device
        self.normalize = normalize

        self._tokenizer = None
        self._model = None
        self.dim = 0

    def _lazy_load(self) -> None:
        if self._model is not None:
            return

        from transformers import AutoTokenizer
        from optimum.intel.openvino import OVModelForFeatureExtraction

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_id, trust_remote_code=True)
        self._model = OVModelForFeatureExtraction.from_pretrained(
            self.model_id,
            device=self.device,
            trust_remote_code=True,
        )

        hidden = getattr(getattr(self._model, "config", None), "hidden_size", None)
        if hidden is None:
            hidden = 768
        self.dim = int(hidden)

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        self._lazy_load()
        assert self._tokenizer is not None
        assert self._model is not None

        import torch

        inputs = self._tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        )
        with torch.no_grad():
            out = self._model(**inputs)
            last_hidden = getattr(out, "last_hidden_state", None)
            if last_hidden is None:
                # 兼容部分模型输出
                last_hidden = out[0]
            mask = inputs.get("attention_mask")
            if mask is None:
                pooled = last_hidden.mean(dim=1)
            else:
                mask = mask.unsqueeze(-1).type_as(last_hidden)
                pooled = (last_hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1e-9)

        vecs = pooled.detach().cpu().numpy().astype(np.float32, copy=False)
        if self.normalize:
            vecs = _l2_normalize(vecs)
        return vecs


@dataclass(frozen=True)
class EmbeddingConfig:
    provider: str
    model_id: Optional[str] = None
    device: str = "cpu"


def get_embedding_backend(config: Optional[EmbeddingConfig] = None) -> EmbeddingBackend:
    """
    创建 embedding 后端。

    环境变量：
    - EDGEAI_EMBED_PROVIDER=hash|transformers|openvino
    - EDGEAI_EMBED_MODEL_ID=...（transformers/openvino 时必填）
    - EDGEAI_EMBED_DEVICE=cpu|cuda 或 openvino 设备名（如 CPU/GPU/NPU/AUTO）
    """
    if config is None:
        config = EmbeddingConfig(
            provider=os.getenv("EDGEAI_EMBED_PROVIDER", "hash"),
            model_id=os.getenv("EDGEAI_EMBED_MODEL_ID") or None,
            device=os.getenv("EDGEAI_EMBED_DEVICE", "cpu"),
        )

    provider = (config.provider or "hash").lower().strip()
    if provider == "hash":
        return HashEmbeddingBackend()

    if provider == "transformers":
        if not config.model_id:
            raise ValueError("EDGEAI_EMBED_MODEL_ID 未设置（transformers embedding 需要指定模型）")
        return TransformersEmbeddingBackend(config.model_id, device=config.device)

    if provider == "openvino":
        if not config.model_id:
            raise ValueError("EDGEAI_EMBED_MODEL_ID 未设置（openvino embedding 需要指定模型）")
        # OpenVINO 设备名约定更偏大写；这里不强制
        return OpenVINOEmbeddingBackend(config.model_id, device=config.device)

    raise ValueError(f"未知 embedding provider: {config.provider}")

