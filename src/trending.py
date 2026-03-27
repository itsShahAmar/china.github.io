"""trending.py — Fetches and ranks trending Chinese viral topics for the
Chinese Viral Videos Factory pipeline.

Sources (in order of preference):
  1. NewsAPI     — searches for viral Chinese content news articles.
  2. YouTube Data API — searches for trending Chinese viral videos.
  3. Fallback static list — curated Chinese viral topic starters.
"""

from __future__ import annotations

import logging
import os
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Chinese viral keyword set used to filter / score topics
# ---------------------------------------------------------------------------

CHINESE_VIRAL_KEYWORDS: frozenset[str] = frozenset({
    "china",
    "chinese",
    "douyin",
    "bilibili",
    "viral china",
    "tiktok china",
    "weibo",
    "xiaohongshu",
    "rednote",
    "kung fu",
    "chinese food",
    "chinese culture",
    "china trend",
    "chinese meme",
    "incredible china",
    "amazing chinese",
    "chinese skill",
    "china funny",
    "chinese street",
    "china technology",
    "panda",
    "china news",
    "chinese student",
    "china viral",
    "street performer china",
    "chinese talent",
    "china challenge",
    "chinese elderly",
    "china construction",
    "chinese noodle",
    "chinese market",
    "chinese grandmother",
    "china viral video",
    "bilibili trending",
    "douyin trending",
    "chinese parkour",
    "chinese calligraphy",
    "chinese innovation",
    "china wildlife",
    "china amazing",
    "chinese internet",
    "china reaction",
    "chinese fireworks",
    "chinese prodigy",
    "chinese cooking hack",
    "china water park",
    "china anime",
    "chinese asmr",
    "china street food",
    "china crowd",
})

# ---------------------------------------------------------------------------
# Fallback topics (used when all APIs are unavailable)
# ---------------------------------------------------------------------------

_FALLBACK_TOPICS: list[str] = [
    "Incredible Chinese street food vendor skill",
    "Viral Chinese calligraphy artist",
    "Chinese grandma's amazing kung fu",
    "Bilibili viral gaming moment",
    "Chinese student solves impossible math problem live",
    "Douyin viral dance challenge China",
    "Chinese construction speed viral video",
    "Panda cam viral moment Chengdu",
    "Viral Chinese street performer crowd reaction",
    "Chinese TikTok comedy skit goes global",
    "Amazing Chinese noodle pulling technique",
    "Chinese elderly parkour master viral",
    "Weibo viral cat rescue story",
    "Chinese market viral bargaining video",
    "Incredible Chinese fireworks display",
    "Chinese kid prodigy chess master",
    "Viral Chinese cooking hack technique",
    "Chinese water park viral slide",
    "Bilibili anime fan art viral post",
    "Chinese street market asmr food video",
]


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _score_topic(topic: str) -> int:
    """Return a Chinese-viral-awareness score for *topic* (higher is better).

    Counts how many Chinese-viral keywords appear in the lower-cased topic
    string.  Topics that mention multiple keywords (e.g. "douyin viral
    dance china") score higher and are ranked first.
    """
    lower = topic.lower()
    return sum(1 for kw in CHINESE_VIRAL_KEYWORDS if kw in lower)


def _fetch_newsapi_topics(api_key: str) -> list[str]:
    """Query NewsAPI for articles about viral Chinese content.

    Returns a list of article headline strings, or an empty list on failure.
    """
    url = "https://newsapi.org/v2/everything"
    params: dict[str, Any] = {
        "q": "china viral OR douyin OR bilibili OR chinese trending",
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 20,
        "apiKey": api_key,
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        articles = resp.json().get("articles", [])
        return [a["title"] for a in articles if a.get("title")]
    except Exception as exc:  # noqa: BLE001
        logger.warning("NewsAPI fetch failed: %s", exc)
        return []


def _fetch_youtube_topics(api_key: str) -> list[str]:
    """Query YouTube Data API for trending Chinese viral video titles.

    Returns a list of video title strings, or an empty list on failure.
    """
    url = "https://www.googleapis.com/youtube/v3/search"
    params: dict[str, Any] = {
        "part": "snippet",
        "q": "china viral | douyin | bilibili | chinese trending",
        "type": "video",
        "order": "viewCount",
        "maxResults": 20,
        "key": api_key,
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        items = resp.json().get("items", [])
        return [item["snippet"]["title"] for item in items if item.get("snippet")]
    except Exception as exc:  # noqa: BLE001
        logger.warning("YouTube topics fetch failed: %s", exc)
        return []


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_trending_topics() -> list[str]:
    """Return a ranked list of trending Chinese viral topics.

    Tries NewsAPI and YouTube in sequence; falls back to the static curated
    list when both are unavailable.  Topics are deduplicated and sorted by
    Chinese-viral keyword score (descending).

    Returns:
        A list of topic strings.  Always contains at least the static
        fallback topics so the pipeline never gets an empty list.
    """
    newsapi_key = os.getenv("NEWSAPI_KEY", "")
    youtube_key = os.getenv("YOUTUBE_API_KEY", "")

    raw_topics: list[str] = []

    if newsapi_key:
        raw_topics.extend(_fetch_newsapi_topics(newsapi_key))

    if youtube_key:
        raw_topics.extend(_fetch_youtube_topics(youtube_key))

    # Always include fallback topics so we have a baseline
    raw_topics.extend(_FALLBACK_TOPICS)

    # Deduplicate while preserving relative order
    seen: set[str] = set()
    unique: list[str] = []
    for t in raw_topics:
        key = t.lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(t)

    # Sort by Chinese-viral-awareness score descending
    unique.sort(key=_score_topic, reverse=True)
    logger.info("get_trending_topics: returning %d topics", len(unique))
    return unique


def get_best_topic() -> str:
    """Return the single highest-scoring trending Chinese viral topic.

    Picks the top item from :func:`get_trending_topics`.  Falls back to
    a hard-coded safe topic if the list is somehow empty.

    Returns:
        A topic string suitable for passing to the script generator.
    """
    topics = get_trending_topics()
    if not topics:
        return "Incredible Chinese street food vendor skill"
    best = topics[0]
    logger.info("get_best_topic: selected '%s'", best)
    return best
