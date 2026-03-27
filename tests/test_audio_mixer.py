"""Tests for src/audio_mixer.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


class TestMixAudio:
    def test_import_succeeds(self):
        from src.audio_mixer import mix_audio
        assert callable(mix_audio)

    def test_normalise_audio_importable(self):
        from src.audio_mixer import normalise_audio
        assert callable(normalise_audio)

    def test_mix_audio_without_pydub(self, tmp_path):
        """mix_audio should copy narration unchanged when pydub is not available."""
        # Create a minimal WAV narration file
        narration = tmp_path / "narration.wav"
        with wave.open(str(narration), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(b"\x00\x00" * 44100)  # 1 second of silence

        with patch("src.audio_mixer.PYDUB_AVAILABLE", False):
            from src.audio_mixer import mix_audio
            output_path, duration = mix_audio(
                narration_path=narration,
                music_path=None,
                output_dir=tmp_path,
            )

        assert output_path.exists()
        assert duration >= 0

    def test_mix_audio_no_music_no_pydub(self, tmp_path):
        from src.audio_mixer import mix_audio
        narration = tmp_path / "narration.wav"
        with wave.open(str(narration), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(b"\x00\x00" * 44100)

        with patch("src.audio_mixer.PYDUB_AVAILABLE", False):
            output_path, duration = mix_audio(
                narration_path=narration,
                output_dir=tmp_path,
            )
        assert output_path.exists()

    def test_normalise_audio_copies_when_no_pydub(self, tmp_path):
        from src.audio_mixer import normalise_audio
        audio = tmp_path / "test.wav"
        with wave.open(str(audio), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(b"\x00\x00" * 44100)

        with patch("src.audio_mixer.PYDUB_AVAILABLE", False):
            result = normalise_audio(audio, output_dir=tmp_path)

        assert result.exists()
