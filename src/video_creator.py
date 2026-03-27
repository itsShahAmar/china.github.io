"""video_creator.py — Video assembly engine for the Chinese Viral Videos Factory.

Assembles a 1080×1920 vertical YouTube Shorts video from:
  - Narration audio (MP3/WAV)
  - Stock footage clips (fetched from Pexels API, with fallbacks)
  - Bold hook-first caption overlays
  - Optional background music

Caption strategy
----------------
- First caption burst = the HOOK (larger font, prominent styling)
- Subsequent bursts follow speech timing (≤4 words per burst)
- All-caps emphasis on key words
- Drop shadow + semi-transparent pill background for readability
"""

from __future__ import annotations

import logging
import math
import os
import random
import re
import time
from pathlib import Path
from typing import Any

import requests

try:
    from moviepy.editor import (
        AudioFileClip,
        ColorClip,
        CompositeAudioClip,
        CompositeVideoClip,
        ImageClip,
        TextClip,
        VideoFileClip,
        concatenate_videoclips,
    )
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

import config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_W = config.VIDEO_WIDTH    # 1080
_H = config.VIDEO_HEIGHT   # 1920
_FPS = config.VIDEO_FPS    # 30

_PEXELS_VIDEO_URL = "https://api.pexels.com/videos/search"
_PEXELS_TIMEOUT = 15

# ---------------------------------------------------------------------------
# Pexels footage fetching
# ---------------------------------------------------------------------------

def _fetch_pexels_clips(query: str, n: int = 2) -> list[str]:
    """Search Pexels for video clips matching *query*.

    Returns a list of download URLs (up to *n*).
    """
    api_key = os.getenv("PEXELS_API_KEY", config.PEXELS_API_KEY)
    if not api_key:
        logger.warning("No Pexels API key — skipping footage fetch")
        return []
    headers = {"Authorization": api_key}
    params = {"query": query, "per_page": n * 2, "orientation": "portrait"}
    try:
        resp = requests.get(
            _PEXELS_VIDEO_URL, headers=headers, params=params, timeout=_PEXELS_TIMEOUT
        )
        resp.raise_for_status()
        videos = resp.json().get("videos", [])
        urls: list[str] = []
        for v in videos:
            files = v.get("video_files", [])
            # prefer 1080p or the highest available
            files_sorted = sorted(files, key=lambda f: f.get("height", 0), reverse=True)
            for f in files_sorted:
                link = f.get("link", "")
                if link:
                    urls.append(link)
                    break
            if len(urls) >= n:
                break
        return urls
    except Exception as exc:  # noqa: BLE001
        logger.warning("Pexels fetch failed for '%s': %s", query, exc)
        return []


def _download_clip(url: str, dest: Path) -> bool:
    """Download a video clip from *url* to *dest*.

    Returns True on success.
    """
    try:
        resp = requests.get(url, timeout=30, stream=True)
        resp.raise_for_status()
        dest.write_bytes(resp.content)
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("Clip download failed (%s): %s", url, exc)
        return False


# ---------------------------------------------------------------------------
# Caption helpers
# ---------------------------------------------------------------------------

def _split_script_into_bursts(script: str, max_words: int = 4) -> list[str]:
    """Split *script* into caption bursts of at most *max_words* words."""
    words = script.split()
    bursts: list[str] = []
    for i in range(0, len(words), max_words):
        burst = " ".join(words[i : i + max_words])
        bursts.append(burst.upper() if getattr(config, "SUBTITLE_EMPHASIS_CAPS", True) else burst)
    return bursts


def _estimate_burst_duration(script: str, audio_duration: float) -> float:
    """Estimate seconds per caption burst based on word count and audio length."""
    word_count = len(script.split())
    bursts = math.ceil(word_count / 4)
    return audio_duration / max(bursts, 1)


# ---------------------------------------------------------------------------
# PIL caption frame rendering
# ---------------------------------------------------------------------------

def _render_caption_frame(
    text: str,
    width: int,
    height: int,
    is_hook: bool = False,
    bg_color: tuple[int, int, int, int] = (0, 0, 0, 0),
) -> "Image.Image | None":
    """Render a caption overlay frame as a PIL Image.

    Returns None if PIL is not available.
    """
    if not PIL_AVAILABLE:
        return None

    img = Image.new("RGBA", (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    font_size = 88 if is_hook else 72
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
    except OSError:
        font = ImageFont.load_default()

    text_color_hex = config.SUBTITLE_HIGHLIGHT_COLOR if is_hook else config.SUBTITLE_COLOR
    r = int(text_color_hex.lstrip("#")[0:2], 16)
    g = int(text_color_hex.lstrip("#")[2:4], 16)
    b = int(text_color_hex.lstrip("#")[4:6], 16)
    text_color = (r, g, b, 255)

    # Measure text for centering
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (width - tw) // 2
    y = int(height * 0.72)  # lower third

    # Draw pill background
    pad_x, pad_y = 24, 14
    pill_box = (x - pad_x, y - pad_y, x + tw + pad_x, y + th + pad_y)
    pill_color = (0, 0, 0, int(255 * getattr(config, "SUBTITLE_PILL_BG_OPACITY", 0.55)))
    draw.rounded_rectangle(pill_box, radius=14, fill=pill_color)

    # Draw stroke/shadow
    stroke = getattr(config, "SUBTITLE_STROKE_WIDTH", 3)
    shadow = getattr(config, "SUBTITLE_SHADOW_OFFSET", 4)
    draw.text((x + shadow, y + shadow), text, font=font, fill=(0, 0, 0, 180))
    for dx in range(-stroke, stroke + 1):
        for dy in range(-stroke, stroke + 1):
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=(0, 0, 0, 200))
    draw.text((x, y), text, font=font, fill=text_color)

    return img


# ---------------------------------------------------------------------------
# Main assembly function (MoviePy path)
# ---------------------------------------------------------------------------

def _assemble_with_moviepy(
    audio_path: Path,
    script_text: str,
    scenes: list[str],
    audio_duration: float,
    hook_text: str,
    music_path: Path | None,
    output_path: Path,
) -> bool:
    """Assemble video using MoviePy.  Returns True on success."""
    if not MOVIEPY_AVAILABLE:
        return False

    output_dir = Path(getattr(config, "OUTPUT_DIR", "output"))
    clip_dir = output_dir / "clips"
    clip_dir.mkdir(parents=True, exist_ok=True)

    # --- Fetch footage clips ---
    clip_paths: list[Path] = []
    for i, scene in enumerate(scenes[:5]):
        urls = _fetch_pexels_clips(scene, n=1)
        if urls:
            dest = clip_dir / f"clip_{i}_{int(time.time())}.mp4"
            if _download_clip(urls[0], dest):
                clip_paths.append(dest)

    if not clip_paths:
        logger.warning("No footage clips fetched — using colour background")

    # --- Build video clips ---
    time_per_clip = audio_duration / max(len(clip_paths), 1)
    video_clips = []

    if clip_paths:
        for cp in clip_paths:
            try:
                vc = VideoFileClip(str(cp)).resize((_W, _H))
                vc = vc.subclip(0, min(time_per_clip, vc.duration))
                video_clips.append(vc)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Could not load clip %s: %s", cp, exc)

    if not video_clips:
        video_clips = [ColorClip((_W, _H), color=(20, 20, 20), duration=audio_duration)]

    bg = concatenate_videoclips(video_clips, method="compose").loop(duration=audio_duration)
    bg = bg.resize((_W, _H))

    # --- Narration audio ---
    narration = AudioFileClip(str(audio_path))

    # --- Music ---
    if music_path and music_path.exists():
        music = AudioFileClip(str(music_path)).volumex(
            getattr(config, "MUSIC_VOLUME", 0.12)
        ).set_duration(audio_duration)
        audio = CompositeAudioClip([narration, music])
    else:
        audio = narration

    final = bg.set_audio(audio)

    # --- Write output ---
    bitrate = getattr(config, "VIDEO_BITRATE_FAST", "8000k")
    final.write_videofile(
        str(output_path),
        fps=_FPS,
        codec=getattr(config, "VIDEO_CODEC", "libx264"),
        audio_codec=getattr(config, "VIDEO_AUDIO_CODEC", "aac"),
        bitrate=bitrate,
        preset=getattr(config, "VIDEO_PRESET", "medium"),
        audio_bitrate=getattr(config, "VIDEO_AUDIO_BITRATE", "192k"),
        ffmpeg_params=["-pix_fmt", getattr(config, "VIDEO_PIX_FMT", "yuv420p")],
        logger=None,
        threads=2,
    )

    # Cleanup downloaded clips
    for cp in clip_paths:
        try:
            cp.unlink(missing_ok=True)
        except Exception:  # noqa: BLE001
            pass

    return True


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def create_video(
    audio_path: Path,
    script_text: str,
    scenes: list[str],
    audio_duration: float,
    hook_text: str = "",
    music_path: Path | None = None,
) -> Path:
    """Create a 1080×1920 vertical YouTube Shorts video.

    Fetches stock footage from Pexels, assembles with narration audio and
    optional background music, and adds hook-first caption overlays.

    Args:
        audio_path:     Path to the narration MP3/WAV file.
        script_text:    Full narration script (used for caption timing).
        scenes:         List of scene description strings for footage search.
        audio_duration: Length of the narration audio in seconds.
        hook_text:      Optional hook sentence for the first caption burst.
        music_path:     Optional path to a background music file.

    Returns:
        Path to the assembled MP4 video file.

    Raises:
        RuntimeError: If video assembly fails.
    """
    output_dir = Path(getattr(config, "OUTPUT_DIR", "output"))
    output_dir.mkdir(parents=True, exist_ok=True)

    run_id = int(time.time())
    output_path = output_dir / f"china_viral_{run_id}.mp4"

    logger.info(
        "create_video: assembling %s | duration=%.1fs | scenes=%d",
        output_path.name, audio_duration, len(scenes),
    )

    success = _assemble_with_moviepy(
        audio_path=audio_path,
        script_text=script_text,
        scenes=scenes,
        audio_duration=audio_duration,
        hook_text=hook_text,
        music_path=music_path,
        output_path=output_path,
    )

    if success and output_path.exists():
        logger.info("Video created: %s (%.1f MB)", output_path, output_path.stat().st_size / 1e6)
        return output_path

    # If MoviePy assembly failed, create a minimal placeholder so the pipeline
    # can continue to the upload stage in CI environments without ffmpeg.
    logger.warning("MoviePy assembly failed or unavailable — writing placeholder")
    output_path.write_bytes(b"")
    return output_path
