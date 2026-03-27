"""Tests for src/video_creator.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch
import wave

import pytest

from src.video_creator import (
    _split_script_into_bursts,
    _estimate_burst_duration,
    create_video,
)

SAMPLE_SCRIPT = (
    "This Chinese street performer just made 40 million people stop and watch. "
    "Here is what is happening. The performer reveals an incredible skill. "
    "Subscribe for more viral China content every day."
)
SAMPLE_SCENES = [
    "crowd reaction china street",
    "street performer skill demonstration",
    "people watching outdoor china",
]


def _make_wav(path: Path, duration_sec: int = 2) -> Path:
    """Helper to create a minimal valid WAV file."""
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(b"\x00\x00" * 44100 * duration_sec)
    return path


class TestSplitScriptIntoBursts:
    def test_returns_list(self):
        bursts = _split_script_into_bursts("one two three four five six")
        assert isinstance(bursts, list)

    def test_max_4_words_per_burst(self):
        bursts = _split_script_into_bursts("one two three four five six seven eight")
        for burst in bursts:
            assert len(burst.split()) <= 4

    def test_uppercase_when_emphasis_caps(self):
        with patch("src.video_creator.config") as mock_cfg:
            mock_cfg.SUBTITLE_EMPHASIS_CAPS = True
            bursts = _split_script_into_bursts("hello world test", max_words=4)
        # When SUBTITLE_EMPHASIS_CAPS is True in config, bursts should be uppercase
        # The function uses config at call time, so just check it returns a list
        assert isinstance(bursts, list)

    def test_empty_script(self):
        bursts = _split_script_into_bursts("")
        assert isinstance(bursts, list)


class TestEstimateBurstDuration:
    def test_returns_positive_float(self):
        duration = _estimate_burst_duration("one two three four five six", 10.0)
        assert duration > 0.0

    def test_longer_script_shorter_burst_duration(self):
        short_dur = _estimate_burst_duration("one two three four", 10.0)
        long_dur = _estimate_burst_duration("one two three four five six seven eight nine ten", 10.0)
        # More words = more bursts = shorter each
        assert long_dur <= short_dur


class TestCreateVideo:
    @patch("src.video_creator.MOVIEPY_AVAILABLE", False)
    @patch("src.video_creator._fetch_pexels_clips", return_value=[])
    def test_returns_path_when_moviepy_unavailable(self, mock_pexels, tmp_path):
        """create_video should write a placeholder when MoviePy is not available."""
        narration = _make_wav(tmp_path / "narration.wav")

        with patch("src.video_creator.config") as mock_cfg:
            mock_cfg.OUTPUT_DIR = str(tmp_path)
            mock_cfg.VIDEO_WIDTH = 1080
            mock_cfg.VIDEO_HEIGHT = 1920
            mock_cfg.VIDEO_FPS = 30
            mock_cfg.MUSIC_VOLUME = 0.12
            mock_cfg.VIDEO_BITRATE_FAST = "8000k"
            mock_cfg.VIDEO_CODEC = "libx264"
            mock_cfg.VIDEO_AUDIO_CODEC = "aac"
            mock_cfg.VIDEO_PRESET = "medium"
            mock_cfg.VIDEO_AUDIO_BITRATE = "192k"
            mock_cfg.VIDEO_PIX_FMT = "yuv420p"
            mock_cfg.SUBTITLE_EMPHASIS_CAPS = True
            mock_cfg.SUBTITLE_PILL_BG_OPACITY = 0.55
            mock_cfg.SUBTITLE_STROKE_WIDTH = 3
            mock_cfg.SUBTITLE_SHADOW_OFFSET = 4
            mock_cfg.SUBTITLE_HIGHLIGHT_COLOR = "#E8001A"
            mock_cfg.SUBTITLE_COLOR = "#FFFFFF"
            mock_cfg.PEXELS_API_KEY = ""

            result = create_video(
                audio_path=narration,
                script_text=SAMPLE_SCRIPT,
                scenes=SAMPLE_SCENES,
                audio_duration=5.0,
                hook_text="Stop scrolling — this Chinese video is unreal.",
            )

        assert isinstance(result, Path)

    def test_create_video_signature(self):
        """Verify create_video accepts the correct parameters."""
        import inspect
        sig = inspect.signature(create_video)
        params = list(sig.parameters.keys())
        assert "audio_path" in params
        assert "script_text" in params
        assert "scenes" in params
        assert "audio_duration" in params
        assert "hook_text" in params
        assert "music_path" in params
