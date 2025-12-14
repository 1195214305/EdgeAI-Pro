from __future__ import annotations

import pytest

from utils.text_utils import extract_placeholders, safe_json_object


def test_extract_placeholders_keeps_order_and_unique():
    tpl = "hello {a} {b} {a} {c.d} {e[0]}"
    assert extract_placeholders(tpl) == ["a", "b", "c", "e"]


def test_safe_json_object_empty_ok():
    assert safe_json_object("") == {}


def test_safe_json_object_non_object_raises():
    with pytest.raises(ValueError):
        safe_json_object("[1,2,3]")

