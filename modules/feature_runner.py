"""
EdgeAI Pro - 统一功能执行器（Feature Runner）

职责：
- 将 UI 输入（文本/图片/文件/参数）规范化
- 从 `config/prompts.py` 获取对应功能 prompt
- 使用 `core/model_engine.py` 调用本地推理（默认 OpenVINO）
- 支持 PDF/Word/Excel/PPT 等文档文本提取，并在需要时使用文档首页作为图像输入（多模态）

集成功能：
- 记忆系统：自动检索相关记忆增强上下文
- 学习系统：记录交互并支持用户反馈
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Generator, List, Optional, Tuple, Union

from PIL import Image

from config.prompts import get_prompt, get_system_prompt
from core import get_engine, get_processor

from .feature_catalog import get_feature, get_feature_by_id

# 高级功能集成（延迟导入）
_memory_system = None
_learning_engine = None
_advanced_enabled = True


def _get_memory_system():
    """获取记忆系统（延迟初始化）"""
    global _memory_system
    if _memory_system is None and _advanced_enabled:
        try:
            from core.advanced.memory_system import get_memory_system
            _memory_system = get_memory_system()
        except Exception:
            pass
    return _memory_system


def _get_learning_engine():
    """获取学习引擎（延迟初始化）"""
    global _learning_engine
    if _learning_engine is None and _advanced_enabled:
        try:
            from core.advanced.adaptive_learning import get_learning_engine
            _learning_engine = get_learning_engine()
        except Exception:
            pass
    return _learning_engine


def _get_memory_context(query: str, feature_key: str) -> str:
    """获取记忆上下文"""
    memory = _get_memory_system()
    if memory is None:
        return ""

    try:
        # 检索相关记忆
        items = memory.recall(query, limit=3)
        if not items:
            return ""

        parts = ["【相关记忆】"]
        for item in items:
            content = item.content[:150] + "..." if len(item.content) > 150 else item.content
            parts.append(f"- {content}")

        return "\n".join(parts)
    except Exception:
        return ""


def _get_personalized_context(query: str, feature_key: str) -> str:
    """获取个性化上下文"""
    engine = _get_learning_engine()
    if engine is None:
        return ""

    try:
        # 获取个性化提示
        suffix = engine.get_personalized_prompt_suffix(feature_key)

        # 获取相关知识
        knowledge = engine.get_relevant_knowledge(query, limit=2)

        parts = []
        if suffix:
            parts.append(suffix)
        if knowledge:
            parts.append("【相关知识】")
            for k in knowledge:
                parts.append(f"- {k[:100]}")

        return "\n".join(parts)
    except Exception:
        return ""


def _record_interaction(feature_key: str, input_text: str, output_text: str):
    """记录交互到学习系统"""
    engine = _get_learning_engine()
    if engine is None:
        return

    try:
        engine.record_interaction(feature_key, input_text, output_text)
    except Exception:
        pass


def _add_to_memory(content: str, feature_key: str):
    """添加到记忆系统"""
    memory = _get_memory_system()
    if memory is None:
        return

    try:
        from core.advanced.memory_system import ContentType, MemoryImportance
        memory.remember(
            content[:500],  # 限制长度
            ContentType.TEXT,
            MemoryImportance.MEDIUM,
            tags=[feature_key],
            to_long_term=False  # 先只加到工作记忆
        )
    except Exception:
        pass


@dataclass
class RunContext:
    """一次功能执行的输入上下文。"""

    feature_key: str
    text: str = ""
    image: Optional[Image.Image] = None
    image2: Optional[Image.Image] = None
    file_path: Optional[str] = None
    file_paths: Optional[List[str]] = None
    params: Dict[str, Any] = field(default_factory=dict)


def _truncate(text: str, max_chars: int = 12000) -> str:
    """截断长文本，避免把超大文档直接喂给模型。"""
    if not text:
        return ""
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    head = text[: max_chars // 2]
    tail = text[-max_chars // 2 :]
    return head + "\n\n...[内容过长已截断]...\n\n" + tail


def _combine_images_side_by_side(left: Image.Image, right: Image.Image) -> Image.Image:
    """把两张图拼成一张（左右拼接），用于“图片相似度”等需要双图输入的能力。"""
    left = left.convert("RGB")
    right = right.convert("RGB")

    # 对齐高度
    target_h = max(left.height, right.height)
    if left.height != target_h:
        w = int(left.width * (target_h / max(1, left.height)))
        left = left.resize((max(1, w), target_h))
    if right.height != target_h:
        w = int(right.width * (target_h / max(1, right.height)))
        right = right.resize((max(1, w), target_h))

    sep = 12
    canvas = Image.new("RGB", (left.width + sep + right.width, target_h), color=(255, 255, 255))
    canvas.paste(left, (0, 0))
    canvas.paste(right, (left.width + sep, 0))
    return canvas


def _build_user_prompt(ctx: RunContext, use_memory: bool = True) -> tuple[str, Optional[Image.Image]]:
    """
    构造最终给模型的 user prompt，并返回（prompt, image）。

    规则：
    - prompt 模板来自 config/prompts.py（key=ctx.feature_key）
    - 若提供 file_path/file_paths，则抽取文档文本并拼入 prompt；若文档包含图片且 ctx.image 为空，则取首页作为 image
    - 若提供 ctx.text，则作为"用户补充说明"附加到 prompt
    - 自动获取相关记忆和个性化上下文（可选）
    """
    feature = get_feature(ctx.feature_key)
    feature_prompt = get_prompt(ctx.feature_key, **(ctx.params or {}))

    processor = get_processor()
    max_doc_chars = int((ctx.params or {}).get("max_doc_chars", 12000))

    file_paths: List[str] = []
    if ctx.file_paths:
        file_paths = [p for p in ctx.file_paths if p]
    elif ctx.file_path:
        file_paths = [ctx.file_path]

    image_for_model: Optional[Image.Image] = processor.process_image(ctx.image) if ctx.image is not None else None
    image2: Optional[Image.Image] = processor.process_image(ctx.image2) if ctx.image2 is not None else None

    parts = [feature_prompt]

    # 获取记忆和个性化上下文
    if use_memory and ctx.text:
        memory_context = _get_memory_context(ctx.text, ctx.feature_key)
        personalized_context = _get_personalized_context(ctx.text, ctx.feature_key)

        if memory_context:
            parts.append(memory_context)
        if personalized_context:
            parts.append(personalized_context)

    if file_paths:
        for i, fp in enumerate(file_paths, start=1):
            p = Path(fp)
            parts.append(f"【文档{i} 文件名】{p.name}")
            parts.append(f"【文档{i} 文件类型】{p.suffix.lower()}")
            try:
                doc = processor.process_document(fp)
                doc_text = _truncate(doc.get("text") or "", max_chars=max_doc_chars)
                if doc_text:
                    parts.append(f"【文档{i} 文本】")
                    parts.append(doc_text)

                if image_for_model is None:
                    images = doc.get("images") or []
                    if images:
                        image_for_model = images[0]
            except Exception as e:  # noqa: BLE001 - 给用户可读错误信息
                parts.append(f"【文档{i} 读取失败】{e}")

    if ctx.text:
        parts.append("【用户补充说明】")
        parts.append(ctx.text)

    final_prompt = "\n".join(parts).strip()
    if not final_prompt:
        final_prompt = f"请执行功能：{feature.name}"

    if image_for_model is None and image2 is not None:
        image_for_model = image2
        image2 = None

    if image_for_model is not None and image2 is not None:
        image_for_model = _combine_images_side_by_side(image_for_model, image2)

    return final_prompt, image_for_model


def run_feature(
    feature: Union[str, int],
    *,
    text: str = "",
    image: Optional[Image.Image] = None,
    image2: Optional[Image.Image] = None,
    file_path: Optional[str] = None,
    file_paths: Optional[List[str]] = None,
    params: Optional[Dict[str, Any]] = None,
    provider: Optional[str] = None,
    use_memory: bool = True,
) -> str:
    """
    执行指定功能（返回完整文本）。

    自动集成：
    - 记忆系统：检索相关记忆增强上下文
    - 学习系统：记录交互用于个性化优化
    """
    if isinstance(feature, int):
        feature_key = get_feature_by_id(feature).key
    else:
        feature_key = feature
        # 验证 key 是否存在
        _ = get_feature(feature_key)

    ctx = RunContext(
        feature_key=feature_key,
        text=text or "",
        image=image,
        image2=image2,
        file_path=file_path,
        file_paths=file_paths,
        params=params or {},
    )

    system_prompt = get_system_prompt()
    user_prompt, image_for_model = _build_user_prompt(ctx, use_memory=use_memory)

    # 添加输入到记忆
    if use_memory and text:
        _add_to_memory(f"用户输入({feature_key}): {text[:200]}", feature_key)

    engine = get_engine(provider)
    result = engine.generate(user_prompt, image=image_for_model, system_prompt=system_prompt, **(params or {}))

    # 记录交互到学习系统
    if use_memory:
        _record_interaction(feature_key, text or user_prompt[:500], result)
        _add_to_memory(f"AI输出({feature_key}): {result[:200]}", feature_key)

    return result


def run_feature_stream(
    feature: Union[str, int],
    *,
    text: str = "",
    image: Optional[Image.Image] = None,
    image2: Optional[Image.Image] = None,
    file_path: Optional[str] = None,
    file_paths: Optional[List[str]] = None,
    params: Optional[Dict[str, Any]] = None,
    provider: Optional[str] = None,
    use_memory: bool = True,
) -> Generator[str, None, None]:
    """
    执行指定功能（流式输出）。

    自动集成记忆和学习系统。
    """
    if isinstance(feature, int):
        feature_key = get_feature_by_id(feature).key
    else:
        feature_key = feature
        _ = get_feature(feature_key)

    ctx = RunContext(
        feature_key=feature_key,
        text=text or "",
        image=image,
        image2=image2,
        file_path=file_path,
        file_paths=file_paths,
        params=params or {},
    )

    system_prompt = get_system_prompt()
    user_prompt, image_for_model = _build_user_prompt(ctx, use_memory=use_memory)

    # 添加输入到记忆
    if use_memory and text:
        _add_to_memory(f"用户输入({feature_key}): {text[:200]}", feature_key)

    engine = get_engine(provider)
    full_result = []

    for chunk in engine.generate_stream(user_prompt, image=image_for_model, system_prompt=system_prompt, **(params or {})):
        full_result.append(chunk)
        yield chunk

    # 记录交互到学习系统
    if use_memory:
        result_text = "".join(full_result)
        _record_interaction(feature_key, text or user_prompt[:500], result_text)
        _add_to_memory(f"AI输出({feature_key}): {result_text[:200]}", feature_key)


def record_user_feedback(
    feature_key: str,
    input_text: str,
    output_text: str,
    feedback_type: str,
    correction: str = None
) -> bool:
    """
    记录用户反馈（供 UI 调用）

    Args:
        feature_key: 功能key
        input_text: 输入文本
        output_text: 输出文本
        feedback_type: 反馈类型 (positive/negative/edit/copy/regenerate/ignore)
        correction: 用户修正内容（可选）

    Returns:
        是否记录成功
    """
    engine = _get_learning_engine()
    if engine is None:
        return False

    try:
        from core.advanced.adaptive_learning import FeedbackType
        ft = FeedbackType(feedback_type)
        engine.record_feedback(feature_key, input_text, output_text, ft, correction)
        return True
    except Exception:
        return False


def get_feature_stats() -> Dict[str, Any]:
    """
    获取功能使用统计（供 UI 显示）

    Returns:
        统计信息字典
    """
    engine = _get_learning_engine()
    memory = _get_memory_system()

    stats = {}

    if engine:
        try:
            learning_stats = engine.get_learning_stats()
            stats["learning"] = learning_stats
        except Exception:
            pass

    if memory:
        try:
            memory_stats = memory.get_stats()
            stats["memory"] = memory_stats
        except Exception:
            pass

    return stats
