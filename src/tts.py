"""tts.py — Text-to-speech engine wrapper for the Chinese Viral Videos Factory.

Converts narration scripts to high-quality English audio using edge-tts
(Microsoft Azure Neural voices) with a fallback to gTTS.

Voice pool
----------
All voices are US English narrators rotated per pipeline run for variety.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import os
import random
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Voice pool (US English, rotated per run)
# ---------------------------------------------------------------------------

_VOICE_POOL: list[str] = [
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

# Map of content categories to preferred voice types
_CATEGORY_VOICE_PREFERENCE: dict[str, list[str]] = {
    "funny": ["en-US-GuyNeural", "en-US-DavisNeural", "en-US-BrianNeural"],
    "entertainment": ["en-US-GuyNeural", "en-US-AndrewNeural", "en-US-AriaNeural"],
    "informative": ["en-US-JennyNeural", "en-US-AriaNeural", "en-US-EmmaNeural"],
}


# ---------------------------------------------------------------------------
# Voice selection
# ---------------------------------------------------------------------------

def select_voice(category: str = "informative") -> str:
    """Select a US English narrator voice for the given content category.

    Rotates through voices based on the current hour so consecutive runs
    use different voices.

    Args:
        category: Content category string (informative / funny / entertainment).

    Returns:
        An edge-tts voice name string.
    """
    preferred = _CATEGORY_VOICE_PREFERENCE.get(category.lower(), _VOICE_POOL)
    idx = int(time.time() // 3600) % len(preferred)
    return preferred[idx]


# ---------------------------------------------------------------------------
# edge-tts synthesis
# ---------------------------------------------------------------------------

async def _synthesize_edge_tts(text: str, voice: str, output_path: Path, rate: str) -> bool:
    """Async function to synthesize speech using edge-tts.

    Returns True on success.
    """
    try:
        import edge_tts  # type: ignore[import]
        communicate = edge_tts.Communicate(text, voice, rate=rate)
        await communicate.save(str(output_path))
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("edge-tts synthesis failed: %s", exc)
        return False


def _synthesize_gtts(text: str, output_path: Path) -> bool:
    """Synthesize speech using gTTS (fallback).

    Returns True on success.
    """
    try:
        from gtts import gTTS  # type: ignore[import]
        tts = gTTS(text=text, lang="en", slow=False)
        tts.save(str(output_path))
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("gTTS synthesis failed: %s", exc)
        return False


# ---------------------------------------------------------------------------
# Audio duration helper
# ---------------------------------------------------------------------------

def get_audio_duration(audio_path: Path) -> float:
    """Return the duration of an audio file in seconds.

    Args:
        audio_path: Path to an MP3 or WAV audio file.

    Returns:
        Duration in seconds, or 0.0 if the file cannot be read.
    """
    try:
        from mutagen.mp3 import MP3  # type: ignore[import]
        audio = MP3(str(audio_path))
        return float(audio.info.length)
    except Exception:  # noqa: BLE001
        pass
    try:
        import wave
        with wave.open(str(audio_path)) as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            return frames / float(rate)
    except Exception:  # noqa: BLE001
        return 0.0


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_narration(
    script: str,
    output_dir: Path | str = "output",
    category: str = "informative",
    voice: str | None = None,
) -> tuple[Path, float]:
    """Generate narration audio from a script string.

    Tries edge-tts first; falls back to gTTS.

    Args:
        script:     The narration script text.
        output_dir: Directory to write the audio file.
        category:   Content category (used for voice selection).
        voice:      Optional explicit voice name override.

    Returns:
        A tuple of (audio_path, duration_seconds).

    Raises:
        RuntimeError: If both TTS engines fail.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    run_id = int(time.time())
    audio_path = output_dir / f"narration_{run_id}.mp3"

    selected_voice = voice or select_voice(category)
    rate = "+5%"

    logger.info("Generating narration with voice=%s, rate=%s", selected_voice, rate)

    # Try edge-tts (async)
    try:
        loop = asyncio.new_event_loop()
        success = loop.run_until_complete(
            _synthesize_edge_tts(script, selected_voice, audio_path, rate)
        )
        loop.close()
    except Exception as exc:  # noqa: BLE001
        logger.warning("edge-tts loop error: %s", exc)
        success = False

    if not success or not audio_path.exists():
        logger.info("Falling back to gTTS")
        wav_path = output_dir / f"narration_{run_id}.wav"
        success = _synthesize_gtts(script, wav_path)
        if success:
            audio_path = wav_path
        else:
            raise RuntimeError("Both edge-tts and gTTS failed to generate narration audio")

    duration = get_audio_duration(audio_path)
    logger.info("Narration generated: %s (%.1fs)", audio_path, duration)
    return audio_path, duration
