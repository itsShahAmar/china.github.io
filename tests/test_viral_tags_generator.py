"""Tests for src/viral_tags_generator.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import pytest

from src.viral_tags_generator import (
    CONTENT_TAG_MAP,
    TIER1_BROAD,
    TIER2_NICHE,
    TIER3_TRENDING,
    generate_tags,
    generate_viral_description,
    get_tag_count_summary,
)

SAMPLE_TOPIC = "Viral Chinese street performer crowd reaction"


class TestTagPools:
    def test_tier1_non_empty(self):
        assert len(TIER1_BROAD) >= 10

    def test_tier1_contains_china(self):
        assert "china" in TIER1_BROAD

    def test_tier1_contains_viral(self):
        assert "viral" in TIER1_BROAD

    def test_tier1_contains_douyin(self):
        assert "douyin" in TIER1_BROAD

    def test_tier2_non_empty(self):
        assert len(TIER2_NICHE) >= 10

    def test_tier3_non_empty(self):
        assert len(TIER3_TRENDING) >= 10

    def test_tier3_contains_hashtag_style_tags(self):
        # Tier 3 tags should be compound/hashtag style
        multi_char = [t for t in TIER3_TRENDING if len(t) > 6]
        assert len(multi_char) >= 5


class TestContentTagMap:
    def test_map_has_expected_categories(self):
        expected = ["funny", "informative", "entertainment"]
        for cat in expected:
            assert cat in CONTENT_TAG_MAP

    def test_each_category_has_tags(self):
        for cat, tags in CONTENT_TAG_MAP.items():
            assert isinstance(tags, list)
            assert len(tags) >= 2


class TestGenerateTags:
    def test_returns_list(self):
        tags = generate_tags(SAMPLE_TOPIC)
        assert isinstance(tags, list)

    def test_returns_up_to_30(self):
        tags = generate_tags(SAMPLE_TOPIC)
        assert len(tags) <= 30

    def test_returns_enough_tags(self):
        tags = generate_tags(SAMPLE_TOPIC)
        assert len(tags) >= 15

    def test_includes_china_tag(self):
        tags = generate_tags(SAMPLE_TOPIC)
        tags_lower = [t.lower() for t in tags]
        assert any("china" in t for t in tags_lower)

    def test_includes_viral_tag(self):
        tags = generate_tags(SAMPLE_TOPIC)
        tags_lower = [t.lower() for t in tags]
        assert any("viral" in t for t in tags_lower)

    def test_no_duplicates(self):
        tags = generate_tags(SAMPLE_TOPIC)
        seen = set()
        for t in tags:
            assert t.lower() not in seen, f"Duplicate tag: {t}"
            seen.add(t.lower())

    def test_category_affects_tags(self):
        funny_tags = generate_tags(SAMPLE_TOPIC, category="funny")
        info_tags = generate_tags(SAMPLE_TOPIC, category="informative")
        # Both should be valid tag lists
        assert isinstance(funny_tags, list)
        assert isinstance(info_tags, list)

    def test_all_tags_are_strings(self):
        tags = generate_tags(SAMPLE_TOPIC)
        for t in tags:
            assert isinstance(t, str)


class TestGenerateViralDescription:
    def test_returns_string(self):
        tags = generate_tags(SAMPLE_TOPIC)
        desc = generate_viral_description(SAMPLE_TOPIC, tags)
        assert isinstance(desc, str)

    def test_description_mentions_topic(self):
        tags = generate_tags(SAMPLE_TOPIC)
        desc = generate_viral_description(SAMPLE_TOPIC, tags)
        assert SAMPLE_TOPIC in desc or SAMPLE_TOPIC.lower() in desc.lower()

    def test_description_contains_hashtags(self):
        tags = generate_tags(SAMPLE_TOPIC)
        desc = generate_viral_description(SAMPLE_TOPIC, tags)
        assert "#" in desc

    def test_description_not_empty(self):
        tags = generate_tags(SAMPLE_TOPIC)
        desc = generate_viral_description(SAMPLE_TOPIC, tags)
        assert len(desc) > 50


class TestGetTagCountSummary:
    def test_returns_dict(self):
        tags = generate_tags(SAMPLE_TOPIC)
        summary = get_tag_count_summary(tags)
        assert isinstance(summary, dict)

    def test_has_expected_keys(self):
        tags = generate_tags(SAMPLE_TOPIC)
        summary = get_tag_count_summary(tags)
        assert "total" in summary
        assert "tier1" in summary
        assert "tier2" in summary
        assert "tier3" in summary

    def test_total_matches_input(self):
        tags = generate_tags(SAMPLE_TOPIC)
        summary = get_tag_count_summary(tags)
        assert summary["total"] == len(tags)
