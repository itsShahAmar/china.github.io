"""Tests for src/uploader.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.uploader import (
    _build_video_metadata,
    upload_video,
)

SAMPLE_TITLE = "Why China Is Going Viral Over This Street Performer 🇨🇳"
SAMPLE_DESCRIPTION = "Explaining viral Chinese content for US audiences. Subscribe!"
SAMPLE_TAGS = ["china", "viral", "chinese", "douyin", "bilibili", "shorts"]


class TestBuildVideoMetadata:
    def test_returns_dict(self):
        meta = _build_video_metadata(SAMPLE_TITLE, SAMPLE_DESCRIPTION, SAMPLE_TAGS)
        assert isinstance(meta, dict)

    def test_has_snippet_and_status(self):
        meta = _build_video_metadata(SAMPLE_TITLE, SAMPLE_DESCRIPTION, SAMPLE_TAGS)
        assert "snippet" in meta
        assert "status" in meta

    def test_title_truncated_to_100(self):
        long_title = "A" * 200
        meta = _build_video_metadata(long_title, SAMPLE_DESCRIPTION, SAMPLE_TAGS)
        assert len(meta["snippet"]["title"]) <= 100

    def test_tags_limited_to_30(self):
        many_tags = [f"tag{i}" for i in range(50)]
        meta = _build_video_metadata(SAMPLE_TITLE, SAMPLE_DESCRIPTION, many_tags)
        assert len(meta["snippet"]["tags"]) <= 30

    def test_privacy_status_public(self):
        meta = _build_video_metadata(SAMPLE_TITLE, SAMPLE_DESCRIPTION, SAMPLE_TAGS)
        assert meta["status"]["privacyStatus"] == "public"

    def test_not_made_for_kids(self):
        meta = _build_video_metadata(SAMPLE_TITLE, SAMPLE_DESCRIPTION, SAMPLE_TAGS)
        assert meta["status"]["madeForKids"] is False

    def test_english_language(self):
        meta = _build_video_metadata(SAMPLE_TITLE, SAMPLE_DESCRIPTION, SAMPLE_TAGS)
        assert meta["snippet"]["defaultLanguage"] == "en"


class TestUploadVideo:
    def test_returns_none_for_nonexistent_file(self, tmp_path):
        fake_path = tmp_path / "nonexistent.mp4"
        result = upload_video(
            video_path=fake_path,
            title=SAMPLE_TITLE,
            description=SAMPLE_DESCRIPTION,
            tags=SAMPLE_TAGS,
        )
        assert result is None

    @patch("src.uploader.GOOGLE_API_AVAILABLE", False)
    def test_dry_run_without_google_api(self, tmp_path):
        """Should return a dry-run URL when Google API is not installed."""
        video_path = tmp_path / "video.mp4"
        video_path.write_bytes(b"fake video content")

        result = upload_video(
            video_path=video_path,
            title=SAMPLE_TITLE,
            description=SAMPLE_DESCRIPTION,
            tags=SAMPLE_TAGS,
        )
        # Should return a dry-run URL
        assert result is not None
        assert "youtube" in result.lower() or "DRYRUN" in result

    @patch.dict("os.environ", {
        "YOUTUBE_CLIENT_ID": "",
        "YOUTUBE_CLIENT_SECRET": "",
        "YOUTUBE_REFRESH_TOKEN": "",
    })
    def test_returns_none_without_credentials(self, tmp_path):
        """Should return None when OAuth credentials are missing."""
        video_path = tmp_path / "video.mp4"
        video_path.write_bytes(b"fake video")

        with patch("src.uploader.GOOGLE_API_AVAILABLE", True):
            result = upload_video(
                video_path=video_path,
                title=SAMPLE_TITLE,
                description=SAMPLE_DESCRIPTION,
                tags=SAMPLE_TAGS,
            )
        assert result is None
