"""
SQLite 存储工具

用途：
- 为知识库(RAG)与可选的本地日志/记忆提供轻量级持久化
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional


def open_sqlite(db_path: Path, *, timeout: float = 30.0) -> sqlite3.Connection:
    """打开 SQLite 连接并确保父目录存在。"""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=timeout)
    conn.row_factory = sqlite3.Row
    return conn


def close_sqlite(conn: Optional[sqlite3.Connection]) -> None:
    """安全关闭连接。"""
    if conn is None:
        return
    try:
        conn.close()
    except Exception:
        pass

