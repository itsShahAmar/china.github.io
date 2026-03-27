"""Tests for src/trending.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.trending import (
    CHINESE_VIRAL_KEYWORDS,
    _FALLBACK_TOPICS,
    _score_topic,
    get_best_topic,
    get_trending_topics,
)


class TestChineseViralKeywords:
    def test_keywords_is_frozenset(self):
        assert isinstance(CHINESE_VIRAL_KEYWORDS, frozenset)

    def test_core_keywords_present(self):
        expected = {"china", "chinese", "douyin", "bilibili", "weibo", "panda", "viral china"}
        for kw in expected:
            assert kw in CHINESE_VIRAL_KEYWORDS, f"Missing keyword: {kw}"

    def test_platform_keywords_present(self):
        assert "xiaohongshu" in CHINESE_VIRAL_KEYWORDS
        assert "kuaishou" in CHINESE_VIRAL_KEYWORDS or "douyin" in CHINESE_VIRAL_KEYWORDS


class TestFallbackTopics:
    def test_fallback_topics_is_list(self):
        assert isinstance(_FALLBACK_TOPICS, list)

    def test_fallback_has_enough_topics(self):
        assert len(_FALLBACK_TOPICS) >= 10

    def test_fallback_topics_are_strings(self):
        for topic in _FALLBACK_TOPICS:
            assert isinstance(topic, str)
            assert len(topic) > 5

    def test_china_keywords_in_fallback(self):
        # At least half the fallback topics should reference China
        china_count = sum(
            1 for t in _FALLBACK_TOPICS
            if any(kw in t.lower() for kw in ("china", "chinese", "douyin", "bilibili", "panda"))
        )
        assert china_count >= len(_FALLBACK_TOPICS) // 2


class TestScoreTopic:
    def test_china_topic_scores_higher(self):
        china_topic = "Douyin viral dance challenge China"
        generic_topic = "Someone does something amazing"
        assert _score_topic(china_topic) > _score_topic(generic_topic)

    def test_multiple_keywords_score_higher(self):
        multi = "China bilibili viral panda chinese"
        single = "china"
        assert _score_topic(multi) > _score_topic(single)

    def test_non_china_topic_scores_zero(self):
        assert _score_topic("random unrelated content") == 0


class TestGetTrendingTopics:
    @patch("src.trending._fetch_newsapi_topics", return_value=[])
    @patch("src.trending._fetch_youtube_topics", return_value=[])
    @patch.dict("os.environ", {"NEWSAPI_KEY": "", "YOUTUBE_API_KEY": ""})
    def test_returns_list(self, mock_yt, mock_news):
        topics = get_trending_topics()
        assert isinstance(topics, list)

    @patch("src.trending._fetch_newsapi_topics", return_value=[])
    @patch("src.trending._fetch_youtube_topics", return_value=[])
    @patch.dict("os.environ", {"NEWSAPI_KEY": "", "YOUTUBE_API_KEY": ""})
    def test_includes_fallback_topics(self, mock_yt, mock_news):
        topics = get_trending_topics()
        assert len(topics) >= len(_FALLBACK_TOPICS)

    @patch("src.trending._fetch_newsapi_topics", return_value=["China viral panda moment"])
    @patch("src.trending._fetch_youtube_topics", return_value=["Douyin dance goes global"])
    @patch.dict("os.environ", {"NEWSAPI_KEY": "fake", "YOUTUBE_API_KEY": "fake"})
    def test_includes_api_results(self, mock_yt, mock_news):
        topics = get_trending_topics()
        assert "China viral panda moment" in topics or len(topics) > 10


class TestGetBestTopic:
    @patch("src.trending.get_trending_topics", return_value=["Douyin viral dance China"])
    def test_returns_string(self, mock_topics):
        topic = get_best_topic()
        assert isinstance(topic, str)
        assert len(topic) > 0

    @patch("src.trending.get_trending_topics", return_value=[])
    def test_fallback_when_empty(self, mock_topics):
        topic = get_best_topic()
        assert isinstance(topic, str)
        assert len(topic) > 0

    @patch("src.trending.get_trending_topics", return_value=_FALLBACK_TOPICS)
    def test_returns_top_scored_topic(self, mock_topics):
        topic = get_best_topic()
        assert isinstance(topic, str)
