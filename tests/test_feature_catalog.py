from __future__ import annotations

from config.prompts import PROMPTS
from modules.feature_catalog import list_features


def test_prompts_count_is_120():
    assert len(PROMPTS) == 120


def test_feature_catalog_count_is_120():
    feats = list_features()
    assert len(feats) == 120
    assert feats[0].id == 1
    assert feats[-1].id == 120

