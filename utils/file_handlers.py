"""
文件处理工具

主要解决 Gradio 上传组件返回对象不一致的问题：
- 可能是 str/Path
- 可能是有 `.name` / `.path` 属性的对象
- 可能是 dict（不同版本/模式下）
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional


def gradio_file_to_path(file_obj: Any) -> Optional[str]:
    """将 Gradio 上传对象转换为本地文件路径字符串；无法解析则返回 None。"""
    if file_obj is None:
        return None

    if isinstance(file_obj, Path):
        return str(file_obj)
    if isinstance(file_obj, str):
        return file_obj

    if isinstance(file_obj, dict):
        for key in ("path", "name"):
            val = file_obj.get(key)
            if isinstance(val, str) and val:
                return val

    for attr in ("path", "name"):
        if hasattr(file_obj, attr):
            val = getattr(file_obj, attr)
            if isinstance(val, str) and val:
                return val

    return None

