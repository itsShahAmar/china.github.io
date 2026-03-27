"""style_packs.py — Content-aware visual style packs for the Chinese Viral
Videos Factory pipeline.

Each style pack defines visual direction, color grading, pacing, and emotional
cues tailored to a specific category of Chinese viral content.
"""

from __future__ import annotations

import enum
import random
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Color grade enum
# ---------------------------------------------------------------------------

class ColorGrade(enum.Enum):
    """Colour grading preset applied to the assembled video."""
    VIBRANT = "vibrant"         # high saturation, punchy contrast
    WARM = "warm"               # warm orange-yellow tones
    COOL = "cool"               # cool blue-teal tones
    CINEMATIC = "cinematic"     # desaturated highlights, lifted shadows
    NATURAL = "natural"         # minimal grading
    ELECTRIC = "electric"       # hyper-saturated, electric blue/yellow
    SOFT = "soft"               # low contrast, pastel/muted tones


# ---------------------------------------------------------------------------
# StylePack dataclass
# ---------------------------------------------------------------------------

@dataclass
class StylePack:
    """Complete visual style specification for a content category."""

    name: str
    target_content: list[str]          # content types this pack suits
    visual_cues: list[str]             # visual direction keywords for footage search
    lighting_preset: str               # e.g. "bright natural", "dramatic studio"
    presentation_aesthetic: str        # overall look description
    texture_cues: list[str]            # fine-detail descriptors
    emotion_cues: list[str]            # emotional direction keywords
    color_grade: ColorGrade
    pacing: str                        # "fast", "medium", "slow"
    primary_color: str                 # hex color for overlays
    accent_color: str                  # hex color for accents


# ---------------------------------------------------------------------------
# Style pack definitions
# ---------------------------------------------------------------------------

STYLE_PACKS: dict[str, StylePack] = {
    "viral_reaction": StylePack(
        name="viral_reaction",
        target_content=[
            "funny", "comedy", "meme", "reaction", "fail", "awkward", "surprise",
            "shocking", "unexpected", "hilarious",
        ],
        visual_cues=[
            "crowd laughing outdoor china", "surprised reaction face", "funny moment street",
            "people pointing laughing", "viral reaction crowd", "person shocked expression",
        ],
        lighting_preset="bright natural outdoor",
        presentation_aesthetic="fast-cut energetic comedy style with bold captions",
        texture_cues=["sharp focus", "high contrast", "vivid colors", "spontaneous handheld"],
        emotion_cues=[
            "surprise", "laughter", "disbelief", "delight", "shock", "joy",
            "infectious energy", "crowd excitement",
        ],
        color_grade=ColorGrade.VIBRANT,
        pacing="fast",
        primary_color="#FF4444",
        accent_color="#FFD700",
    ),
    "cultural_documentary": StylePack(
        name="cultural_documentary",
        target_content=[
            "informative", "cultural insight", "history", "tradition", "education",
            "chinese culture", "tech & innovation", "science", "documentary",
        ],
        visual_cues=[
            "chinese temple architecture", "traditional chinese culture", "china cityscape",
            "chinese calligraphy art", "chinese festival ceremony", "historical china landscape",
        ],
        lighting_preset="soft natural warm golden hour",
        presentation_aesthetic="elegant documentary style with warm tones and measured pacing",
        texture_cues=["cinematic depth", "warm tones", "wide establishing shots", "gentle motion"],
        emotion_cues=[
            "curiosity", "wonder", "respect", "fascination", "appreciation",
            "cultural pride", "timeless elegance",
        ],
        color_grade=ColorGrade.WARM,
        pacing="medium",
        primary_color="#C0392B",
        accent_color="#D4AF37",
    ),
    "street_energy": StylePack(
        name="street_energy",
        target_content=[
            "street performance", "street food", "food & cooking", "market", "urban china",
            "outdoor vendor", "chinese market", "street performer", "crowd gathering",
        ],
        visual_cues=[
            "busy chinese street market", "street food vendor cooking", "outdoor crowd gathering",
            "chinese night market", "street performer china", "urban china street scene",
        ],
        lighting_preset="vibrant natural urban mixed",
        presentation_aesthetic="raw street documentary style, handheld energy, vivid urban colors",
        texture_cues=["motion blur", "neon lights", "busy background", "spontaneous movement"],
        emotion_cues=[
            "excitement", "hustle", "community", "authenticity", "raw energy",
            "pride", "skillful craft", "crowd buzz",
        ],
        color_grade=ColorGrade.VIBRANT,
        pacing="fast",
        primary_color="#E8001A",
        accent_color="#FF8C00",
    ),
    "challenge_hype": StylePack(
        name="challenge_hype",
        target_content=[
            "trending challenge", "impressive skills", "sports", "parkour", "martial arts",
            "dance challenge", "athletic feat", "kung fu", "viral challenge", "competition",
        ],
        visual_cues=[
            "athletic skill demonstration outdoor", "martial arts practice china",
            "dance performance group", "sports feat impressive", "acrobatic skill crowd reaction",
            "challenge attempt viral moment",
        ],
        lighting_preset="bright high-energy studio or outdoor",
        presentation_aesthetic="high-intensity sports/challenge highlight reel style",
        texture_cues=["slow motion capture", "freeze frame", "sharp dynamic motion", "dramatic angle"],
        emotion_cues=[
            "adrenaline", "determination", "triumph", "power", "speed",
            "incredible skill", "jaw-dropping", "electrifying",
        ],
        color_grade=ColorGrade.ELECTRIC,
        pacing="fast",
        primary_color="#0066FF",
        accent_color="#FFD700",
    ),
    "cozy_everyday": StylePack(
        name="cozy_everyday",
        target_content=[
            "animal & nature", "heartwarming", "everyday life", "cute", "wholesome",
            "panda", "pets china", "family moment", "quiet life china", "cozy",
        ],
        visual_cues=[
            "panda eating bamboo cute", "chinese garden peaceful", "family outdoor china",
            "cute animal china nature", "soft morning light rural china", "heartwarming moment people",
        ],
        lighting_preset="soft warm morning or golden hour",
        presentation_aesthetic="cozy vlog-style with warm soft tones and gentle pacing",
        texture_cues=["soft bokeh", "warm glow", "slow gentle movement", "intimate framing"],
        emotion_cues=[
            "warmth", "comfort", "joy", "tenderness", "nostalgia",
            "contentment", "gentle delight", "heartfelt",
        ],
        color_grade=ColorGrade.SOFT,
        pacing="slow",
        primary_color="#E87050",
        accent_color="#F5C842",
    ),
}


# ---------------------------------------------------------------------------
# Color grade parameter maps
# ---------------------------------------------------------------------------

_COLOR_GRADE_PARAMS: dict[ColorGrade, dict[str, float]] = {
    ColorGrade.VIBRANT:    {"saturation": 1.3, "contrast": 1.15, "brightness": 1.05},
    ColorGrade.WARM:       {"saturation": 1.1, "contrast": 1.05, "brightness": 1.03, "warmth": 0.12},
    ColorGrade.COOL:       {"saturation": 1.05, "contrast": 1.1, "brightness": 1.0, "coolness": 0.10},
    ColorGrade.CINEMATIC:  {"saturation": 0.9, "contrast": 1.2, "brightness": 0.98},
    ColorGrade.NATURAL:    {"saturation": 1.0, "contrast": 1.0, "brightness": 1.0},
    ColorGrade.ELECTRIC:   {"saturation": 1.5, "contrast": 1.25, "brightness": 1.08},
    ColorGrade.SOFT:       {"saturation": 0.85, "contrast": 0.95, "brightness": 1.05},
}


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def get_style_pack(name: str) -> StylePack:
    """Return the style pack with the given name.

    Args:
        name: Style pack name (e.g. 'viral_reaction').

    Returns:
        The StylePack instance.

    Raises:
        KeyError: If the style pack name is not found.
    """
    if name not in STYLE_PACKS:
        raise KeyError(f"Style pack '{name}' not found. Available: {list(STYLE_PACKS)}")
    return STYLE_PACKS[name]


def select_style_for_topic(topic: str) -> StylePack:
    """Auto-select the best style pack for a given topic string.

    Args:
        topic: The video topic string.

    Returns:
        The most appropriate StylePack.
    """
    lower = topic.lower()

    if any(w in lower for w in (
        "funny", "comedy", "meme", "hilarious", "fail", "awkward", "laugh"
    )):
        return STYLE_PACKS["viral_reaction"]

    if any(w in lower for w in (
        "challenge", "parkour", "kung fu", "martial", "dance", "sport", "skill",
        "acrobat", "athletic", "competition"
    )):
        return STYLE_PACKS["challenge_hype"]

    if any(w in lower for w in (
        "street food", "market", "vendor", "street performer", "night market", "cooking"
    )):
        return STYLE_PACKS["street_energy"]

    if any(w in lower for w in (
        "culture", "history", "tradition", "technology", "science", "education",
        "calligraphy", "architecture", "innovation"
    )):
        return STYLE_PACKS["cultural_documentary"]

    if any(w in lower for w in (
        "panda", "animal", "cat", "dog", "nature", "cute", "wholesome", "heartwarming"
    )):
        return STYLE_PACKS["cozy_everyday"]

    return STYLE_PACKS["viral_reaction"]


def build_scene_queries(style_pack: StylePack, topic: str, n: int = 5) -> list[str]:
    """Build a list of scene search queries using style visual cues.

    Args:
        style_pack: The StylePack to use for visual direction.
        topic:      The video topic (appended to queries for relevance).
        n:          Number of queries to return.

    Returns:
        A list of search query strings.
    """
    queries = list(style_pack.visual_cues)
    random.shuffle(queries)
    return queries[:n]


def get_color_grade_params(style_pack: StylePack) -> dict[str, float]:
    """Return color grading parameters for the given style pack.

    Args:
        style_pack: The StylePack whose ColorGrade should be resolved.

    Returns:
        A dict of grading parameters (saturation, contrast, brightness, etc.).
    """
    return dict(_COLOR_GRADE_PARAMS.get(style_pack.color_grade, _COLOR_GRADE_PARAMS[ColorGrade.NATURAL]))


def get_prompt_modifier_string(style_pack: StylePack) -> str:
    """Return a descriptive prompt modifier string for the style pack.

    Useful for injecting style context into AI prompts.

    Args:
        style_pack: The StylePack to describe.

    Returns:
        A comma-joined string of visual and emotion cues.
    """
    all_cues = style_pack.visual_cues[:3] + style_pack.emotion_cues[:3]
    return ", ".join(all_cues)


def list_available_styles() -> list[str]:
    """Return a list of all available style pack names.

    Returns:
        List of style pack name strings.
    """
    return list(STYLE_PACKS.keys())
