"""music_alternatives.py — Alternative music source helpers for the Chinese
Viral Videos Factory pipeline.

Provides additional fallback music sources (ccMixter, Incompetech) when
Pixabay and Freesound are unavailable.
"""

from __future__ import annotations

import hashlib
import logging
import time
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Search queries for alternative sources
# ---------------------------------------------------------------------------

_CCMIXTER_QUERIES: list[str] = [
    "upbeat background",
    "energetic positive",
    "lively instrumental",
    "bright uplifting",
    "feel good background",
]

_INCOMPETECH_GENRES: list[str] = [
    "Upbeat",
    "Energetic",
    "Happy",
    "Positive",
    "Bright",
]

_CCMIXTER_BASE = "https://ccmixter.org/api/query"
_INCOMPETECH_BASE = "https://incompetech.com/music/royalty-free/music.html"

_TIMEOUT = 15
_DOWNLOAD_TIMEOUT = 25


# ---------------------------------------------------------------------------
# ccMixter
# ---------------------------------------------------------------------------

def _fetch_ccmixter(query: str, cache_dir: Path, cache_key: str) -> Path | None:
    """Attempt to download a track from ccMixter.

    Args:
        query:      Search query string.
        cache_dir:  Directory to cache the download.
        cache_key:  Unique cache key prefix.

    Returns:
        Path to the downloaded file, or None on failure.
    """
    params = {
        "f": "json",
        "tags": query,
        "limit": 5,
        "lic": "ccplus,noderiv,sampling+",
    }
    try:
        resp = requests.get(_CCMIXTER_BASE, params=params, timeout=_TIMEOUT)
        resp.raise_for_status()
        tracks = resp.json()
        for track in tracks:
            file_url = track.get("files", [{}])[0].get("download_url", "")
            if file_url:
                dest = cache_dir / f"{cache_key}_ccmixter.mp3"
                dl = requests.get(file_url, timeout=_DOWNLOAD_TIMEOUT)
                dl.raise_for_status()
                dest.write_bytes(dl.content)
                logger.info("ccMixter track downloaded: %s", dest.name)
                return dest
    except Exception as exc:  # noqa: BLE001
        logger.debug("ccMixter failed for query '%s': %s", query, exc)
    return None


# ---------------------------------------------------------------------------
# Local cache rotation
# ---------------------------------------------------------------------------

def _rotate_local_cache(cache_dir: Path) -> Path | None:
    """Return a random existing cached music file for reuse.

    Args:
        cache_dir: Directory to search for cached audio files.

    Returns:
        Path to a cached file, or None if no cache exists.
    """
    cached = list(cache_dir.glob("*.mp3")) + list(cache_dir.glob("*.wav"))
    if cached:
        idx = int(time.time() // 3600) % len(cached)
        return cached[idx]
    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_alternative_music(
    topic: str = "",
    cache_dir: Path | str = "cache/music",
) -> Path | None:
    """Try alternative music sources for background music.

    Fallback chain:
      1. ccMixter
      2. Local cache rotation
      3. None (caller should handle silence fallback)

    Args:
        topic:     Video topic string (used to refine queries).
        cache_dir: Directory for cached music files.

    Returns:
        Path to an audio file, or None if all sources fail.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    query = _CCMIXTER_QUERIES[int(time.time() // 3600) % len(_CCMIXTER_QUERIES)]
    cache_key = hashlib.md5((query + topic).encode()).hexdigest()[:10]

    result = _fetch_ccmixter(query, cache_dir, cache_key)
    if result:
        return result

    result = _rotate_local_cache(cache_dir)
    if result:
        logger.info("Using rotated cached music: %s", result.name)
        return result

    return None
