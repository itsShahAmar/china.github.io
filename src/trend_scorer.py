"""trend_scorer.py — Keyword-based relevance scorer for the Chinese Viral
Videos Factory pipeline.

Scores topic strings by their alignment with Chinese viral content keywords
and engagement signals.  Used by the trending module to rank topics before
passing the best one to the script generator.
"""

from __future__ import annotations

import re
from typing import Any

# ---------------------------------------------------------------------------
# Keyword sets
# ---------------------------------------------------------------------------

_CHINA_PRIMARY_KW: frozenset[str] = frozenset({
    # Platform keywords
    "douyin", "bilibili", "weibo", "xiaohongshu", "rednote", "kuaishou",
    # Country/culture
    "china", "chinese", "prc", "beijing", "shanghai", "chengdu", "guangzhou",
    # Content themes
    "kung fu", "panda", "noodle", "calligraphy", "street food", "fireworks",
    "martial arts", "acrobat", "chinese elderly", "chinese student",
    "china construction", "china technology", "chinese talent", "chinese meme",
    "china viral", "china trend", "chinese culture", "chinese innovation",
    "china challenge", "china parkour", "chinese dance", "chinese cooking",
    "chinese market", "china street", "chinese performer", "china prodigy",
    "china internet", "chinese social media",
})

_CHINA_SECONDARY_KW: frozenset[str] = frozenset({
    # Engagement/virality signals
    "viral", "trending", "going viral", "million views", "broke the internet",
    "incredible", "amazing", "unbelievable", "jaw-dropping", "mind-blowing",
    "you will not believe", "nobody expected", "shocked", "reaction",
    "went viral", "50 million", "100 million", "top video", "most viewed",
    # Platform signals
    "tiktok china", "tiktok", "short video", "live stream", "fan art",
    # General engagement
    "crowd", "audience", "performance", "skill", "talent", "master",
    "elderly", "grandma", "grandpa", "kid", "prodigy", "champion",
})

_FORBIDDEN_TERMS: frozenset[str] = frozenset({
    # Avoid politically sensitive/misleading framing
    "propaganda", "ccp overthrow", "genocide", "invasion", "espionage",
    "spy", "bioweapon", "coverup", "cover up", "banned in china",
    "censored",
    # Avoid adult/harmful content
    "nsfw", "explicit", "adult content", "violence", "murder", "attack",
    # Misinformation signals
    "fake news", "conspiracy", "hoax", "they don't want you to know",
    "deep state", "secret agenda",
})

# Weights
_PRIMARY_WEIGHT: float = 2.0
_SECONDARY_WEIGHT: float = 1.0
_FORBIDDEN_PENALTY: float = -10.0


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def score_topic(topic: str) -> float:
    """Score a topic string for Chinese viral content relevance.

    Args:
        topic: A topic string to score.

    Returns:
        A float score (higher is better).  Returns a large negative value
        if the topic contains forbidden terms.
    """
    lower = topic.lower()

    # Hard block: forbidden terms
    for term in _FORBIDDEN_TERMS:
        if term in lower:
            return _FORBIDDEN_PENALTY

    score = 0.0
    for kw in _CHINA_PRIMARY_KW:
        if kw in lower:
            score += _PRIMARY_WEIGHT
    for kw in _CHINA_SECONDARY_KW:
        if kw in lower:
            score += _SECONDARY_WEIGHT

    return score


def rank_topics(topics: list[str]) -> list[tuple[str, float]]:
    """Rank a list of topics by their Chinese viral content score.

    Args:
        topics: List of topic strings.

    Returns:
        A list of (topic, score) tuples sorted by score descending.
        Topics with forbidden terms are excluded.
    """
    scored = [(t, score_topic(t)) for t in topics]
    # Filter out hard-blocked topics
    filtered = [(t, s) for t, s in scored if s > _FORBIDDEN_PENALTY + 1]
    return sorted(filtered, key=lambda x: x[1], reverse=True)


def is_topic_safe(topic: str) -> bool:
    """Return True if the topic does not contain forbidden terms.

    Args:
        topic: The topic string to check.

    Returns:
        True if safe, False if a forbidden term is found.
    """
    lower = topic.lower()
    return not any(term in lower for term in _FORBIDDEN_TERMS)


def get_top_topic(topics: list[str]) -> str | None:
    """Return the highest-scoring safe topic from a list.

    Args:
        topics: List of topic strings.

    Returns:
        The best topic string, or None if the list is empty or all topics
        are blocked.
    """
    ranked = rank_topics(topics)
    if not ranked:
        return None
    return ranked[0][0]
