"""realistic_steps_generator.py — Explanation step generator for the Chinese
Viral Videos Factory pipeline.

Generates human-readable explanation steps that walk viewers through what is
happening in a viral Chinese video, adapted for US English audiences.
"""

from __future__ import annotations

import random
from typing import Any

# ---------------------------------------------------------------------------
# Step templates by category
# ---------------------------------------------------------------------------

_STEPS_INFORMATIVE: list[list[str]] = [
    [
        "What you are seeing is a completely real, unscripted moment captured on a Chinese street.",
        "This is happening in China, where this type of content regularly attracts tens of millions of views.",
        "Here is the cultural context that explains why this is so significant to Chinese audiences.",
        "Now you understand exactly why this video went viral and what it reveals about modern China.",
    ],
    [
        "The setup is straightforward — this is an everyday scene in China that suddenly becomes extraordinary.",
        "Pay attention to what is happening in the background — that is the real story.",
        "This kind of moment is celebrated on Bilibili and Weibo because it captures authentic Chinese life.",
        "And that is why 40 million people watched this in the first 24 hours.",
    ],
    [
        "This video starts like thousands of others on Douyin — until it does not.",
        "The skill or knowledge being demonstrated here took years, sometimes decades, to master.",
        "In Chinese internet culture, content that shows mastery and dedication always goes viral.",
        "Subscribers to this channel are the first in the US to see content like this explained.",
    ],
]

_STEPS_FUNNY: list[list[str]] = [
    [
        "Here is the setup: everything looks completely normal at first.",
        "Then — watch the expression on the person's face when they realise what is happening.",
        "The crowd reaction is what made this clip spread from Weibo to every phone in China.",
        "And this is the moment — right here — that broke the Chinese internet.",
    ],
    [
        "This comedy moment starts with the most ordinary premise imaginable.",
        "Nobody, not even the person in the video, saw this coming.",
        "The timing is so perfect you almost cannot believe it was not staged.",
        "Spoiler: it was completely real, and that is exactly why 50 million people shared it.",
    ],
    [
        "Chinese internet humour is different — it is warmer, more communal, and incredibly timing-based.",
        "This clip captures that perfectly from the very first second.",
        "The punchline lands so hard that even people who do not speak Mandarin get it immediately.",
        "Subscribe if you want more of the funniest content from Chinese internet, explained in English.",
    ],
]

_STEPS_ENTERTAINMENT: list[list[str]] = [
    [
        "What you are watching is a live street performance in China — unannounced, unrehearsed.",
        "The skill level here has taken this person their entire life to develop.",
        "When a crowd gathers in China for a performance like this, it means something special is happening.",
        "This is the moment the video was clipped and uploaded — and it hit 30 million views overnight.",
    ],
    [
        "This performer has mastered a discipline that most people could not dream of.",
        "Watch how effortlessly they make something incredibly difficult look natural.",
        "The crowd is recording because they know they are witnessing something rare.",
        "Videos like this travel from Douyin to global platforms because talent needs no translation.",
    ],
    [
        "There is a tradition in China of street performers who dedicate their lives to a single art.",
        "This video captures one of those masters at the absolute peak of their craft.",
        "The crowd's reaction tells you everything — this is not something they see every day either.",
        "And now, thanks to the internet, neither do we.",
    ],
]

_CATEGORY_STEPS: dict[str, list[list[str]]] = {
    "informative": _STEPS_INFORMATIVE,
    "funny": _STEPS_FUNNY,
    "entertainment": _STEPS_ENTERTAINMENT,
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_explanation_steps(
    topic: str,
    category: str = "informative",
) -> list[str]:
    """Generate explanation steps for a viral Chinese video topic.

    Returns a list of step strings that explain what is happening in the
    video, why it went viral, and cultural context for US audiences.

    Args:
        topic:    The viral Chinese video topic string.
        category: Content category (informative / funny / entertainment).

    Returns:
        A list of 4 explanation step strings.
    """
    step_pool = _CATEGORY_STEPS.get(category.lower(), _STEPS_INFORMATIVE)
    steps = list(random.choice(step_pool))

    # Personalise the last step with the topic
    topic_lower = topic.lower()
    if topic_lower not in steps[-1].lower():
        steps[-1] = steps[-1].rstrip(".") + f" — all starting with {topic}."

    return steps


def generate_realistic_steps(topic: str) -> list[str]:
    """Backward-compatible wrapper for generate_explanation_steps.

    Automatically selects the best category based on the topic string.

    Args:
        topic: The viral Chinese video topic string.

    Returns:
        A list of 4 explanation step strings.
    """
    lower = topic.lower()
    if any(w in lower for w in ("funny", "comedy", "meme", "hilarious", "fail", "laugh")):
        category = "funny"
    elif any(w in lower for w in (
        "performer", "talent", "skill", "dance", "kung fu", "martial",
        "challenge", "sport", "acrobat"
    )):
        category = "entertainment"
    else:
        category = "informative"

    return generate_explanation_steps(topic, category)
