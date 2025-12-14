from __future__ import annotations

from pathlib import Path

import pytest

import modules.feature_runner as fr


class _DummyEngine:
    def generate(self, prompt: str, image=None, system_prompt: str = None, **kwargs) -> str:  # noqa: ANN001
        return prompt

    def generate_stream(self, prompt: str, image=None, system_prompt: str = None, **kwargs):  # noqa: ANN001
        yield prompt

    def is_available(self) -> bool:
        return True


def test_run_feature_formats_prompt_params(monkeypatch):
    monkeypatch.setattr(fr, "get_engine", lambda provider=None: _DummyEngine())
    out = fr.run_feature("translate", text="你好", params={"target_language": "English"})
    assert "English" in out


def test_run_feature_includes_file_text(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(fr, "get_engine", lambda provider=None: _DummyEngine())
    p = tmp_path / "a.txt"
    p.write_text("hello file", encoding="utf-8")
    out = fr.run_feature("doc_summary", file_path=str(p))
    assert "【文件名】a.txt" in out
    assert "hello file" in out

