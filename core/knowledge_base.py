"""
本地知识库（RAG）

能力：
- 文档导入：从本地 PDF/Word/Excel/PPT/文本提取内容并分块
- 向量检索：FAISS（如不可用则返回空结果；建议安装/启用 faiss-cpu）
- 持久化：SQLite 存 chunk 文本/来源，FAISS 索引落盘

注意：
- 默认 embedding 使用 `HashEmbeddingBackend`（无需下载模型，仅用于流程跑通）
- 想要更好的效果：设置 `EDGEAI_EMBED_PROVIDER=transformers` 并指定 `EDGEAI_EMBED_MODEL_ID`
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from config.settings import DATA_DIR
from core.embeddings import EmbeddingBackend, get_embedding_backend
from core.multimodal_processor import DocumentProcessor
from utils.data_storage import open_sqlite
from utils.text_utils import chunk_text, truncate_text


@dataclass(frozen=True)
class RetrievedChunk:
    """一次检索返回的 chunk。"""

    chunk_id: int
    source: str
    chunk_no: int
    text: str
    score: float


class KnowledgeBase:
    """本地知识库（文件索引 + 相似度检索 + RAG 上下文组装）。"""

    def __init__(
        self,
        *,
        base_dir: Optional[Path] = None,
        embedder: Optional[EmbeddingBackend] = None,
    ):
        self.base_dir = Path(base_dir or (DATA_DIR / "knowledge"))
        self.base_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = self.base_dir / "knowledge.db"
        self.index_path = self.base_dir / "index.faiss"

        self.embedder = embedder or get_embedding_backend()
        self.dim = int(self.embedder.dim)

        self._conn: sqlite3.Connection = open_sqlite(self.db_path)
        self._ensure_schema()

        self._faiss = None
        self._index = None
        self._load_or_create_index()

    # --------------------------- storage ---------------------------

    def _ensure_schema(self) -> None:
        cur = self._conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY,
                source TEXT NOT NULL,
                chunk_no INTEGER NOT NULL,
                text TEXT NOT NULL,
                meta_json TEXT
            )
            """
        )
        cur.execute("CREATE INDEX IF NOT EXISTS idx_chunks_source ON chunks(source)")
        self._conn.commit()

    # --------------------------- index ---------------------------

    def _load_or_create_index(self) -> None:
        try:
            import faiss  # type: ignore
        except Exception:
            self._faiss = None
            self._index = None
            return

        self._faiss = faiss

        if self.index_path.exists():
            idx = faiss.read_index(str(self.index_path))
            if int(idx.d) != self.dim:
                raise ValueError(f"FAISS index dim={idx.d} 与 embedder dim={self.dim} 不一致")
            self._index = idx
            return

        base = faiss.IndexFlatIP(self.dim)
        idx = faiss.IndexIDMap2(base)
        self._index = idx
        faiss.write_index(idx, str(self.index_path))

    def _persist_index(self) -> None:
        if self._faiss is None or self._index is None:
            return
        self._faiss.write_index(self._index, str(self.index_path))

    # --------------------------- ingest ---------------------------

    def add_texts(self, *, texts: List[str], source: str, meta: Optional[Dict] = None) -> int:
        """
        将一批 chunk 写入库并加入索引。

        Returns:
            实际写入的 chunk 数量
        """
        if not texts:
            return 0

        meta_json = json.dumps(meta or {}, ensure_ascii=False)
        cur = self._conn.cursor()

        ids: List[int] = []
        for i, t in enumerate(texts):
            cur.execute(
                "INSERT INTO chunks(source, chunk_no, text, meta_json) VALUES(?,?,?,?)",
                (source, i, t, meta_json),
            )
            ids.append(int(cur.lastrowid))
        self._conn.commit()

        vecs = self.embedder.embed_texts(texts)  # (n, d)
        if vecs.ndim != 2 or vecs.shape[1] != self.dim:
            raise ValueError(f"embedder dim mismatch: got {vecs.shape}, expected (*, {self.dim})")

        if self._faiss is not None and self._index is not None:
            id_arr = np.asarray(ids, dtype=np.int64)
            self._index.add_with_ids(vecs.astype(np.float32, copy=False), id_arr)
            self._persist_index()

        return len(texts)

    def add_files(
        self,
        file_paths: List[str],
        *,
        chunk_size: int = 800,
        overlap: int = 120,
        max_chars: int = 200_000,
    ) -> Dict[str, int]:
        """
        导入文件并建立索引。

        Returns:
            {source: chunk_count}
        """
        results: Dict[str, int] = {}
        for fp in file_paths:
            p = Path(fp)
            if not p.exists():
                results[str(p)] = 0
                continue

            text, _images = DocumentProcessor.read_document(p)
            text = truncate_text(text, max_chars=max_chars)
            chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
            results[p.name] = self.add_texts(texts=chunks, source=p.name, meta={"path": str(p)})
        return results

    # --------------------------- query ---------------------------

    def _fetch_chunk(self, chunk_id: int) -> Optional[Tuple[str, int, str]]:
        cur = self._conn.cursor()
        cur.execute("SELECT source, chunk_no, text FROM chunks WHERE id=?", (int(chunk_id),))
        row = cur.fetchone()
        if row is None:
            return None
        return str(row[0]), int(row[1]), str(row[2])

    def search(self, query: str, *, top_k: int = 5) -> List[RetrievedChunk]:
        """向量检索，返回 top_k 个 chunk。"""
        if not query.strip():
            return []
        if self._faiss is None or self._index is None or getattr(self._index, "ntotal", 0) <= 0:
            return []

        qv = self.embedder.embed_texts([query]).astype(np.float32, copy=False)  # (1, d)
        scores, ids = self._index.search(qv, int(top_k))

        out: List[RetrievedChunk] = []
        for score, cid in zip(scores[0].tolist(), ids[0].tolist()):
            if cid == -1:
                continue
            fetched = self._fetch_chunk(int(cid))
            if not fetched:
                continue
            source, chunk_no, text = fetched
            out.append(
                RetrievedChunk(
                    chunk_id=int(cid),
                    source=source,
                    chunk_no=chunk_no,
                    text=text,
                    score=float(score),
                )
            )
        return out

    def build_context(self, retrieved: List[RetrievedChunk], *, max_chars: int = 6000) -> str:
        """将检索结果拼成可喂给大模型的上下文文本。"""
        parts: List[str] = []
        for item in retrieved:
            parts.append(f"[来源：{item.source}#chunk{item.chunk_no} | score={item.score:.4f}]\n{item.text}")
        ctx = "\n\n".join(parts)
        return truncate_text(ctx, max_chars=max_chars)

    # --------------------------- lifecycle ---------------------------

    def close(self) -> None:
        """关闭数据库连接。"""
        try:
            self._conn.close()
        except Exception:
            pass

