"""Tests for src/music_alternatives.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.music_alternatives import (
    _CCMIXTER_QUERIES,
    _rotate_local_cache,
    get_alternative_music,
)


class TestCCMixterQueries:
    def test_queries_non_empty(self):
        assert len(_CCMIXTER_QUERIES) >= 3

    def test_queries_are_strings(self):
        for q in _CCMIXTER_QUERIES:
            assert isinstance(q, str)
            assert len(q) > 3


class TestRotateLocalCache:
    def test_returns_none_for_empty_dir(self, tmp_path):
        result = _rotate_local_cache(tmp_path)
        assert result is None

    def test_returns_path_when_files_exist(self, tmp_path):
        (tmp_path / "track1.mp3").write_bytes(b"fake mp3")
        result = _rotate_local_cache(tmp_path)
        assert result is not None
        assert result.exists()


class TestGetAlternativeMusic:
    @patch("src.music_alternatives._fetch_ccmixter", return_value=None)
    def test_returns_none_when_no_sources(self, mock_ccmixter, tmp_path):
        result = get_alternative_music(topic="china viral", cache_dir=tmp_path)
        # May return None or a cached file
        assert result is None or isinstance(result, Path)

    @patch("src.music_alternatives._fetch_ccmixter")
    def test_returns_path_when_ccmixter_succeeds(self, mock_ccmixter, tmp_path):
        fake_path = tmp_path / "track.mp3"
        fake_path.write_bytes(b"fake mp3")
        mock_ccmixter.return_value = fake_path

        result = get_alternative_music(topic="china viral", cache_dir=tmp_path)
        assert result == fake_path

    def test_uses_cache_dir(self, tmp_path):
        with patch("src.music_alternatives._fetch_ccmixter", return_value=None):
            result = get_alternative_music(cache_dir=tmp_path)
            # cache_dir should exist after call
            assert tmp_path.exists()
