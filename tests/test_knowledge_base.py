from __future__ import annotations

import pytest

from core.embeddings import HashEmbeddingBackend
from core.knowledge_base import KnowledgeBase


def test_kb_add_and_search(tmp_path):
    faiss = pytest.importorskip("faiss")
    _ = faiss  # silence linter

    kb = KnowledgeBase(base_dir=tmp_path, embedder=HashEmbeddingBackend(dim=64))
    kb.add_texts(texts=["苹果 手机 发布", "天气 很 好", "合同 审核 风险"], source="demo")
    res = kb.search("苹果 新机", top_k=3)
    assert len(res) >= 1

