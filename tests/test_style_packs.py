"""Tests for src/style_packs.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import pytest

from src.style_packs import (
    ColorGrade,
    StylePack,
    STYLE_PACKS,
    build_scene_queries,
    get_color_grade_params,
    get_prompt_modifier_string,
    get_style_pack,
    list_available_styles,
    select_style_for_topic,
)

_EXPECTED_PACKS = [
    "viral_reaction",
    "cultural_documentary",
    "street_energy",
    "challenge_hype",
    "cozy_everyday",
]


class TestStylePackDefinitions:
    def test_all_expected_packs_exist(self):
        for name in _EXPECTED_PACKS:
            assert name in STYLE_PACKS, f"Missing style pack: {name}"

    def test_each_pack_has_required_fields(self):
        for name, pack in STYLE_PACKS.items():
            assert isinstance(pack.name, str)
            assert isinstance(pack.target_content, list)
            assert len(pack.target_content) > 0
            assert isinstance(pack.visual_cues, list)
            assert isinstance(pack.emotion_cues, list)
            assert isinstance(pack.color_grade, ColorGrade)
            assert pack.pacing in ("fast", "medium", "slow")

    def test_viral_reaction_is_fast(self):
        pack = STYLE_PACKS["viral_reaction"]
        assert pack.pacing == "fast"

    def test_cozy_everyday_is_slow(self):
        pack = STYLE_PACKS["cozy_everyday"]
        assert pack.pacing == "slow"

    def test_cultural_documentary_is_medium(self):
        pack = STYLE_PACKS["cultural_documentary"]
        assert pack.pacing == "medium"


class TestGetStylePack:
    def test_returns_correct_pack(self):
        for name in _EXPECTED_PACKS:
            pack = get_style_pack(name)
            assert pack.name == name

    def test_raises_key_error_for_unknown(self):
        with pytest.raises(KeyError):
            get_style_pack("nonexistent_pack")


class TestSelectStyleForTopic:
    def test_funny_topic_selects_viral_reaction(self):
        pack = select_style_for_topic("Chinese meme hilarious comedy skit")
        assert pack.name == "viral_reaction"

    def test_challenge_topic_selects_challenge_hype(self):
        pack = select_style_for_topic("Chinese martial arts kung fu challenge viral")
        assert pack.name == "challenge_hype"

    def test_street_food_selects_street_energy(self):
        pack = select_style_for_topic("Chinese street food vendor market")
        assert pack.name == "street_energy"

    def test_panda_selects_cozy_everyday(self):
        pack = select_style_for_topic("Panda viral cute moment Chengdu")
        assert pack.name == "cozy_everyday"

    def test_culture_selects_cultural_documentary(self):
        pack = select_style_for_topic("Chinese calligraphy culture history education")
        assert pack.name == "cultural_documentary"

    def test_returns_a_style_pack_for_any_input(self):
        result = select_style_for_topic("some random topic")
        assert isinstance(result, StylePack)


class TestBuildSceneQueries:
    def test_returns_list(self):
        pack = get_style_pack("viral_reaction")
        queries = build_scene_queries(pack, "viral chinese video")
        assert isinstance(queries, list)

    def test_returns_n_queries(self):
        pack = get_style_pack("street_energy")
        queries = build_scene_queries(pack, "chinese market", n=3)
        assert len(queries) <= 3

    def test_all_queries_are_strings(self):
        pack = get_style_pack("challenge_hype")
        queries = build_scene_queries(pack, "kung fu master")
        for q in queries:
            assert isinstance(q, str)


class TestGetColorGradeParams:
    def test_returns_dict(self):
        pack = get_style_pack("viral_reaction")
        params = get_color_grade_params(pack)
        assert isinstance(params, dict)

    def test_contains_saturation(self):
        pack = get_style_pack("cultural_documentary")
        params = get_color_grade_params(pack)
        assert "saturation" in params

    def test_vibrant_has_high_saturation(self):
        pack = get_style_pack("viral_reaction")
        params = get_color_grade_params(pack)
        assert params.get("saturation", 0) > 1.0

    def test_soft_has_low_saturation(self):
        pack = get_style_pack("cozy_everyday")
        params = get_color_grade_params(pack)
        assert params.get("saturation", 1.0) < 1.0


class TestGetPromptModifierString:
    def test_returns_string(self):
        pack = get_style_pack("viral_reaction")
        result = get_prompt_modifier_string(pack)
        assert isinstance(result, str)
        assert len(result) > 0


class TestListAvailableStyles:
    def test_returns_list(self):
        styles = list_available_styles()
        assert isinstance(styles, list)

    def test_contains_all_expected(self):
        styles = list_available_styles()
        for name in _EXPECTED_PACKS:
            assert name in styles
