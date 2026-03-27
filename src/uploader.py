"""uploader.py — YouTube Shorts uploader for the Chinese Viral Videos Factory.

Uploads assembled videos to YouTube using the YouTube Data API v3 with
OAuth2 credentials stored as GitHub Actions secrets.
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False


# ---------------------------------------------------------------------------
# OAuth helpers
# ---------------------------------------------------------------------------

def _build_credentials() -> "Credentials | None":
    """Build Google OAuth2 credentials from environment variables.

    Returns:
        A Credentials object, or None if required secrets are missing.
    """
    if not GOOGLE_API_AVAILABLE:
        logger.warning("google-api-python-client not installed")
        return None

    client_id = os.getenv("YOUTUBE_CLIENT_ID", "")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "")
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "")

    if not all([client_id, client_secret, refresh_token]):
        logger.warning("YouTube OAuth credentials missing — upload skipped")
        return None

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        client_id=client_id,
        client_secret=client_secret,
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    return credentials


# ---------------------------------------------------------------------------
# Upload helpers
# ---------------------------------------------------------------------------

def _build_video_metadata(
    title: str,
    description: str,
    tags: list[str],
    category_id: str = "22",     # 22 = People & Blogs
) -> dict[str, Any]:
    """Build the YouTube video resource metadata dict.

    Args:
        title:       Video title (max 100 chars).
        description: Video description.
        tags:        List of tag strings.
        category_id: YouTube category ID string.

    Returns:
        A YouTube resource body dict for the videos.insert call.
    """
    return {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:30],
            "categoryId": category_id,
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
            "madeForKids": False,
        },
    }


def upload_video(
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    category_id: str = "22",
    max_retries: int = 3,
) -> str | None:
    """Upload a video file to YouTube.

    Args:
        video_path:  Path to the MP4 video file.
        title:       YouTube video title.
        description: YouTube description.
        tags:        Tag list.
        category_id: YouTube category ID.
        max_retries: Number of retry attempts on transient errors.

    Returns:
        The YouTube video URL string on success, or None on failure.
    """
    if not video_path.exists():
        logger.error("Video file does not exist: %s", video_path)
        return None

    if not GOOGLE_API_AVAILABLE:
        logger.warning("Google API unavailable — simulating upload in dry-run mode")
        fake_url = f"https://youtube.com/shorts/DRYRUN_{int(time.time())}"
        logger.info("Dry-run upload URL: %s", fake_url)
        return fake_url

    credentials = _build_credentials()
    if not credentials:
        return None

    try:
        youtube = build("youtube", "v3", credentials=credentials)
    except Exception as exc:  # noqa: BLE001
        logger.error("Failed to build YouTube API client: %s", exc)
        return None

    body = _build_video_metadata(title, description, tags, category_id)
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True)

    for attempt in range(1, max_retries + 1):
        try:
            request = youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media,
            )
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    logger.info("Upload progress: %.0f%%", status.progress() * 100)

            video_id = response.get("id", "")
            url = f"https://youtube.com/shorts/{video_id}"
            logger.info("Upload complete: %s", url)
            return url

        except HttpError as exc:
            if exc.resp.status in (500, 502, 503, 504):
                wait = 2 ** attempt
                logger.warning(
                    "Transient HTTP %d on attempt %d/%d — retrying in %ds",
                    exc.resp.status, attempt, max_retries, wait,
                )
                time.sleep(wait)
            else:
                logger.error("YouTube upload failed (HTTP %d): %s", exc.resp.status, exc)
                return None
        except Exception as exc:  # noqa: BLE001
            logger.error("Upload error on attempt %d/%d: %s", attempt, max_retries, exc)
            if attempt >= max_retries:
                return None
            time.sleep(2 ** attempt)

    return None
