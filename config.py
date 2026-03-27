"""Central configuration for the Chinese Viral Videos Factory pipeline."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# API Keys (loaded from environment variables / GitHub Actions secrets)
# ---------------------------------------------------------------------------

YOUTUBE_CLIENT_ID: str = os.getenv("YOUTUBE_CLIENT_ID", "")
YOUTUBE_CLIENT_SECRET: str = os.getenv("YOUTUBE_CLIENT_SECRET", "")
YOUTUBE_REFRESH_TOKEN: str = os.getenv("YOUTUBE_REFRESH_TOKEN", "")

PEXELS_API_KEY: str = os.getenv("PEXELS_API_KEY", "")
NEWSAPI_KEY: str = os.getenv("NEWSAPI_KEY", "")
OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
PIXABAY_API_KEY: str = os.getenv("PIXABAY_API_KEY", "")
UNSPLASH_ACCESS_KEY: str = os.getenv("UNSPLASH_ACCESS_KEY", "")

# ---------------------------------------------------------------------------
# Video settings
# ---------------------------------------------------------------------------

VIDEO_WIDTH: int = 1080
VIDEO_HEIGHT: int = 1920
VIDEO_FPS: int = 30
VIDEO_DURATION_MIN: int = 30   # seconds
VIDEO_DURATION_MAX: int = 59   # seconds (Shorts limit)

# ---------------------------------------------------------------------------
# Video encoding quality presets
# ---------------------------------------------------------------------------

VIDEO_BITRATE_PRODUCTION: str = "16000k"   # high-quality upload
VIDEO_BITRATE_FAST: str = "8000k"          # fast CI/test runs
VIDEO_CODEC: str = "libx264"
VIDEO_AUDIO_CODEC: str = "aac"
VIDEO_AUDIO_BITRATE: str = "192k"
VIDEO_PRESET: str = "medium"               # x264 encoder preset
VIDEO_PIX_FMT: str = "yuv420p"

# ---------------------------------------------------------------------------
# Music settings
# ---------------------------------------------------------------------------

MUSIC_ENABLED: bool = True
MUSIC_VOLUME: float = 0.12              # background music relative volume
MUSIC_FADE_IN: float = 1.0             # seconds
MUSIC_FADE_OUT: float = 2.0            # seconds
MUSIC_CACHE_DIR: str = "cache/music"
MUSIC_SOURCE_PRIORITY: list[str] = field(default_factory=lambda: [
    "pixabay", "freesound", "incompetech", "ccmixter", "local_cache", "silence"
])

# ---------------------------------------------------------------------------
# Content settings
# ---------------------------------------------------------------------------

CONTENT_STYLE: str = "chinese viral content"
ENGAGEMENT_LEVEL: str = "maximum"

CONTENT_CATEGORIES: list[str] = [
    "informative",
    "funny",
    "entertainment",
    "cultural insight",
    "trending challenge",
    "street performance",
    "tech & innovation",
    "food & cooking",
    "animal & nature",
    "impressive skills",
]

CONTENT_PRESENTATION_STYLES: list[str] = [
    "reaction reveal",
    "before-and-after transform",
    "side-by-side comparison",
    "voiceover explanation",
    "caption-driven storytelling",
    "dramatic slow-motion reveal",
]

# ---------------------------------------------------------------------------
# Subtitle / caption settings
# ---------------------------------------------------------------------------

SUBTITLE_FONT: str = "Impact"
SUBTITLE_FONT_SIZE: int = 72
SUBTITLE_COLOR: str = "#FFFFFF"
SUBTITLE_HIGHLIGHT_COLOR: str = "#E8001A"    # China red
SUBTITLE_SECONDARY_COLOR: str = "#FFD700"   # Gold
SUBTITLE_GLOW_COLOR: str = "#E8001A"
SUBTITLE_STROKE_COLOR: str = "#000000"
SUBTITLE_STROKE_WIDTH: int = 3
SUBTITLE_SHADOW_OFFSET: int = 4
SUBTITLE_MAX_WORDS_PER_BURST: int = 4
SUBTITLE_PILL_BG_OPACITY: float = 0.55      # pill background transparency

# Subtitle pacing / hook guidance
SUBTITLE_HOOK_FIRST: bool = True            # first caption = dramatic hook
SUBTITLE_PACING_FAST: bool = True           # short caption bursts
SUBTITLE_EMPHASIS_CAPS: bool = True         # ALL-CAPS for key emphasis words

# ---------------------------------------------------------------------------
# TTS settings
# ---------------------------------------------------------------------------

TTS_ENGINE: str = "edge-tts"               # "edge-tts" | "gtts"
TTS_SPEED_RATE: str = "+5%"                # slight uptick for energy
TTS_OUTPUT_FORMAT: str = "mp3"

# Voice pool — US English narrators (rotated per run)
TTS_VOICE_POOL: list[str] = [
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    "en-US-AriaNeural",
    "en-US-DavisNeural",
    "en-US-AmberNeural",
    "en-US-AnaNeural",
    "en-US-AndrewNeural",
    "en-US-AvaNeural",
    "en-US-BrianNeural",
    "en-US-EmmaNeural",
]

# ---------------------------------------------------------------------------
# Chinese platform source settings
# ---------------------------------------------------------------------------

CHINESE_PLATFORMS: list[str] = [
    "Douyin",
    "Bilibili",
    "Weibo",
    "Xiaohongshu",
    "Kuaishou",
]
CONTENT_TONE: str = "educational-entertaining"
EXPLANATION_STYLE: str = "us-friendly-commentary"

# ---------------------------------------------------------------------------
# Output settings
# ---------------------------------------------------------------------------

OUTPUT_DIR: str = "output"
ARTIFACTS_DIR: str = "artifacts"

# ---------------------------------------------------------------------------
# Pipeline settings
# ---------------------------------------------------------------------------

PIPELINE_MAX_RETRIES: int = 3
PIPELINE_RETRY_DELAY: float = 5.0   # seconds between retries
LOG_LEVEL: str = "INFO"

# ---------------------------------------------------------------------------
# Thumbnail settings
# ---------------------------------------------------------------------------

THUMBNAIL_WIDTH: int = 1280
THUMBNAIL_HEIGHT: int = 720
THUMBNAIL_FONT_SIZE: int = 80
THUMBNAIL_TEXT_COLOR: str = "#FFFFFF"
THUMBNAIL_BG_COLOR: str = "#E8001A"
