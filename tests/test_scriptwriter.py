"""Tests for src/scriptwriter.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from src.scriptwriter import (
    _BASE_TAGS,
    _HOOK_TEMPLATES,
    _SCRIPT_TEMPLATES,
    _build_template_script,
    _pick_category,
    _pick_hook,
    _pick_scenes,
    generate_script,
)

SAMPLE_TOPIC = "Viral Chinese street performer crowd reaction"
FUNNY_TOPIC = "Hilarious Chinese meme comedy fail video"
ENTERTAINMENT_TOPIC = "Chinese martial arts kung fu master skill performance"


class TestPickHook:
    def test_returns_string(self):
        hook = _pick_hook(SAMPLE_TOPIC)
        assert isinstance(hook, str)
        assert len(hook) > 10

    def test_hook_not_empty(self):
        for _ in range(5):
            hook = _pick_hook(SAMPLE_TOPIC)
            assert hook.strip()


class TestPickCategory:
    def test_funny_topic_returns_funny(self):
        assert _pick_category(FUNNY_TOPIC) == "funny"

    def test_entertainment_topic_returns_entertainment(self):
        assert _pick_category(ENTERTAINMENT_TOPIC) == "entertainment"

    def test_default_returns_informative(self):
        assert _pick_category("Chinese calligraphy art") == "informative"

    def test_comedy_keyword_returns_funny(self):
        assert _pick_category("Chinese comedy meme skit") == "funny"


class TestPickScenes:
    def test_returns_list(self):
        scenes = _pick_scenes()
        assert isinstance(scenes, list)

    def test_all_strings(self):
        scenes = _pick_scenes()
        for s in scenes:
            assert isinstance(s, str)
            assert len(s) > 3

    def test_returns_multiple_scenes(self):
        scenes = _pick_scenes()
        assert len(scenes) >= 3


class TestBuildTemplateScript:
    def test_returns_dict(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        assert isinstance(result, dict)

    def test_has_required_keys(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        required = {"title", "script", "caption_script", "hook", "scenes", "tags", "description"}
        assert required.issubset(result.keys())

    def test_script_not_empty(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        assert len(result["script"]) > 50

    def test_hook_not_empty(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        assert result["hook"].strip()

    def test_tags_is_list(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        assert isinstance(result["tags"], list)
        assert len(result["tags"]) >= 5

    def test_title_mentions_china(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        assert "china" in result["title"].lower() or "chinese" in result["title"].lower()

    def test_scenes_is_list(self):
        result = _build_template_script(SAMPLE_TOPIC, "informative")
        assert isinstance(result["scenes"], list)

    def test_funny_category_uses_funny_template(self):
        result = _build_template_script(FUNNY_TOPIC, "funny")
        assert result["script"].strip()

    def test_entertainment_category(self):
        result = _build_template_script(ENTERTAINMENT_TOPIC, "entertainment")
        assert result["script"].strip()


class TestGenerateScript:
    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_returns_dict_without_api_key(self):
        result = generate_script(SAMPLE_TOPIC)
        assert isinstance(result, dict)

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_has_all_required_keys(self):
        result = generate_script(SAMPLE_TOPIC)
        required = {"title", "script", "caption_script", "hook", "scenes", "tags", "description"}
        assert required.issubset(result.keys())

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_tags_include_china_keywords(self):
        result = generate_script(SAMPLE_TOPIC)
        tags_lower = [t.lower() for t in result["tags"]]
        assert any("china" in t or "viral" in t or "chinese" in t for t in tags_lower)

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_script_is_not_empty(self):
        result = generate_script(SAMPLE_TOPIC)
        assert len(result["script"].split()) >= 30

    @patch("src.scriptwriter._call_openrouter", return_value=None)
    @patch.dict("os.environ", {"OPENROUTER_API_KEY": "fake_key"})
    def test_falls_back_to_template_on_api_failure(self, mock_ai):
        result = generate_script(SAMPLE_TOPIC)
        assert isinstance(result, dict)
        assert result["script"].strip()


class TestBaseTags:
    def test_base_tags_is_list(self):
        assert isinstance(_BASE_TAGS, list)

    def test_china_in_base_tags(self):
        assert "china" in _BASE_TAGS or "china viral" in _BASE_TAGS

    def test_viral_in_base_tags(self):
        tags_lower = [t.lower() for t in _BASE_TAGS]
        assert any("viral" in t for t in tags_lower)
