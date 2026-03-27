"""cta_engine.py — Hook and Call-to-Action injection engine for the
Chinese Viral Videos Factory pipeline.

Provides data-driven CTA generation, A/B variant support, and hook templates
optimised for viral Chinese content YouTube Shorts.
"""

from __future__ import annotations

import enum
import random
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class CTAStrategy(enum.Enum):
    """CTA placement strategy."""
    HOOK_ONLY = "hook_only"
    END_ONLY = "end_only"
    SANDWICH = "sandwich"        # hook + end
    TRIPLE = "triple"            # hook + middle + end
    MINIMAL = "minimal"          # end only, very short


class CTAType(enum.Enum):
    """Type of CTA."""
    SUBSCRIBE = "subscribe"
    FOLLOW = "follow"
    COMMENT = "comment"
    SHARE = "share"
    LIKE = "like"
    SAVE = "save"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class CTAContext:
    """Context passed to the CTA engine to customise outputs."""
    topic: str
    category: str = "informative"
    target_audience: str = "us-english"
    channel_theme: str = "chinese viral content"
    video_duration: float = 45.0   # seconds
    ab_variant: str = "A"


@dataclass
class InjectedScript:
    """Script with CTAs injected."""
    original_script: str
    injected_script: str
    hook: str
    cta_end: str
    strategy: CTAStrategy
    ab_variant: str
    hooks_used: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Hook templates
# ---------------------------------------------------------------------------

_HOOK_TEMPLATES: list[str] = [
    "Stop scrolling — this Chinese video is about to change what you know about China.",
    "You have been missing the best content from China — here is the fix.",
    "This is what 50 million Chinese viewers already know.",
    "China just broke the internet and most Americans have no idea.",
    "One clip. From China. And it is all anyone is talking about.",
    "The Chinese internet is going crazy right now and here is why.",
    "If you only watch one video about China today, make it this one.",
    "This is the video that made all of China stop scrolling.",
    "Nobody in the US is talking about this yet — but they will be.",
    "Warning: once you see what China is doing, you cannot unsee it.",
    "Fifty million views on Douyin. Here is why.",
    "This Chinese viral moment explains everything about Chinese culture.",
    "China did something incredible and the whole world is finally noticing.",
    "This is not just viral in China — this is about to be viral everywhere.",
    "You thought you understood China. This video says otherwise.",
]

# ---------------------------------------------------------------------------
# CTA templates by type
# ---------------------------------------------------------------------------

_CTA_TEMPLATES: dict[CTAType, list[str]] = {
    CTAType.SUBSCRIBE: [
        "Subscribe for the best viral Chinese content explained in English — every single day.",
        "Hit subscribe if you want to understand what China is actually talking about.",
        "Subscribe and never miss a viral moment from China.",
        "If this was interesting, subscribe — we post the best of Chinese internet daily.",
        "Subscribe to keep up with what is going viral in China right now.",
    ],
    CTAType.COMMENT: [
        "Drop a comment — did you know this was happening in China?",
        "Comment below: what surprises you most about Chinese internet culture?",
        "Let me know in the comments — have you ever seen anything like this before?",
        "Comment 'CHINA' if this blew your mind.",
        "Tell me in the comments what you want to know about China next.",
    ],
    CTAType.LIKE: [
        "Like this video if China just surprised you.",
        "Smash the like button if this changed how you see China.",
        "Like it if this is the first time you have seen Chinese viral content like this.",
    ],
    CTAType.SHARE: [
        "Share this with someone who needs to see what China is doing.",
        "Send this to a friend who thinks they already know everything about China.",
        "Share if this deserves more views.",
    ],
    CTAType.FOLLOW: [
        "Follow for daily viral Chinese content you will not find anywhere else.",
        "Follow and be the first to see what China is going viral over next.",
    ],
    CTAType.SAVE: [
        "Save this video for the next time someone tells you they know everything about China.",
        "Bookmark this — you will want to show people.",
    ],
}

# ---------------------------------------------------------------------------
# Ending card text
# ---------------------------------------------------------------------------

_ENDING_CARD_TEXTS: list[str] = [
    "Subscribe for more viral China content 🇨🇳",
    "More incredible China videos every day",
    "China Explained for US Audiences 🎬",
    "Daily viral content from China 🔥",
    "What is China going viral over next? Subscribe to find out.",
]

# ---------------------------------------------------------------------------
# Subscribe prompts for captions
# ---------------------------------------------------------------------------

_CAPTION_SUBSCRIBE_PROMPTS: list[str] = [
    "👆 SUBSCRIBE for daily viral China content",
    "🔔 Follow for more China explained",
    "Subscribe — China viral content daily 🇨🇳",
    "Hit follow for more incredible China moments",
]


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def generate_hook(context: CTAContext) -> str:
    """Return a platform-optimised hook string for the given context.

    Args:
        context: CTAContext with topic and category info.

    Returns:
        A hook string.
    """
    template = random.choice(_HOOK_TEMPLATES)
    return template


def select_cta_strategy(context: CTAContext) -> CTAStrategy:
    """Select the optimal CTA strategy based on video context.

    Args:
        context: CTAContext with video duration and category.

    Returns:
        A CTAStrategy enum value.
    """
    if context.video_duration < 20:
        return CTAStrategy.MINIMAL
    if context.video_duration < 35:
        return CTAStrategy.SANDWICH
    if context.category == "funny":
        return CTAStrategy.SANDWICH
    return CTAStrategy.TRIPLE


def inject_cta_into_script(script: str, context: CTAContext) -> InjectedScript:
    """Inject hook and CTA text into a script.

    Args:
        script: The narration script string.
        context: CTAContext with video metadata.

    Returns:
        An InjectedScript with the enhanced script and metadata.
    """
    strategy = select_cta_strategy(context)
    hook = generate_hook(context)
    cta_end = random.choice(_CTA_TEMPLATES[CTAType.SUBSCRIBE])
    cta_comment = random.choice(_CTA_TEMPLATES[CTAType.COMMENT])

    if strategy == CTAStrategy.MINIMAL:
        injected = f"{script} {cta_end}"
    elif strategy == CTAStrategy.SANDWICH:
        injected = f"{hook} {script} {cta_end}"
    elif strategy == CTAStrategy.TRIPLE:
        injected = f"{hook} {script} {cta_comment} {cta_end}"
    else:
        injected = f"{script} {cta_end}"

    return InjectedScript(
        original_script=script,
        injected_script=injected,
        hook=hook,
        cta_end=cta_end,
        strategy=strategy,
        ab_variant=context.ab_variant,
        hooks_used=[hook],
    )


def generate_ab_variants(script: str, context: CTAContext) -> list[InjectedScript]:
    """Generate A/B test variants of a script.

    Args:
        script: The narration script string.
        context: CTAContext.

    Returns:
        A list of two InjectedScript variants (A and B).
    """
    ctx_a = CTAContext(
        topic=context.topic,
        category=context.category,
        ab_variant="A",
        video_duration=context.video_duration,
    )
    ctx_b = CTAContext(
        topic=context.topic,
        category=context.category,
        ab_variant="B",
        video_duration=context.video_duration,
    )
    return [
        inject_cta_into_script(script, ctx_a),
        inject_cta_into_script(script, ctx_b),
    ]


def get_ending_card_text() -> str:
    """Return a random ending card text for the video outro.

    Returns:
        An ending card string relevant to the Chinese Viral Videos channel.
    """
    return random.choice(_ENDING_CARD_TEXTS)


def get_subscribe_prompt_for_caption() -> str:
    """Return a subscribe prompt formatted for video captions.

    Returns:
        A short caption-safe subscribe prompt string.
    """
    return random.choice(_CAPTION_SUBSCRIBE_PROMPTS)
