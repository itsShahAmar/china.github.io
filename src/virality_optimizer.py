"""virality_optimizer.py — Data-driven virality scoring engine for the Chinese
Viral Videos Factory pipeline.

Analyses all key viral factors and returns a structured ``ViralityReport``
with an overall confidence score (0–100 %) and per-factor breakdowns so the
pipeline can log improvement suggestions before uploading.

Factors analysed
----------------
1. **Hook strength** — curiosity-gap detection, pattern-interrupt scoring,
   emotional trigger identification.
2. **CTA effectiveness** — number, type, and strategic placement of calls to
   action throughout the script.
3. **Engagement pattern** — watch-time retention signals, pacing, and
   cliffhanger density.
4. **Thumbnail appeal** — title length, contrast keywords, emoji usage,
   readability scoring.
5. **Audio balance** — estimated narration-to-music volume ratio check.
6. **Keyword density** — SEO term frequency in title + description.
7. **Trending topic boost** — alignment with known high-engagement Chinese viral topics.
8. **Tag completeness** — count, variety across tiers, character usage.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class FactorScore:
    """Score for a single virality factor."""

    name: str
    score: float        # 0.0–1.0
    max_score: float    # always 1.0 (normalised)
    details: str        # human-readable explanation
    suggestions: list[str] = field(default_factory=list)

    @property
    def percentage(self) -> float:
        """Return the score as a percentage (0–100)."""
        return round(self.score * 100, 1)


@dataclass
class ViralityReport:
    """Full virality analysis report for a single video."""

    topic: str
    title: str
    overall_score: float        # 0.0–1.0 weighted average
    factors: list[FactorScore]
    suggestions: list[str]
    generated_at: float = field(default_factory=time.time)

    @property
    def overall_percentage(self) -> float:
        """Overall virality confidence as a percentage (0–100)."""
        return round(self.overall_score * 100, 1)

    def format_report(self) -> str:
        """Return a human-readable multi-line summary of the report."""
        lines = [
            "=" * 60,
            "🔥 Virality Analysis Report",
            f"   Topic : {self.topic}",
            f"   Title : {self.title}",
            f"   Score : {self.overall_percentage:.1f}% confidence",
            "=" * 60,
        ]
        for factor in self.factors:
            bar_filled = int(factor.score * 20)
            bar = "█" * bar_filled + "░" * (20 - bar_filled)
            lines.append(f"  {factor.name:<28} [{bar}] {factor.percentage:.0f}%")
            lines.append(f"    → {factor.details}")
        if self.suggestions:
            lines.append("")
            lines.append("💡 Improvement suggestions:")
            for s in self.suggestions:
                lines.append(f"   • {s}")
        lines.append("=" * 60)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Factor weights (must sum to 1.0)
# ---------------------------------------------------------------------------

_WEIGHTS: dict[str, float] = {
    "hook_strength":      0.22,
    "cta_effectiveness":  0.15,
    "engagement_pattern": 0.15,
    "thumbnail_appeal":   0.12,
    "keyword_density":    0.12,
    "tag_completeness":   0.10,
    "trending_boost":     0.08,
    "audio_balance":      0.06,
}

assert abs(sum(_WEIGHTS.values()) - 1.0) < 1e-9, "Factor weights must sum to 1.0"


# ---------------------------------------------------------------------------
# Keyword databases
# ---------------------------------------------------------------------------

_HIGH_ENGAGEMENT_CHINA_TOPICS: frozenset[str] = frozenset({
    "china", "chinese", "douyin", "bilibili", "weibo", "xiaohongshu",
    "panda", "kung fu", "viral china", "china trend", "chinese culture",
    "street food", "noodle", "calligraphy", "martial arts", "challenge",
    "chinese elderly", "china construction", "china speed", "chinese student",
    "china technology", "street performer", "chinese market", "china funny",
    "chinese meme", "china internet", "china reaction", "bilibili trending",
    "douyin trending", "china parkour", "chinese talent", "china challenge",
    "chinese fireworks", "china prodigy", "chinese cooking", "china water park",
    "china anime", "chinese asmr", "china street",
})

_CURIOSITY_GAP_PHRASES: frozenset[str] = frozenset({
    "secret", "trick", "hack", "nobody tells you", "you had no idea",
    "hiding", "wrong this whole time", "until now", "finally", "real reason",
    "truth about", "why china", "never knew", "game changer",
    "you have been", "this changes everything", "before you watch",
})

_PATTERN_INTERRUPT_PHRASES: frozenset[str] = frozenset({
    "forget everything", "stop", "wait", "stop scrolling",
    "completely different", "not what you expect", "surprising", "shocking",
    "unexpected", "you will not believe", "this is not what you think",
})

_EMOTIONAL_TRIGGER_PHRASES: frozenset[str] = frozenset({
    "incredible", "amazing", "life changing", "never go back", "obsessed",
    "mind-blowing", "blown away", "jaw-dropping", "unbelievable",
    "first time", "my whole life", "actually love", "made me realize",
    "wish i knew", "nobody believes", "hits different", "level up",
    "superpower", "unlocked", "everyone is watching", "entire world",
    "us audiences", "americans", "explained", "cultural context",
    "going viral", "broke the internet", "50 million views",
})

_CTA_VERBS: frozenset[str] = frozenset({
    "subscribe", "follow", "like", "comment", "share", "save",
    "tag", "drop", "hit", "tap", "smash", "ring the bell",
})

_SEO_CHINA_KEYWORDS: frozenset[str] = frozenset({
    "china", "chinese", "viral", "explained", "trending", "douyin",
    "bilibili", "weibo", "culture", "reaction", "shorts", "amazing",
    "incredible", "how", "why", "what", "moment", "went viral",
})

_BROAD_TAGS: frozenset[str] = frozenset({
    "china", "chinese", "viral", "douyin", "bilibili", "shorts",
    "trending", "amazing", "incredible", "chinese culture",
    "china explained", "viral video", "china trending",
})


# ---------------------------------------------------------------------------
# Individual factor analysers
# ---------------------------------------------------------------------------

def _analyse_hook_strength(hook: str, script: str) -> FactorScore:
    """Score the hook for curiosity-gap, pattern-interrupt, and emotional triggers."""
    text = (hook + " " + script[:300]).lower()

    curiosity_hits = sum(1 for p in _CURIOSITY_GAP_PHRASES if p in text)
    interrupt_hits = sum(1 for p in _PATTERN_INTERRUPT_PHRASES if p in text)
    emotion_hits = sum(1 for p in _EMOTIONAL_TRIGGER_PHRASES if p in text)

    curiosity_score = min(curiosity_hits / 2, 1.0) * 0.3
    interrupt_score = min(interrupt_hits / 1, 1.0) * 0.2
    emotion_score = min(emotion_hits / 2, 1.0) * 0.5
    total = curiosity_score + interrupt_score + emotion_score

    # Bonus: hook opens with a number
    if re.match(r"^\d+", hook.strip()):
        total = min(total + 0.15, 1.0)

    # Bonus: ends with question mark (engagement signal)
    if hook.rstrip().endswith("?"):
        total = min(total + 0.1, 1.0)

    suggestions = []
    if emotion_hits == 0:
        suggestions.append("Add an emotional trigger phrase to the hook")
    if interrupt_hits == 0:
        suggestions.append("Open with a pattern-interrupt phrase like 'Stop scrolling'")
    if curiosity_hits == 0:
        suggestions.append("Add a curiosity-gap phrase like 'You had no idea' or 'Here is why'")

    return FactorScore(
        name="hook_strength",
        score=min(total, 1.0),
        max_score=1.0,
        details=f"curiosity={curiosity_hits}, interrupt={interrupt_hits}, emotion={emotion_hits}",
        suggestions=suggestions,
    )


def _analyse_cta_effectiveness(script: str) -> FactorScore:
    """Score CTA placement and variety."""
    lower = script.lower()
    verb_hits = sum(1 for v in _CTA_VERBS if v in lower)

    # Check placement: early (first 20%), middle, end
    total_chars = len(lower)
    early = lower[: total_chars // 5]
    end = lower[-(total_chars // 4):]
    has_early_cta = any(v in early for v in _CTA_VERBS)
    has_end_cta = any(v in end for v in _CTA_VERBS)

    score = min(verb_hits / 3, 1.0) * 0.6
    if has_end_cta:
        score = min(score + 0.25, 1.0)
    if has_early_cta:
        score = min(score + 0.15, 1.0)

    suggestions = []
    if not has_end_cta:
        suggestions.append("Add a subscribe/follow CTA at the end of the script")
    if verb_hits < 2:
        suggestions.append("Include at least 2 CTA verbs (subscribe, like, comment)")

    return FactorScore(
        name="cta_effectiveness",
        score=score,
        max_score=1.0,
        details=f"cta_verbs={verb_hits}, has_end_cta={has_end_cta}, has_early_cta={has_early_cta}",
        suggestions=suggestions,
    )


def _analyse_engagement_pattern(script: str) -> FactorScore:
    """Score watch-time retention signals in the script."""
    lower = script.lower()
    cliffhangers = sum(1 for p in (
        "here is why", "but wait", "here is the thing",
        "and then", "watch what happens", "you will not believe",
        "and this is where", "step", "first", "second", "third",
    ) if p in lower)

    questions = lower.count("?")
    word_count = len(script.split())
    pacing_ok = 130 <= word_count <= 230

    score = min(cliffhangers / 4, 1.0) * 0.5
    score += min(questions / 2, 1.0) * 0.2
    if pacing_ok:
        score = min(score + 0.3, 1.0)

    suggestions = []
    if not pacing_ok:
        suggestions.append(f"Aim for 150–220 words (current: {word_count})")
    if questions == 0:
        suggestions.append("Add at least one rhetorical question to boost engagement")

    return FactorScore(
        name="engagement_pattern",
        score=score,
        max_score=1.0,
        details=f"cliffhangers={cliffhangers}, questions={questions}, words={word_count}",
        suggestions=suggestions,
    )


def _analyse_thumbnail_appeal(title: str) -> FactorScore:
    """Score the title for thumbnail / clickthrough optimisation."""
    length = len(title)
    length_ok = 30 <= length <= 70
    has_number = bool(re.search(r"\d+", title))
    has_emoji = bool(re.search(r"[\U0001F300-\U0001FFFF]", title))
    has_china_kw = any(kw in title.lower() for kw in ("china", "chinese", "viral", "douyin", "bilibili"))

    score = 0.2  # baseline
    if length_ok:
        score += 0.3
    if has_number:
        score += 0.15
    if has_emoji:
        score += 0.15
    if has_china_kw:
        score += 0.2

    suggestions = []
    if not length_ok:
        suggestions.append(f"Keep title 30–70 chars (current: {length})")
    if not has_china_kw:
        suggestions.append("Include 'China' or 'Chinese' in the title for discoverability")
    if not has_number:
        suggestions.append("Consider adding a number to the title (e.g. '50 million views')")

    return FactorScore(
        name="thumbnail_appeal",
        score=min(score, 1.0),
        max_score=1.0,
        details=f"len={length}, has_number={has_number}, has_emoji={has_emoji}, has_china_kw={has_china_kw}",
        suggestions=suggestions,
    )


def _analyse_keyword_density(title: str, description: str) -> FactorScore:
    """Score SEO keyword density in title and description."""
    combined = (title + " " + description).lower()
    hits = sum(1 for kw in _SEO_CHINA_KEYWORDS if kw in combined)
    score = min(hits / 8, 1.0)
    suggestions = []
    if hits < 4:
        suggestions.append(
            "Include more SEO keywords like 'china', 'viral', 'explained', 'douyin' in description"
        )
    return FactorScore(
        name="keyword_density",
        score=score,
        max_score=1.0,
        details=f"seo_hits={hits}",
        suggestions=suggestions,
    )


def _analyse_tag_completeness(tags: list[str]) -> FactorScore:
    """Score tag quantity and quality."""
    n = len(tags)
    has_broad = any(t.lower() in _BROAD_TAGS for t in tags)
    char_total = sum(len(t) for t in tags)

    score = min(n / 20, 1.0) * 0.6
    if has_broad:
        score = min(score + 0.2, 1.0)
    if char_total > 200:
        score = min(score + 0.2, 1.0)

    suggestions = []
    if n < 15:
        suggestions.append(f"Add more tags (current: {n}, target: 20–30)")
    if not has_broad:
        suggestions.append("Include broad tags like 'china', 'viral', 'shorts'")

    return FactorScore(
        name="tag_completeness",
        score=score,
        max_score=1.0,
        details=f"tag_count={n}, char_total={char_total}, has_broad={has_broad}",
        suggestions=suggestions,
    )


def _analyse_trending_boost(topic: str) -> FactorScore:
    """Score alignment with known high-engagement Chinese viral topics."""
    lower = topic.lower()
    hits = sum(1 for kw in _HIGH_ENGAGEMENT_CHINA_TOPICS if kw in lower)
    score = min(hits / 3, 1.0)
    suggestions = []
    if hits == 0:
        suggestions.append(
            "Align topic with proven viral Chinese content themes: panda, kung fu, street food, "
            "Douyin challenge, Bilibili moment"
        )
    return FactorScore(
        name="trending_boost",
        score=score,
        max_score=1.0,
        details=f"china_topic_hits={hits}",
        suggestions=suggestions,
    )


def _analyse_audio_balance(script: str) -> FactorScore:
    """Estimate audio balance based on script word density."""
    word_count = len(script.split())
    # Assume ~140 wpm narration speed
    estimated_duration = word_count / 140 * 60
    in_range = 25 <= estimated_duration <= 60

    score = 0.7 if in_range else 0.4
    suggestions = []
    if not in_range:
        suggestions.append(
            f"Estimated script duration ~{estimated_duration:.0f}s; target 25–60s for Shorts"
        )
    return FactorScore(
        name="audio_balance",
        score=score,
        max_score=1.0,
        details=f"estimated_duration={estimated_duration:.0f}s, in_range={in_range}",
        suggestions=suggestions,
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def analyze_virality(script_data: dict[str, Any], topic: str) -> ViralityReport:
    """Run the full virality analysis on a generated script.

    Args:
        script_data: Dict with keys: title, script, hook, tags, description.
        topic:       The original video topic string.

    Returns:
        A ViralityReport with an overall_score and per-factor breakdown.
    """
    title = script_data.get("title", "")
    script = script_data.get("script", "")
    hook = script_data.get("hook", script[:100])
    tags = script_data.get("tags", [])
    description = script_data.get("description", "")

    factors = [
        _analyse_hook_strength(hook, script),
        _analyse_cta_effectiveness(script),
        _analyse_engagement_pattern(script),
        _analyse_thumbnail_appeal(title),
        _analyse_keyword_density(title, description),
        _analyse_tag_completeness(tags),
        _analyse_trending_boost(topic),
        _analyse_audio_balance(script),
    ]

    # Weighted average
    factor_map = {f.name: f for f in factors}
    overall = sum(factor_map[name].score * weight for name, weight in _WEIGHTS.items())

    all_suggestions = [s for f in factors for s in f.suggestions]

    return ViralityReport(
        topic=topic,
        title=title,
        overall_score=overall,
        factors=factors,
        suggestions=all_suggestions,
    )
