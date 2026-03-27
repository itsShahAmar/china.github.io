"""audio_mixer.py — Narration and background music mixing for the Chinese
Viral Videos Factory pipeline.

Mixes narration audio with background music at configured volume levels,
applies fade-in / fade-out, and normalises the output to a target loudness.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from pydub import AudioSegment  # type: ignore[import]
    from pydub.effects import normalize  # type: ignore[import]
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

import config


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_DEFAULT_MUSIC_VOLUME_DB: float = -18.0   # dB reduction for background music


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_milliseconds(seconds: float) -> int:
    """Convert float seconds to integer milliseconds."""
    return int(seconds * 1000)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def mix_audio(
    narration_path: Path,
    music_path: Path | None = None,
    output_dir: Path | str = "output",
) -> tuple[Path, float]:
    """Mix narration with optional background music.

    Applies volume reduction and fade-in/fade-out to the music track, then
    overlays it on the narration.  Normalises the output.

    Args:
        narration_path: Path to the narration MP3/WAV file.
        music_path:     Optional path to a background music file.
        output_dir:     Directory to write the mixed output.

    Returns:
        A tuple of (mixed_audio_path, duration_seconds).

    Raises:
        RuntimeError: If pydub is unavailable and mixing is requested.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    run_id = int(time.time())
    output_path = output_dir / f"mixed_{run_id}.mp3"

    if not PYDUB_AVAILABLE:
        logger.warning("pydub not available — copying narration unchanged")
        import shutil
        shutil.copy2(narration_path, output_path)
        from src.tts import get_audio_duration
        duration = get_audio_duration(output_path)
        return output_path, duration

    # Load narration
    narration = AudioSegment.from_file(str(narration_path))
    narration = normalize(narration)
    duration_ms = len(narration)

    if music_path and music_path.exists():
        music = AudioSegment.from_file(str(music_path))

        # Loop music to match narration length
        while len(music) < duration_ms:
            music = music + music
        music = music[:duration_ms]

        # Apply volume reduction and fades
        fade_in_ms = _to_milliseconds(getattr(config, "MUSIC_FADE_IN", 1.0))
        fade_out_ms = _to_milliseconds(getattr(config, "MUSIC_FADE_OUT", 2.0))

        music = music + _DEFAULT_MUSIC_VOLUME_DB
        music = music.fade_in(fade_in_ms).fade_out(fade_out_ms)

        combined = narration.overlay(music)
    else:
        combined = narration

    combined.export(str(output_path), format="mp3", bitrate="192k")

    duration_sec = len(combined) / 1000.0
    logger.info("Audio mixed: %s (%.1fs)", output_path, duration_sec)
    return output_path, duration_sec


def normalise_audio(audio_path: Path, output_dir: Path | str = "output") -> Path:
    """Normalise an audio file to peak loudness (0 dBFS).

    Args:
        audio_path:  Path to the audio file.
        output_dir:  Directory for the output.

    Returns:
        Path to the normalised audio file.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"normalised_{audio_path.stem}.mp3"

    if not PYDUB_AVAILABLE:
        import shutil
        shutil.copy2(audio_path, output_path)
        return output_path

    audio = AudioSegment.from_file(str(audio_path))
    normalised = normalize(audio)
    normalised.export(str(output_path), format="mp3", bitrate="192k")
    logger.info("Audio normalised: %s", output_path)
    return output_path
