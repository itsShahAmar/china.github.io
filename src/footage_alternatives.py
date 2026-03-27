"""footage_alternatives.py — Alternative stock footage sources for the Chinese
Viral Videos Factory pipeline.

Provides fallback footage from Coverr and other free sources when Pexels
is unavailable or returns no results.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Coverr search queries (generic / China-relevant)
# ---------------------------------------------------------------------------

_COVERR_QUERIES: list[str] = [
    "crowd reaction",
    "city street",
    "people asia",
    "performance",
    "market street",
    "outdoor activity",
    "viral moment",
    "skill demonstration",
    "nature scenery",
    "technology",
]

_COVERR_API_URL = "https://coverr.co/api/videos/search"
_TIMEOUT = 15
_DOWNLOAD_TIMEOUT = 30


# ---------------------------------------------------------------------------
# Coverr
# ---------------------------------------------------------------------------

def _fetch_coverr(query: str, n: int = 2) -> list[str]:
    """Search Coverr for video clip download URLs.

    Args:
        query: Search query string.
        n:     Maximum number of URLs to return.

    Returns:
        List of video download URL strings.
    """
    params = {"q": query, "page": 1}
    try:
        resp = requests.get(_COVERR_API_URL, params=params, timeout=_TIMEOUT)
        resp.raise_for_status()
        hits = resp.json().get("hits", {}).get("hits", [])
        urls: list[str] = []
        for hit in hits[:n * 2]:
            src = hit.get("_source", {})
            mp4_url = (
                src.get("mp4_url")
                or src.get("preview_mp4_url")
                or src.get("url")
            )
            if mp4_url:
                urls.append(mp4_url)
            if len(urls) >= n:
                break
        return urls
    except Exception as exc:  # noqa: BLE001
        logger.debug("Coverr search failed for '%s': %s", query, exc)
        return []


def _download_footage(url: str, dest: Path) -> bool:
    """Download footage from *url* to *dest*.

    Returns True on success.
    """
    try:
        resp = requests.get(url, timeout=_DOWNLOAD_TIMEOUT, stream=True)
        resp.raise_for_status()
        dest.write_bytes(resp.content)
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("Footage download failed (%s): %s", url, exc)
        return False


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_alternative_footage(
    scene_query: str,
    output_dir: Path | str = "output/clips",
    n: int = 1,
) -> list[Path]:
    """Fetch alternative stock footage clips for a scene query.

    Tries Coverr first, rotating queries for variety.

    Args:
        scene_query: Scene description string for footage search.
        output_dir:  Directory to save downloaded clips.
        n:           Number of clips to fetch.

    Returns:
        List of Paths to downloaded clip files.  May be empty if all
        sources fail.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Use the provided query, falling back to a random Coverr query
    query = scene_query or _COVERR_QUERIES[int(time.time() // 600) % len(_COVERR_QUERIES)]

    urls = _fetch_coverr(query, n=n)
    downloaded: list[Path] = []
    for i, url in enumerate(urls):
        dest = output_dir / f"alt_clip_{int(time.time())}_{i}.mp4"
        if _download_footage(url, dest):
            downloaded.append(dest)

    if not downloaded:
        # Final fallback: try a generic Coverr query
        fallback_query = _COVERR_QUERIES[int(time.time() // 3600) % len(_COVERR_QUERIES)]
        urls = _fetch_coverr(fallback_query, n=n)
        for i, url in enumerate(urls):
            dest = output_dir / f"alt_clip_fb_{int(time.time())}_{i}.mp4"
            if _download_footage(url, dest):
                downloaded.append(dest)

    logger.info(
        "get_alternative_footage('%s'): downloaded %d clip(s)", scene_query, len(downloaded)
    )
    return downloaded
