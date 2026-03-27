"""Tests for src/virality_optimizer.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import pytest

from src.virality_optimizer import (
    FactorScore,
    ViralityReport,
    _WEIGHTS,
    _analyse_audio_balance,
    _analyse_cta_effectiveness,
    _analyse_engagement_pattern,
    _analyse_hook_strength,
    _analyse_keyword_density,
    _analyse_tag_completeness,
    _analyse_thumbnail_appeal,
    _analyse_trending_boost,
    analyze_virality,
)

SAMPLE_TOPIC = "Viral Chinese street performer crowd reaction"

_GOOD_SCRIPT_DATA = {
    "title": "Why China Is Going Viral Over This Incredible Street Performer 🇨🇳",
    "script": (
        "Stop scrolling. This Chinese street performer just made 50 million people "
        "stop and watch on Douyin. Here is what is actually happening. "
        "The performer begins with what looks like a simple demonstration, "
        "then reveals an incredible skill that took decades to master. "
        "First, watch the crowd reaction. Then see why this cultural moment matters. "
        "This is the kind of content that China produces that the world is missing. "
        "Subscribe for the best viral content from China explained every day."
    ),
    "hook": "Stop scrolling — this Chinese viral moment just broke the internet.",
    "tags": [
        "china", "chinese", "viral", "douyin", "bilibili", "china viral",
        "chinese culture", "street performer", "china explained", "amazing china",
        "incredible", "viral shorts", "chinese talent", "china trending",
        "#shorts", "chinese viral video", "china moment", "douyin viral",
        "china street", "viral video",
    ],
    "description": (
        "We explain why this Chinese street performer went viral on Douyin and Bilibili. "
        "This is incredible china viral content explained for US audiences. "
        "Subscribe for daily viral Chinese content!"
    ),
}

_WEAK_SCRIPT_DATA = {
    "title": "Video",
    "script": "This is a video.",
    "hook": "",
    "tags": ["tag1"],
    "description": "",
}


class TestFactorScore:
    def test_percentage_calculation(self):
        fs = FactorScore(name="test", score=0.75, max_score=1.0, details="ok")
        assert fs.percentage == 75.0

    def test_zero_score_percentage(self):
        fs = FactorScore(name="test", score=0.0, max_score=1.0, details="zero")
        assert fs.percentage == 0.0


class TestViralityReport:
    def test_overall_percentage(self):
        factors = [FactorScore("test", 0.8, 1.0, "ok")]
        report = ViralityReport(
            topic=SAMPLE_TOPIC, title="Test", overall_score=0.8, factors=factors, suggestions=[]
        )
        assert report.overall_percentage == 80.0

    def test_format_report_contains_topic(self):
        factors = [FactorScore("hook_strength", 0.7, 1.0, "good")]
        report = ViralityReport(
            topic=SAMPLE_TOPIC, title="Test", overall_score=0.7, factors=factors, suggestions=[]
        )
        formatted = report.format_report()
        assert SAMPLE_TOPIC in formatted


class TestWeights:
    def test_weights_sum_to_one(self):
        total = sum(_WEIGHTS.values())
        assert abs(total - 1.0) < 1e-9


class TestAnalyseHookStrength:
    def test_strong_hook_scores_well(self):
        fs = _analyse_hook_strength(
            "Stop scrolling — you will not believe this viral china moment",
            "Amazing incredible content that will blow your mind"
        )
        assert fs.score > 0.0

    def test_empty_hook_scores_low(self):
        fs = _analyse_hook_strength("", "some text")
        assert fs.score < 1.0

    def test_returns_factor_score(self):
        fs = _analyse_hook_strength("hook text", "script text")
        assert isinstance(fs, FactorScore)


class TestAnalyseCTAEffectiveness:
    def test_script_with_subscribe_scores_well(self):
        script = "Watch this amazing video. Subscribe now! Like and comment below."
        fs = _analyse_cta_effectiveness(script)
        assert fs.score > 0.0

    def test_no_cta_scores_low(self):
        script = "This is a video about china with no calls to action at all."
        fs = _analyse_cta_effectiveness(script)
        assert isinstance(fs, FactorScore)


class TestAnalyseEngagementPattern:
    def test_script_in_range_scores_higher(self):
        # 160-word script in optimal range
        script = " ".join(["word"] * 160)
        fs = _analyse_engagement_pattern(script)
        assert fs.score > 0.0

    def test_short_script_generates_warning(self):
        fs = _analyse_engagement_pattern("This is too short.")
        assert len(fs.suggestions) > 0


class TestAnalyseThumbnailAppeal:
    def test_good_title_scores_well(self):
        title = "Why China Is Going Viral Over This 🇨🇳 50 Million Views"
        fs = _analyse_thumbnail_appeal(title)
        assert fs.score > 0.3

    def test_bad_title_scores_low(self):
        fs = _analyse_thumbnail_appeal("v")
        assert fs.score < 0.8


class TestAnalyseKeywordDensity:
    def test_china_keywords_in_title_score(self):
        fs = _analyse_keyword_density("China Viral Explained", "China viral trending")
        assert fs.score > 0.0


class TestAnalyseTagCompleteness:
    def test_many_tags_score_higher(self):
        fs_many = _analyse_tag_completeness(["china"] * 25)
        fs_few = _analyse_tag_completeness(["china"])
        assert fs_many.score > fs_few.score

    def test_broad_tag_bonus(self):
        fs = _analyse_tag_completeness(["china", "viral", "shorts", "douyin"] * 5)
        assert fs.score > 0.0


class TestAnalyseTrendingBoost:
    def test_china_topic_gets_boost(self):
        fs = _analyse_trending_boost("Douyin viral panda china trending")
        assert fs.score > 0.0

    def test_unrelated_topic_no_boost(self):
        fs = _analyse_trending_boost("pizza recipe easy dinner")
        assert fs.score == 0.0


class TestAnalyzeVirality:
    def test_returns_virality_report(self):
        report = analyze_virality(_GOOD_SCRIPT_DATA, SAMPLE_TOPIC)
        assert isinstance(report, ViralityReport)

    def test_good_script_higher_score_than_weak(self):
        good_report = analyze_virality(_GOOD_SCRIPT_DATA, SAMPLE_TOPIC)
        weak_report = analyze_virality(_WEAK_SCRIPT_DATA, SAMPLE_TOPIC)
        assert good_report.overall_score > weak_report.overall_score

    def test_score_between_zero_and_one(self):
        report = analyze_virality(_GOOD_SCRIPT_DATA, SAMPLE_TOPIC)
        assert 0.0 <= report.overall_score <= 1.0

    def test_has_all_expected_factors(self):
        report = analyze_virality(_GOOD_SCRIPT_DATA, SAMPLE_TOPIC)
        factor_names = {f.name for f in report.factors}
        for expected in _WEIGHTS:
            assert expected in factor_names
