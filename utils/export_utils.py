"""
导出工具

比赛展示/复现常见需求：
- 将模型输出导出为 Markdown 或 txt，便于贴到魔搭/小红书/报告里
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional


def export_text(
    text: str,
    *,
    out_dir: Path,
    prefix: str = "edgeai_result",
    suffix: str = ".md",
    filename: Optional[str] = None,
) -> Path:
    """将文本写入文件并返回路径。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    if filename is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{ts}{suffix}"
    path = out_dir / filename
    path.write_text(text or "", encoding="utf-8")
    return path

