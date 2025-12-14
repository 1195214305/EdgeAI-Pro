"""
文本工具函数

设计目标：
- UI 动态参数：从 prompt 模板中提取 `{placeholder}` 字段，自动生成输入框
- RAG/长文档：提供简单的分块与截断能力，避免把超长文档直接喂给模型
"""

from __future__ import annotations

import json
import string
from typing import Any, Dict, List


def extract_placeholders(template: str) -> List[str]:
    """
    从 format 模板字符串中提取占位符字段名（如 `{target_language}`）。

    说明：
    - 仅返回“顶层字段名”（例如 `{a.b}` -> `a`，`{a[0]}` -> `a`）
    - 去重并保持在模板中出现的顺序
    """
    if not template:
        return []

    names: List[str] = []
    fmt = string.Formatter()
    for _, field_name, _, _ in fmt.parse(template):
        if not field_name:
            continue
        base = field_name.split(".", 1)[0].split("[", 1)[0]
        if base and base not in names:
            names.append(base)
    return names


def safe_json_object(text: str) -> Dict[str, Any]:
    """
    将 JSON 文本解析为 dict。

    用于 UI 的“更多参数(JSON)”输入框。
    - 空字符串返回 {}
    - 非 dict 或 JSON 语法错误会抛出 ValueError
    """
    if not text or not text.strip():
        return {}
    try:
        obj = json.loads(text)
    except Exception as e:  # noqa: BLE001 - 给 UI 返回可读错误信息
        raise ValueError(f"JSON 解析失败：{e}") from e
    if not isinstance(obj, dict):
        raise ValueError("JSON 必须是对象(dict)格式，例如：{\"max_doc_chars\": 8000}")
    return obj


def truncate_text(text: str, max_chars: int) -> str:
    """对长文本做居中截断（保留头尾）。"""
    if not text:
        return ""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    head = text[: max_chars // 2]
    tail = text[-max_chars // 2 :]
    return head + "\n\n...[内容过长已截断]...\n\n" + tail


def chunk_text(text: str, *, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    """
    将文本按字符数进行滑窗分块。

    说明：
    - chunk_size/overlap 以“字符数”为单位，简单稳健，适合多语言文本
    - 生成的 chunk 会 strip；空 chunk 会被丢弃
    """
    if not text:
        return []

    text = text.strip()
    if not text:
        return []

    chunk_size = int(chunk_size)
    overlap = int(overlap)
    if chunk_size <= 0:
        return []
    if overlap < 0:
        overlap = 0
    if overlap >= chunk_size:
        overlap = max(0, chunk_size // 4)

    chunks: List[str] = []
    start = 0
    n = len(text)
    while start < n:
        end = min(n, start + chunk_size)
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = end - overlap
    return chunks

