"""music_selector.py — Scene-aware background music selection for the Chinese
Viral Videos Factory pipeline.

Classifies scenes by type (intro / middle / punchline) and downloads
royalty-free background music from free sources using a multi-source fallback
chain:

  1. Pixabay Music API — requires ``PIXABAY_API_KEY`` (free at pixabay.com).
  2. Freesound API    — requires ``FREESOUND_API_KEY`` (optional).
  3. Local silence fallback — generates a silent WAV so the pipeline always
                              has an audio track without any API key.
"""

from __future__ import annotations

import hashlib
import logging
import os
import re
import time
import unicodedata
import wave
from pathlib import Path
from urllib.parse import urlencode

import requests

import config

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Scene-type → music mood search queries
# ---------------------------------------------------------------------------

_SCENE_MOOD_MAP: dict[str, list[str]] = {
    "intro": [
        "upbeat energetic background music",
        "exciting uplifting background music",
        "energetic intro background music",
    ],
    "middle": [
        "lively upbeat background music",
        "energetic background music",
        "upbeat positive background music",
    ],
    "punchline": [
        "triumphant reveal background music",
        "satisfying achievement music",
        "upbeat celebration background music",
    ],
}

_FREESOUND_SEARCH_URL = "https://freesound.org/apiv2/search/text/"
_PIXABAY_API_URL = "https://pixabay.com/api/"
_SEARCH_TIMEOUT_SECONDS = 10
_DOWNLOAD_TIMEOUT_SECONDS = 20


# ---------------------------------------------------------------------------
# Private utilities
# ---------------------------------------------------------------------------

def _sanitize_topic(topic: str) -> str:
    """Strip characters from *topic* that could break API query strings."""
    nfkd = unicodedata.normalize("NFKD", topic)
    ascii_text = nfkd.encode("ascii", "ignore").decode("ascii")
    sanitized = re.sub(r"[^\w\s]", " ", ascii_text)
    return " ".join(sanitized.split())


def _generate_silence_wav(dest: Path, duration_seconds: int = 30) -> Path:
    """Generate a silent WAV file at *dest*."""
    with wave.open(str(dest), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(b"\x00\x00" * 44100 * duration_seconds)
    return dest


def _try_pixabay(query: str, cache_dir: Path, cache_key: str) -> Path | None:
    """Try to download background music from Pixabay."""
    api_key = getattr(config, "PIXABAY_API_KEY", "")
    if not api_key:
        return None
    params = {
        "key": api_key,
        "q": query,
        "media_type": "music",
        "per_page": 5,
    }
    url = f"{_PIXABAY_API_URL}?{urlencode(params)}"
    try:
        resp = requests.get(url, timeout=_SEARCH_TIMEOUT_SECONDS)
        resp.raise_for_status()
        hits = resp.json().get("hits", [])
        for hit in hits:
            audio_url = hit.get("audio", {}).get("url", "")
            if not audio_url:
                # Pixabay music API returns tracks in the main hit object
                audio_url = hit.get("pageURL", "")
            dl_url = hit.get("audio", {}).get("url", "")
            if dl_url:
                dest = cache_dir / f"{cache_key}_pixabay.mp3"
                dl_resp = requests.get(dl_url, timeout=_DOWNLOAD_TIMEOUT_SECONDS)
                dl_resp.raise_for_status()
                dest.write_bytes(dl_resp.content)
                return dest
    except Exception as exc:  # noqa: BLE001
        logger.debug("Pixabay music failed: %s", exc)
    return None


def _try_freesound(query: str, cache_dir: Path, cache_key: str) -> Path | None:
    """Try to download background music from Freesound."""
    api_key = os.getenv("FREESOUND_API_KEY", "")  # type: ignore[name-defined]
    if not api_key:
        return None
    params = {
        "query": query,
        "token": api_key,
        "fields": "id,name,previews",
        "filter": "duration:[10 TO 120] type:mp3",
        "page_size": 5,
    }
    try:
        resp = requests.get(
            _FREESOUND_SEARCH_URL, params=params, timeout=_SEARCH_TIMEOUT_SECONDS
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
        for track in results:
            preview_url = track.get("previews", {}).get("preview-hq-mp3", "")
            if preview_url:
                dest = cache_dir / f"{cache_key}_freesound.mp3"
                dl_resp = requests.get(preview_url, timeout=_DOWNLOAD_TIMEOUT_SECONDS)
                dl_resp.raise_for_status()
                dest.write_bytes(dl_resp.content)
                return dest
    except Exception as exc:  # noqa: BLE001
        logger.debug("Freesound music failed: %s", exc)
    return None


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def classify_scene_type(scene_index: int, total_scenes: int) -> str:
    """Return the type of a scene based on its position in the video.

    Args:
        scene_index:   Zero-based index of the scene.
        total_scenes:  Total number of scenes in the video.

    Returns:
        ``'intro'`` for the first scene, ``'punchline'`` for the last,
        and ``'middle'`` for all others.
    """
    if total_scenes <= 1:
        return "middle"
    if scene_index == 0:
        return "intro"
    if scene_index >= total_scenes - 1:
        return "punchline"
    return "middle"


def get_mood_for_scene(scene_type: str) -> str:
    """Return a music search query string for the given scene type.

    Args:
        scene_type: One of ``'intro'``, ``'middle'``, or ``'punchline'``.

    Returns:
        A descriptive music search query string.
    """
    moods = _SCENE_MOOD_MAP.get(scene_type, _SCENE_MOOD_MAP["middle"])
    idx = int(time.time() // 3600) % len(moods)
    return moods[idx]


def get_music_for_scenes(scenes: list[str], topic: str) -> Path | None:
    """Select and download background music suitable for the given video scenes.

    Fallback chain:
      1. Pixabay Music API
      2. Freesound API
      3. Local silence generator (always succeeds)

    Args:
        scenes: List of scene description strings.
        topic:  The video topic (used to refine the search).

    Returns:
        Path to a downloaded audio file, or None if music is disabled.
    """
    import os
    if not getattr(config, "MUSIC_ENABLED", True):
        logger.info("Background music disabled")
        return None

    cache_dir = Path(getattr(config, "MUSIC_CACHE_DIR", "cache/music"))
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not create music cache: %s", exc)
        return None

    total = len(scenes)
    primary_scene_type = "intro" if total <= 2 else "middle"
    mood_query = get_mood_for_scene(primary_scene_type)
    clean_topic = _sanitize_topic(topic) if topic else ""
    search_query = f"{mood_query} {clean_topic}".strip() if clean_topic else mood_query

    cache_key = hashlib.md5(search_query.encode()).hexdigest()[:12]
    cached = (
        list(cache_dir.glob(f"{cache_key}_*.mp3"))
        or list(cache_dir.glob(f"{cache_key}_*.wav"))
    )
    if cached:
        logger.info("Using cached music: %s", cached[0])
        return cached[0]

    # Try sources
    result = _try_pixabay(search_query, cache_dir, cache_key)
    if result:
        return result

    result = _try_freesound(search_query, cache_dir, cache_key)
    if result:
        return result

    # Silence fallback
    silence_path = cache_dir / f"{cache_key}_silence.wav"
    logger.info("Using silence fallback for background music")
    return _generate_silence_wav(silence_path)
