"""Tests for src/trend_scorer.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import pytest

from src.trend_scorer import (
    _CHINA_PRIMARY_KW,
    _CHINA_SECONDARY_KW,
    _FORBIDDEN_TERMS,
    get_top_topic,
    is_topic_safe,
    rank_topics,
    score_topic,
)


class TestKeywordSets:
    def test_primary_keywords_non_empty(self):
        assert len(_CHINA_PRIMARY_KW) >= 10

    def test_china_in_primary(self):
        assert "china" in _CHINA_PRIMARY_KW

    def test_douyin_in_primary(self):
        assert "douyin" in _CHINA_PRIMARY_KW

    def test_secondary_keywords_non_empty(self):
        assert len(_CHINA_SECONDARY_KW) >= 5

    def test_viral_in_secondary(self):
        assert "viral" in _CHINA_SECONDARY_KW

    def test_forbidden_terms_non_empty(self):
        assert len(_FORBIDDEN_TERMS) >= 5


class TestScoreTopic:
    def test_china_topic_positive_score(self):
        score = score_topic("Viral Chinese street performer China")
        assert score > 0

    def test_multiple_primary_keywords_higher(self):
        score_multi = score_topic("China douyin bilibili viral trending")
        score_single = score_topic("China viral")
        assert score_multi > score_single

    def test_forbidden_term_returns_large_negative(self):
        score = score_topic("china propaganda video")
        assert score < 0

    def test_unrelated_topic_zero_score(self):
        score = score_topic("pizza recipe easy dinner")
        assert score == 0

    def test_secondary_keyword_adds_score(self):
        score_with = score_topic("china viral incredible moment")
        score_without = score_topic("china")
        assert score_with > score_without


class TestIsTopicSafe:
    def test_safe_china_topic(self):
        assert is_topic_safe("Incredible Chinese street performer") is True

    def test_safe_panda_topic(self):
        assert is_topic_safe("Panda viral moment Chengdu") is True

    def test_unsafe_forbidden_term(self):
        assert is_topic_safe("china propaganda video") is False

    def test_safe_empty_string(self):
        assert is_topic_safe("") is True

    def test_unsafe_misinformation(self):
        assert is_topic_safe("china hoax exposed deep state") is False


class TestRankTopics:
    def test_returns_list_of_tuples(self):
        topics = ["China viral dance", "random content", "Douyin bilibili trending"]
        result = rank_topics(topics)
        assert isinstance(result, list)
        for item in result:
            assert len(item) == 2

    def test_higher_scored_topics_first(self):
        topics = [
            "Douyin bilibili china viral trending",
            "china",
            "unrelated content",
        ]
        result = rank_topics(topics)
        if len(result) >= 2:
            assert result[0][1] >= result[1][1]

    def test_forbidden_topics_excluded(self):
        topics = ["china viral dance", "china propaganda video"]
        result = rank_topics(topics)
        topic_strings = [t for t, _ in result]
        assert "china propaganda video" not in topic_strings

    def test_empty_list(self):
        assert rank_topics([]) == []


class TestGetTopTopic:
    def test_returns_string(self):
        topics = ["China viral moment", "Douyin dance goes global"]
        result = get_top_topic(topics)
        assert isinstance(result, str)

    def test_returns_none_for_empty(self):
        assert get_top_topic([]) is None

    def test_returns_none_all_forbidden(self):
        assert get_top_topic(["china propaganda"]) is None

    def test_prefers_china_topic(self):
        topics = ["Douyin bilibili viral china amazing", "random non-china content here"]
        result = get_top_topic(topics)
        assert "china" in result.lower() or "douyin" in result.lower()
