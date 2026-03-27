"""Tests for src/music_selector.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.music_selector import (
    _SCENE_MOOD_MAP,
    _sanitize_topic,
    classify_scene_type,
    get_mood_for_scene,
    get_music_for_scenes,
)


class TestSceneMoodMap:
    def test_has_intro_middle_punchline(self):
        assert "intro" in _SCENE_MOOD_MAP
        assert "middle" in _SCENE_MOOD_MAP
        assert "punchline" in _SCENE_MOOD_MAP

    def test_each_has_multiple_moods(self):
        for scene_type, moods in _SCENE_MOOD_MAP.items():
            assert len(moods) >= 2, f"Scene type '{scene_type}' needs more mood options"


class TestSanitizeTopic:
    def test_removes_punctuation(self):
        result = _sanitize_topic("China's viral! moment?")
        assert "'" not in result
        assert "!" not in result

    def test_handles_unicode(self):
        result = _sanitize_topic("Chine: vidéo virale")
        assert isinstance(result, str)

    def test_empty_string(self):
        assert _sanitize_topic("") == ""

    def test_normal_topic_unchanged(self):
        result = _sanitize_topic("china viral street performer")
        assert "china" in result.lower()


class TestClassifySceneType:
    def test_first_scene_is_intro(self):
        assert classify_scene_type(0, 5) == "intro"

    def test_last_scene_is_punchline(self):
        assert classify_scene_type(4, 5) == "punchline"

    def test_middle_scenes_are_middle(self):
        assert classify_scene_type(2, 5) == "middle"

    def test_single_scene_is_middle(self):
        assert classify_scene_type(0, 1) == "middle"

    def test_two_scenes(self):
        assert classify_scene_type(0, 2) == "intro"
        assert classify_scene_type(1, 2) == "punchline"


class TestGetMoodForScene:
    def test_returns_string(self):
        mood = get_mood_for_scene("intro")
        assert isinstance(mood, str)
        assert len(mood) > 3

    def test_unknown_scene_type_returns_middle(self):
        mood = get_mood_for_scene("unknown_type")
        assert isinstance(mood, str)

    def test_punchline_returns_string(self):
        mood = get_mood_for_scene("punchline")
        assert isinstance(mood, str)


class TestGetMusicForScenes:
    @patch("src.music_selector.config")
    def test_returns_none_when_music_disabled(self, mock_cfg):
        mock_cfg.MUSIC_ENABLED = False
        result = get_music_for_scenes(["scene one", "scene two"], "china viral")
        assert result is None

    @patch("src.music_selector._try_pixabay", return_value=None)
    @patch("src.music_selector._try_freesound", return_value=None)
    @patch("src.music_selector.config")
    def test_returns_silence_when_all_sources_fail(
        self, mock_cfg, mock_freesound, mock_pixabay, tmp_path
    ):
        mock_cfg.MUSIC_ENABLED = True
        mock_cfg.MUSIC_CACHE_DIR = str(tmp_path)
        mock_cfg.PIXABAY_API_KEY = ""

        result = get_music_for_scenes(["crowd reaction china"], "china viral")
        # Should return silence fallback path
        assert result is not None
        assert result.exists()
