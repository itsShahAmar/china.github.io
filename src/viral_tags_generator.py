"""viral_tags_generator.py — Tiered viral tag and description generator for the
Chinese Viral Videos Factory pipeline.

Generates optimised YouTube tags across three tiers for maximum discoverability:
  Tier 1 — broad high-traffic tags (reach)
  Tier 2 — niche content-specific tags (relevance)
  Tier 3 — trending hashtag-style tags (discovery)
"""

from __future__ import annotations

import logging
import random
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Tag pools
# ---------------------------------------------------------------------------

TIER1_BROAD: list[str] = [
    "china",
    "chinese",
    "viral",
    "china viral",
    "chinese content",
    "douyin",
    "bilibili",
    "shorts",
    "trending",
    "asia",
    "amazing",
    "incredible",
    "chinese culture",
    "china explained",
    "viral video",
    "funny china",
    "china funny",
    "chinese viral video",
    "china trending",
    "amazing china",
    "china shorts",
    "viral shorts",
    "chinese internet",
    "china internet",
    "what is happening in china",
    "#shorts",
    "viral content",
    "chinese social media",
    "china reaction",
    "china 2024",
]

TIER2_NICHE: list[str] = [
    "douyin viral",
    "bilibili viral",
    "weibo trending",
    "xiaohongshu",
    "kuaishou viral",
    "china street food",
    "chinese street performer",
    "kung fu master",
    "chinese elderly skill",
    "panda viral",
    "chinese meme",
    "chinese cooking technique",
    "chinese market",
    "china construction speed",
    "china technology viral",
    "chinese calligraphy",
    "chinese talent show",
    "china challenge",
    "chinese noodle pulling",
    "chinese dance viral",
    "china parkour",
    "chinese student viral",
    "china reaction video",
    "china explained english",
    "china tiktok",
    "best of bilibili",
    "best of douyin",
    "china viral moment",
    "chinese viral culture",
    "china for americans",
]

TIER3_TRENDING: list[str] = [
    "chinagoesviralhere",
    "chineseviral",
    "chinareactions",
    "chinatiktok",
    "douyinviral",
    "bilibilimoment",
    "chinaexplained",
    "weiboviral",
    "asianviral",
    "chinafunny",
    "chinesememes",
    "viralchina",
    "chinamoment",
    "chinastreet",
    "chineseskill",
    "chinatrending",
    "chinashorts",
    "douyinchina",
    "bilibilitrending",
    "chineseinternet",
    "chinaculture",
    "chinacrazy",
    "amazingchina",
    "incrediblechina",
    "chinesetalent",
    "chinachallenge",
    "chinapanda",
    "chinesefood",
    "chinacity",
    "chinanews2024",
]

# ---------------------------------------------------------------------------
# Content category → niche tag mapping
# ---------------------------------------------------------------------------

CONTENT_TAG_MAP: dict[str, list[str]] = {
    "funny": [
        "china funny", "chinese meme", "chinese comedy", "china fail",
        "chinese viral comedy", "china laugh", "funnychina", "chinesehumor",
    ],
    "informative": [
        "china explained", "chinese culture explained", "china facts",
        "learn about china", "china for beginners", "china education",
        "chinaexplained", "chineseculturefacts",
    ],
    "entertainment": [
        "chinese talent", "china performer", "chinese street performance",
        "china amazing skill", "chinese viral talent", "chineseperformer",
        "chinaperformance", "chineseskillviral",
    ],
    "street food": [
        "china street food", "chinese food viral", "chinese cooking",
        "chinastreetfood", "chinesefoodviral", "chinesecooking",
    ],
    "kung fu": [
        "kung fu viral", "chinese martial arts", "china martial arts",
        "kungfumaster", "chinesemartialarts", "chinakungfu",
    ],
    "technology": [
        "china technology", "chinese innovation", "china tech viral",
        "chinatech", "chineseinnovation", "chinatechnology",
    ],
    "panda": [
        "panda viral", "panda cute", "china panda", "chengdu panda",
        "pandaviral", "cutepanda", "chinapanda",
    ],
}


# ---------------------------------------------------------------------------
# Description templates
# ---------------------------------------------------------------------------

_DESCRIPTION_TEMPLATES: list[str] = [
    (
        "This video explains why {topic} has gone viral across Chinese social media platforms "
        "including Douyin, Bilibili, and Weibo. We break it down in plain English for US audiences. "
        "Subscribe for daily viral Chinese content explained — new video every day!\n\n"
        "📱 Follow us for more: China viral content, explained for English speakers.\n\n"
        "{hashtags}"
    ),
    (
        "Millions of people in China are watching {topic} right now. Here is why it matters "
        "and what it tells us about Chinese internet culture. "
        "Subscribe for the best viral content from China, explained for American audiences!\n\n"
        "🔔 New Chinese viral video every day — subscribe and hit the bell!\n\n"
        "{hashtags}"
    ),
    (
        "We found {topic} trending on Chinese social media and broke it down so you do not "
        "need to speak Mandarin to understand why it went viral. "
        "This channel explains the best of Chinese internet culture for global audiences.\n\n"
        "👇 Subscribe below — we post every single day.\n\n"
        "{hashtags}"
    ),
]


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def generate_tags(
    topic: str,
    category: str = "informative",
    n_tier1: int = 8,
    n_tier2: int = 8,
    n_tier3: int = 8,
) -> list[str]:
    """Generate a full optimised tag list for a Chinese viral video.

    Args:
        topic:    The video topic string (words extracted as tags).
        category: Content category for niche tag selection.
        n_tier1:  Number of broad tags to include.
        n_tier2:  Number of niche tags to include.
        n_tier3:  Number of trending hashtag tags to include.

    Returns:
        A deduplicated list of up to 30 tags.
    """
    tags: list[str] = []

    # Always include top tier-1 tags
    tags.extend(TIER1_BROAD[:n_tier1])

    # Random selection from tier-2
    tier2_pool = list(TIER2_NICHE)
    random.shuffle(tier2_pool)
    tags.extend(tier2_pool[:n_tier2])

    # Category-specific niche tags
    cat_tags = CONTENT_TAG_MAP.get(category.lower(), CONTENT_TAG_MAP["informative"])
    tags.extend(cat_tags[:4])

    # Tier-3 trending
    tier3_pool = list(TIER3_TRENDING)
    random.shuffle(tier3_pool)
    tags.extend(tier3_pool[:n_tier3])

    # Topic words
    topic_words = [w.strip(".,!?").lower() for w in topic.split() if len(w) > 2]
    tags.extend(topic_words[:5])

    # Deduplicate
    seen: set[str] = set()
    unique: list[str] = []
    for t in tags:
        if t.lower() not in seen:
            seen.add(t.lower())
            unique.append(t)

    return unique[:30]


def generate_viral_description(topic: str, tags: list[str]) -> str:
    """Generate a YouTube description optimised for the Chinese viral content channel.

    Args:
        topic: The video topic string.
        tags:  The tag list (used to generate hashtag footer).

    Returns:
        A formatted YouTube description string.
    """
    hashtag_list = ["#" + t.replace(" ", "").lower() for t in tags[:10] if not t.startswith("#")]
    hashtags = " ".join(hashtag_list)
    template = random.choice(_DESCRIPTION_TEMPLATES)
    return template.format(topic=topic, hashtags=hashtags)


def get_tag_count_summary(tags: list[str]) -> dict[str, int]:
    """Return a breakdown of tag counts.

    Args:
        tags: The complete tag list.

    Returns:
        A dict with 'total', 'tier1', 'tier2', 'tier3' counts.
    """
    tier1_set = set(t.lower() for t in TIER1_BROAD)
    tier2_set = set(t.lower() for t in TIER2_NICHE)
    tier3_set = set(t.lower() for t in TIER3_TRENDING)

    t1 = sum(1 for t in tags if t.lower() in tier1_set)
    t2 = sum(1 for t in tags if t.lower() in tier2_set)
    t3 = sum(1 for t in tags if t.lower() in tier3_set)

    return {"total": len(tags), "tier1": t1, "tier2": t2, "tier3": t3}
