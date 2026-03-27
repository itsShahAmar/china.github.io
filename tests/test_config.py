"""Tests for config.py — Chinese Viral Videos Factory configuration."""

from __future__ import annotations

import pytest
import config


class TestVideoSettings:
    def test_dimensions(self):
        assert config.VIDEO_WIDTH == 1080
        assert config.VIDEO_HEIGHT == 1920

    def test_fps(self):
        assert config.VIDEO_FPS == 30

    def test_duration_range(self):
        assert config.VIDEO_DURATION_MIN < config.VIDEO_DURATION_MAX
        assert config.VIDEO_DURATION_MAX <= 60


class TestContentSettings:
    def test_content_style(self):
        assert "chinese" in config.CONTENT_STYLE.lower()

    def test_engagement_level(self):
        assert config.ENGAGEMENT_LEVEL == "maximum"

    def test_content_categories_list(self):
        assert isinstance(config.CONTENT_CATEGORIES, list)
        assert len(config.CONTENT_CATEGORIES) >= 5

    def test_content_categories_includes_core(self):
        cats = [c.lower() for c in config.CONTENT_CATEGORIES]
        assert "informative" in cats
        assert "funny" in cats
        assert "entertainment" in cats

    def test_presentation_styles_list(self):
        assert isinstance(config.CONTENT_PRESENTATION_STYLES, list)
        assert len(config.CONTENT_PRESENTATION_STYLES) >= 3


class TestSubtitleSettings:
    def test_highlight_color_china_red(self):
        # China red
        assert config.SUBTITLE_HIGHLIGHT_COLOR.upper() == "#E8001A"

    def test_secondary_color_gold(self):
        assert config.SUBTITLE_SECONDARY_COLOR.upper() == "#FFD700"

    def test_hook_first_enabled(self):
        assert config.SUBTITLE_HOOK_FIRST is True

    def test_fast_pacing_enabled(self):
        assert config.SUBTITLE_PACING_FAST is True

    def test_emphasis_caps_enabled(self):
        assert config.SUBTITLE_EMPHASIS_CAPS is True

    def test_max_words_per_burst(self):
        assert 1 <= config.SUBTITLE_MAX_WORDS_PER_BURST <= 6


class TestChinesePlatformSettings:
    def test_chinese_platforms_list(self):
        assert isinstance(config.CHINESE_PLATFORMS, list)
        assert len(config.CHINESE_PLATFORMS) >= 3

    def test_douyin_in_platforms(self):
        assert "Douyin" in config.CHINESE_PLATFORMS

    def test_bilibili_in_platforms(self):
        assert "Bilibili" in config.CHINESE_PLATFORMS

    def test_weibo_in_platforms(self):
        assert "Weibo" in config.CHINESE_PLATFORMS

    def test_content_tone(self):
        assert isinstance(config.CONTENT_TONE, str)
        assert len(config.CONTENT_TONE) > 0

    def test_explanation_style(self):
        assert isinstance(config.EXPLANATION_STYLE, str)


class TestTTSSettings:
    def test_voice_pool_is_list(self):
        assert isinstance(config.TTS_VOICE_POOL, list)
        assert len(config.TTS_VOICE_POOL) >= 5

    def test_all_voices_us_english(self):
        for voice in config.TTS_VOICE_POOL:
            assert voice.startswith("en-US-"), f"Voice {voice} is not US English"


class TestMusicSettings:
    def test_music_volume_range(self):
        assert 0.0 < config.MUSIC_VOLUME < 1.0

    def test_fade_settings(self):
        assert config.MUSIC_FADE_IN > 0
        assert config.MUSIC_FADE_OUT > 0
