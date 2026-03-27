"""scriptwriter.py — AI-powered script generator for the Chinese Viral Videos
Factory pipeline.

Generates scripts that EXPLAIN viral Chinese platform videos (from Douyin,
Bilibili, Weibo, Xiaohongshu, Kuaishou) to US English-speaking audiences in
engaging, conversational, polished American English.

Script structure
----------------
1. **HOOK** — first 2–3 sentences that grab attention with the viral moment.
2. **WHAT IS HAPPENING** — plain-English explanation of the viral content.
3. **WHY IT IS AMAZING / FUNNY / INTERESTING** — the payoff for US audiences.
4. **CULTURAL CONTEXT** — brief background when needed to understand the clip.
5. **CTA** — subscribe / follow / comment call-to-action.

Function
--------
``generate_script(topic)`` → ``dict`` with keys:
    title, script, caption_script, hook, scenes, tags, description
"""

from __future__ import annotations

import logging
import os
import random
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Hook templates
# ---------------------------------------------------------------------------

_HOOK_TEMPLATES: list[str] = [
    "You will not believe what this Chinese grandma just did.",
    "This video from China has 50 million views and now you know why.",
    "China just went viral again, and this time it is because of {topic}.",
    "Americans had no idea this was happening in China until this video dropped.",
    "This is what 1.4 billion people have been watching all week.",
    "Stop what you are doing — this clip from China is unreal.",
    "This one video explains so much about Chinese culture.",
    "60 million views. China. And it is all about {topic}.",
    "The internet in China just lost its mind over this.",
    "Every single person in China is talking about this right now.",
    "If you have not seen this Chinese viral moment yet, you are missing out.",
    "This is what happens when Chinese talent meets the internet.",
    "China did it again, and the whole world is watching.",
    "This Chinese clip just broke records on Douyin.",
    "Bilibili is going crazy over this — and once you see it, you will too.",
]

# ---------------------------------------------------------------------------
# Script templates by category
# ---------------------------------------------------------------------------

_SCRIPT_TEMPLATES: dict[str, str] = {
    "informative": (
        "{hook} "
        "What you are looking at is {topic}. "
        "This is a phenomenon that has taken Chinese social media by storm, "
        "racking up tens of millions of views on platforms like Douyin and Bilibili. "
        "Here is what is actually happening: {explanation}. "
        "Now here is why this matters: {significance}. "
        "In China, this kind of content resonates so deeply because {cultural_context}. "
        "And now that you understand it, you can see exactly why it went viral. "
        "If you want more content explaining what is trending in China, subscribe and ring the bell."
    ),
    "funny": (
        "{hook} "
        "So here is the setup: {topic}. "
        "And then — you guessed it — everything goes perfectly wrong in the most hilarious way. "
        "{explanation}. "
        "The reaction from the crowd? Priceless. "
        "This clip spread across Weibo and Douyin in under 24 hours because {significance}. "
        "Honestly, this level of comedy does not need a translation. "
        "Comment below with what you think happened next. "
        "And subscribe for more of the funniest content coming out of China right now."
    ),
    "entertainment": (
        "{hook} "
        "What you are about to see is {topic}. "
        "This performance has been shared millions of times across Chinese platforms "
        "and it is not hard to see why. "
        "{explanation}. "
        "The skill, the precision, the sheer dedication on display here — "
        "this is what goes viral in China when talent meets the right moment. "
        "{cultural_context}. "
        "This is the kind of content that reminds you how much incredible talent exists in the world. "
        "Subscribe and follow for the most impressive viral content coming out of China every week."
    ),
}

# ---------------------------------------------------------------------------
# Scene description templates
# ---------------------------------------------------------------------------

_SCENE_TEMPLATES: list[list[str]] = [
    [
        "crowd watching street performer china",
        "people reacting surprised outdoor china",
        "viral moment crowd cheering asia",
        "street performance skill china",
        "city street people gathering china",
    ],
    [
        "chinese elderly master skill demonstration",
        "amazing skill technique close up",
        "crowd reaction applause china street",
        "chinese culture traditional art performance",
        "viral video china social media",
    ],
    [
        "chinese market busy street vendors",
        "people laughing funny reaction outdoor",
        "chinese food cooking technique close up",
        "urban china street scene crowded",
        "viral challenge people participating china",
    ],
]

# ---------------------------------------------------------------------------
# Tag pools
# ---------------------------------------------------------------------------

_BASE_TAGS: list[str] = [
    "china viral",
    "chinese viral video",
    "viral china",
    "china content",
    "chinese internet",
    "douyin viral",
    "bilibili",
    "china explained",
    "chinese culture",
    "viral video",
    "china trending",
    "chinese social media",
    "what is trending in china",
    "china shorts",
    "viral shorts",
    "#shorts",
    "chinese memes",
    "china reaction",
    "amazing china",
    "incredible china",
    "chinese talent",
    "china funny",
    "douyin",
    "weibo",
    "xiaohongshu",
    "china tiktok",
    "china goes viral",
]

# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _pick_hook(topic: str) -> str:
    """Return a formatted hook string for the given topic."""
    template = random.choice(_HOOK_TEMPLATES)
    return template.format(topic=topic.lower())


def _pick_scenes() -> list[str]:
    """Return a list of scene description strings."""
    return list(random.choice(_SCENE_TEMPLATES))


def _pick_category(topic: str) -> str:
    """Guess the best content category for the topic."""
    lower = topic.lower()
    if any(w in lower for w in ("funny", "comedy", "meme", "hilarious", "fail", "awkward")):
        return "funny"
    if any(w in lower for w in (
        "performer", "talent", "skill", "dance", "challenge", "parkour", "martial",
        "kung fu", "acrobat", "performance", "sport",
    )):
        return "entertainment"
    return "informative"


def _build_template_script(topic: str, category: str) -> dict[str, Any]:
    """Build a template-based script when AI is unavailable."""
    hook = _pick_hook(topic)
    explanation = f"a video showing {topic} captivated millions of viewers"
    significance = "it captures something authentic and relatable that transcends language barriers"
    cultural_context = (
        "content that showcases individual skill and community spirit always resonates deeply"
    )

    template = _SCRIPT_TEMPLATES.get(category, _SCRIPT_TEMPLATES["informative"])
    script = template.format(
        hook=hook,
        topic=topic,
        explanation=explanation,
        significance=significance,
        cultural_context=cultural_context,
    )

    title = f"Why China Is Going Viral Over {topic} 🇨🇳"
    description = (
        f"In this video, we break down exactly why {topic} has taken Chinese social media "
        "by storm. From Douyin to Bilibili, this viral moment is everywhere in China — "
        "and now we explain it for US audiences.\n\n"
        "Subscribe for daily viral Chinese content explained in English!\n\n"
        "#china #viral #chinese #douyin #bilibili #shorts"
    )
    tags = list(_BASE_TAGS)
    topic_words = topic.lower().split()
    tags.extend(topic_words[:5])

    scenes = _pick_scenes()

    return {
        "title": title,
        "script": script,
        "caption_script": script,
        "hook": hook,
        "scenes": scenes,
        "tags": tags[:30],
        "description": description,
    }


def _call_openrouter(topic: str, api_key: str) -> dict[str, Any] | None:
    """Call OpenRouter AI to generate a script.  Returns None on failure."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/china-viral-factory",
        "X-Title": "Chinese Viral Videos Factory",
    }
    prompt = (
        f"You are a YouTube Shorts scriptwriter creating engaging content for US audiences "
        f"about viral Chinese social media videos.\n\n"
        f"Topic: {topic}\n\n"
        f"Write a YouTube Shorts narration script (150-220 words) that:\n"
        f"1. Opens with a dramatic HOOK (first 2-3 sentences)\n"
        f"2. Explains what is happening in plain American English\n"
        f"3. Explains why it is amazing/funny/interesting to a US viewer\n"
        f"4. Provides brief cultural context about Chinese internet culture\n"
        f"5. Ends with a subscribe/follow CTA\n\n"
        f"Also provide:\n"
        f"- A YouTube title (max 70 chars, must be engaging)\n"
        f"- 5 scene descriptions for stock footage search\n"
        f"- 20 relevant hashtags/tags\n"
        f"- A YouTube description (3-4 sentences)\n\n"
        f"Format your response as:\n"
        f"TITLE: ...\n"
        f"HOOK: ...\n"
        f"SCRIPT: ...\n"
        f"SCENES: scene1 | scene2 | scene3 | scene4 | scene5\n"
        f"TAGS: tag1, tag2, tag3...\n"
        f"DESCRIPTION: ..."
    )
    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 800,
        "temperature": 0.85,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return _parse_ai_response(content, topic)
    except Exception as exc:  # noqa: BLE001
        logger.warning("OpenRouter call failed: %s", exc)
        return None


def _parse_ai_response(content: str, topic: str) -> dict[str, Any]:
    """Parse the structured AI response into the standard script dict."""
    lines = content.strip().split("\n")
    result: dict[str, str | list[str]] = {}
    current_key = None
    buffer: list[str] = []

    key_map = {
        "TITLE:": "title",
        "HOOK:": "hook",
        "SCRIPT:": "script",
        "SCENES:": "scenes_raw",
        "TAGS:": "tags_raw",
        "DESCRIPTION:": "description",
    }

    for line in lines:
        matched = False
        for prefix, key in key_map.items():
            if line.startswith(prefix):
                if current_key and buffer:
                    result[current_key] = " ".join(buffer).strip()
                current_key = key
                buffer = [line[len(prefix):].strip()]
                matched = True
                break
        if not matched and current_key:
            buffer.append(line.strip())

    if current_key and buffer:
        result[current_key] = " ".join(buffer).strip()

    title = str(result.get("title", f"China Goes Viral: {topic}"))
    hook = str(result.get("hook", _pick_hook(topic)))
    script = str(result.get("script", ""))
    if not script:
        script = hook
    description = str(result.get("description", ""))

    scenes_raw = str(result.get("scenes_raw", ""))
    scenes = [s.strip() for s in scenes_raw.split("|") if s.strip()] if scenes_raw else _pick_scenes()

    tags_raw = str(result.get("tags_raw", ""))
    tags = [t.strip().lstrip("#") for t in tags_raw.split(",") if t.strip()] if tags_raw else list(_BASE_TAGS)
    for base_tag in _BASE_TAGS[:10]:
        if base_tag not in tags:
            tags.append(base_tag)

    return {
        "title": title[:100],
        "script": script,
        "caption_script": script,
        "hook": hook,
        "scenes": scenes[:8],
        "tags": tags[:30],
        "description": description,
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_script(topic: str) -> dict[str, Any]:
    """Generate a YouTube Shorts script explaining a viral Chinese video to US audiences.

    Attempts to use OpenRouter AI for a high-quality script.  Falls back to
    curated templates if AI is unavailable or the API call fails.

    Args:
        topic: The viral Chinese video topic (e.g. "Incredible Chinese street food vendor skill").

    Returns:
        A dict with keys: title, script, caption_script, hook, scenes, tags, description.
    """
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    category = _pick_category(topic)

    if api_key:
        logger.info("Attempting AI script generation for topic: %s", topic)
        ai_result = _call_openrouter(topic, api_key)
        if ai_result:
            logger.info("AI script generation succeeded")
            return ai_result
        logger.warning("AI script generation failed, falling back to template")

    logger.info("Using template script for topic: %s (category: %s)", topic, category)
    return _build_template_script(topic, category)
