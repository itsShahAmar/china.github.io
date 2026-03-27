"""enhanced_scriptwriter.py — Enhanced step-by-step explanation script generator
for the Chinese Viral Videos Factory pipeline.

Generates a detailed, scene-by-scene explanation script that walks US viewers
through viral Chinese platform videos with:
  - Dramatic opening hook
  - Step-by-step breakdown of what viewers see
  - Cultural context notes
  - Reaction prompts for the US audience
  - Summary and CTA

Function
--------
``generate_enhanced_script(topic)`` → ``dict`` (same format as generate_script)
"""

from __future__ import annotations

import logging
import os
import random
from typing import Any

import requests

from src.scriptwriter import (
    _BASE_TAGS,
    _HOOK_TEMPLATES,
    _pick_category,
    _pick_hook,
    _pick_scenes,
    _parse_ai_response,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Enhanced template structure
# ---------------------------------------------------------------------------

_ENHANCED_TEMPLATES: dict[str, str] = {
    "informative": (
        "{hook} "
        "Here is what is actually happening: {topic}. "
        "Step one — look at the setup. {step1}. "
        "Step two — watch what happens next. {step2}. "
        "Step three — here is the payoff that made this go viral. {step3}. "
        "Why is this going viral? Because {why_viral}. "
        "Cultural insight: In China, {cultural_insight}. "
        "What Americans are saying: viewers in the US are calling this "
        "'{us_reaction}'. "
        "If this kind of content fascinates you as much as it does us, "
        "subscribe and hit the bell — we break down the best of Chinese internet every single day."
    ),
    "funny": (
        "{hook} "
        "Okay let me break this down for you. "
        "First — {step1}. "
        "Then — {step2}. "
        "And then the moment that broke the Chinese internet: {step3}. "
        "Why is everyone in China laughing? Because {why_viral}. "
        "A little context: {cultural_insight}. "
        "US viewers are losing it over this, calling it '{us_reaction}'. "
        "Comment below with what you would have done in this situation. "
        "Subscribe for daily Chinese viral content — we find the funniest stuff so you do not have to."
    ),
    "entertainment": (
        "{hook} "
        "Let me show you exactly what makes this performance so unbelievable. "
        "Watch the beginning: {step1}. "
        "Now the build-up: {step2}. "
        "And then the climax that made 40 million people stop scrolling: {step3}. "
        "Why this is going viral: {why_viral}. "
        "Cultural context: {cultural_insight}. "
        "The global reaction: people are calling this '{us_reaction}'. "
        "Subscribe and follow for the most jaw-dropping talent content coming out of China each week."
    ),
}

# ---------------------------------------------------------------------------
# Template filling helpers
# ---------------------------------------------------------------------------

_STEP1_PHRASES: list[str] = [
    "the scene is completely ordinary at first",
    "it starts just like any other day",
    "nobody in the crowd suspects what is about to happen",
    "the setup looks completely normal",
    "everything appears perfectly routine",
]

_STEP2_PHRASES: list[str] = [
    "then something shifts — you can feel the energy in the air change",
    "and then the moment of skill or surprise begins to unfold",
    "the crowd starts to notice something extraordinary is happening",
    "it is at this point that viewers start to realize this is not ordinary",
    "this is where it gets interesting — watch closely",
]

_STEP3_PHRASES: list[str] = [
    "the final reveal leaves everyone absolutely speechless",
    "the execution is so perfect the crowd erupts",
    "the punchline lands and the internet explodes",
    "the skill on display is genuinely world class",
    "this is the moment that got clipped and shared millions of times",
]

_WHY_VIRAL_PHRASES: list[str] = [
    "it captures something real, raw, and completely unexpected",
    "the authenticity of the moment is impossible to fake",
    "it combines skill, surprise, and a perfectly timed reaction",
    "it crosses every cultural and language barrier instantly",
    "China has been waiting for exactly this kind of moment",
]

_CULTURAL_INSIGHT_PHRASES: list[str] = [
    "content that celebrates everyday people doing extraordinary things always goes viral",
    "this type of skill is celebrated and respected across all generations",
    "street culture and public performance have deep roots in Chinese society",
    "platforms like Douyin and Bilibili reward this kind of authentic, unscripted content",
    "the community aspect of sharing amazing moments is a core part of Chinese internet culture",
]

_US_REACTION_PHRASES: list[str] = [
    "absolutely insane, we need more of this",
    "why did nobody tell me about Chinese internet before",
    "this is the content I did not know I needed",
    "China is on another level",
    "how is this real life",
]


def _build_enhanced_template(topic: str, category: str) -> dict[str, Any]:
    """Build an enhanced template-based script."""
    hook = _pick_hook(topic)
    template = _ENHANCED_TEMPLATES.get(category, _ENHANCED_TEMPLATES["informative"])

    script = template.format(
        hook=hook,
        topic=topic,
        step1=random.choice(_STEP1_PHRASES),
        step2=random.choice(_STEP2_PHRASES),
        step3=random.choice(_STEP3_PHRASES),
        why_viral=random.choice(_WHY_VIRAL_PHRASES),
        cultural_insight=random.choice(_CULTURAL_INSIGHT_PHRASES),
        us_reaction=random.choice(_US_REACTION_PHRASES),
    )

    title = f"Breaking Down Why China Is Obsessed with {topic} 🇨🇳"
    description = (
        f"We break down step by step why {topic} went viral across Chinese social media. "
        "From Douyin to Bilibili, this is the content capturing China right now — "
        "explained in plain English for US audiences.\n\n"
        "Subscribe for daily viral Chinese content explained!\n\n"
        "#china #viral #chinese #douyin #shorts"
    )
    tags = list(_BASE_TAGS)
    tags.extend(["china breakdown", "china explained step by step", "chinese viral explained"])

    return {
        "title": title[:100],
        "script": script,
        "caption_script": script,
        "hook": hook,
        "scenes": _pick_scenes(),
        "tags": tags[:30],
        "description": description,
    }


def _call_openrouter_enhanced(topic: str, api_key: str) -> dict[str, Any] | None:
    """Call OpenRouter AI for an enhanced step-by-step script."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/china-viral-factory",
        "X-Title": "Chinese Viral Videos Factory",
    }
    prompt = (
        f"You are a YouTube Shorts scriptwriter creating step-by-step explanation videos "
        f"about viral Chinese social media content for US English-speaking audiences.\n\n"
        f"Topic: {topic}\n\n"
        f"Write an enhanced step-by-step narration script (160-220 words) that:\n"
        f"1. Opens with a DRAMATIC HOOK\n"
        f"2. Says 'Here is what is actually happening:' then explains step by step\n"
        f"3. Covers: setup, build-up, and the viral payoff moment\n"
        f"4. Includes 'Why this is going viral:' section\n"
        f"5. Includes 'Cultural insight:' about Chinese internet culture\n"
        f"6. Includes 'What Americans are saying:' reaction quote\n"
        f"7. Ends with a subscribe CTA\n\n"
        f"Also provide:\n"
        f"- A YouTube title (max 70 chars)\n"
        f"- 5 scene descriptions for stock footage search\n"
        f"- 20 relevant hashtags/tags\n"
        f"- A YouTube description (3-4 sentences)\n\n"
        f"Format:\n"
        f"TITLE: ...\nHOOK: ...\nSCRIPT: ...\nSCENES: s1 | s2 | s3 | s4 | s5\n"
        f"TAGS: t1, t2...\nDESCRIPTION: ..."
    )
    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 900,
        "temperature": 0.85,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return _parse_ai_response(content, topic)
    except Exception as exc:  # noqa: BLE001
        logger.warning("OpenRouter enhanced call failed: %s", exc)
        return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_enhanced_script(topic: str) -> dict[str, Any]:
    """Generate an enhanced step-by-step explanation script for a viral Chinese video topic.

    Attempts OpenRouter AI first; falls back to templates.

    Args:
        topic: The viral Chinese video topic string.

    Returns:
        A dict with keys: title, script, caption_script, hook, scenes, tags, description.
    """
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    category = _pick_category(topic)

    if api_key:
        logger.info("Attempting enhanced AI script generation for: %s", topic)
        ai_result = _call_openrouter_enhanced(topic, api_key)
        if ai_result:
            logger.info("Enhanced AI script generation succeeded")
            return ai_result
        logger.warning("Enhanced AI script generation failed, using template")

    logger.info("Using enhanced template for topic: %s (category: %s)", topic, category)
    return _build_enhanced_template(topic, category)
