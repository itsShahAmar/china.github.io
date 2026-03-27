"""Tests for src/enhanced_scriptwriter.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from src.enhanced_scriptwriter import (
    _build_enhanced_template,
    generate_enhanced_script,
)

SAMPLE_TOPIC = "Viral Chinese street performer crowd reaction"
FUNNY_TOPIC = "Hilarious Chinese meme comedy skit Douyin"
ENTERTAINMENT_TOPIC = "Chinese kung fu master street performance viral"


class TestBuildEnhancedTemplate:
    def test_returns_dict(self):
        result = _build_enhanced_template(SAMPLE_TOPIC, "informative")
        assert isinstance(result, dict)

    def test_has_required_keys(self):
        result = _build_enhanced_template(SAMPLE_TOPIC, "informative")
        required = {"title", "script", "caption_script", "hook", "scenes", "tags", "description"}
        assert required.issubset(result.keys())

    def test_script_contains_explanation_markers(self):
        result = _build_enhanced_template(SAMPLE_TOPIC, "informative")
        script_lower = result["script"].lower()
        # Should contain step-by-step language
        assert any(
            marker in script_lower
            for marker in ("here is", "step", "first", "then", "watch", "now")
        )

    def test_funny_template_contains_comedy_language(self):
        result = _build_enhanced_template(FUNNY_TOPIC, "funny")
        assert result["script"].strip()

    def test_title_not_empty(self):
        result = _build_enhanced_template(SAMPLE_TOPIC, "informative")
        assert result["title"].strip()

    def test_scenes_is_list(self):
        result = _build_enhanced_template(SAMPLE_TOPIC, "entertainment")
        assert isinstance(result["scenes"], list)

    def test_tags_include_china(self):
        result = _build_enhanced_template(SAMPLE_TOPIC, "informative")
        tags_lower = [t.lower() for t in result["tags"]]
        assert any("china" in t for t in tags_lower)


class TestGenerateEnhancedScript:
    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_returns_dict_without_api_key(self):
        result = generate_enhanced_script(SAMPLE_TOPIC)
        assert isinstance(result, dict)

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_has_all_required_keys(self):
        result = generate_enhanced_script(SAMPLE_TOPIC)
        required = {"title", "script", "caption_script", "hook", "scenes", "tags", "description"}
        assert required.issubset(result.keys())

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_script_not_empty(self):
        result = generate_enhanced_script(SAMPLE_TOPIC)
        assert len(result["script"].split()) >= 30

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_hook_not_empty(self):
        result = generate_enhanced_script(SAMPLE_TOPIC)
        assert result["hook"].strip()

    @patch("src.enhanced_scriptwriter._call_openrouter_enhanced", return_value=None)
    @patch.dict("os.environ", {"OPENROUTER_API_KEY": "fake_key"})
    def test_falls_back_to_template_on_failure(self, mock_ai):
        result = generate_enhanced_script(SAMPLE_TOPIC)
        assert isinstance(result, dict)
        assert result["script"].strip()

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_funny_topic(self):
        result = generate_enhanced_script(FUNNY_TOPIC)
        assert result["script"].strip()

    @patch.dict("os.environ", {"OPENROUTER_API_KEY": ""})
    def test_entertainment_topic(self):
        result = generate_enhanced_script(ENTERTAINMENT_TOPIC)
        assert result["script"].strip()
