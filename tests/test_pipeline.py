"""Tests for src/pipeline.py — Chinese Viral Videos Factory."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch, call

import pytest

# We import the module-level functions individually to allow mocking
import src.pipeline as pipeline_module


SAMPLE_TOPIC = "Viral Chinese street performer crowd reaction"
SAMPLE_SCRIPT_DATA = {
    "title": "Why China Is Going Viral Over This Incredible Performance",
    "script": (
        "Stop scrolling. This Chinese street performer just made 40 million people watch. "
        "Here is what happened and why it matters. The cultural context is important. "
        "In China, performers like this dedicate their lives to a single craft. "
        "The crowd reaction tells you everything. Subscribe for more viral China content."
    ),
    "caption_script": "Same as script",
    "hook": "Stop scrolling — this Chinese viral moment is unreal.",
    "scenes": ["crowd reaction china", "street performer skill"],
    "tags": ["china", "viral", "chinese", "douyin", "bilibili"] * 4,
    "description": "Viral Chinese content explained for US audiences.",
}


class TestPipelineImports:
    def test_run_pipeline_importable(self):
        assert callable(pipeline_module.run_pipeline)

    def test_stage_functions_importable(self):
        assert callable(pipeline_module._stage_trending)
        assert callable(pipeline_module._stage_script)
        assert callable(pipeline_module._stage_qa)
        assert callable(pipeline_module._stage_tts)
        assert callable(pipeline_module._stage_video)
        assert callable(pipeline_module._stage_upload)


class TestIndividualStages:
    def test_stage_trending_returns_topic(self):
        from src.run_summary import create_run_summary
        summary = create_run_summary("")
        with patch("src.pipeline.get_best_topic", return_value=SAMPLE_TOPIC):
            topic = pipeline_module._stage_trending(summary)
        assert topic == SAMPLE_TOPIC
        assert summary.topic == SAMPLE_TOPIC

    def test_stage_script_returns_dict(self):
        from src.run_summary import create_run_summary
        summary = create_run_summary(SAMPLE_TOPIC)
        with patch("src.pipeline.generate_script", return_value=SAMPLE_SCRIPT_DATA):
            result = pipeline_module._stage_script(summary, SAMPLE_TOPIC)
        assert isinstance(result, dict)
        assert result["title"] == SAMPLE_SCRIPT_DATA["title"]

    def test_stage_qa_returns_script_data(self):
        from src.run_summary import create_run_summary
        from src.qa_validator import ValidationResult
        summary = create_run_summary(SAMPLE_TOPIC)
        mock_result = ValidationResult(passed=True)
        with patch("src.pipeline.validate_script_data", return_value=mock_result):
            result = pipeline_module._stage_qa(summary, SAMPLE_SCRIPT_DATA)
        assert isinstance(result, dict)

    def test_stage_music_returns_none_on_failure(self):
        from src.run_summary import create_run_summary
        summary = create_run_summary(SAMPLE_TOPIC)
        with patch("src.pipeline.get_music_for_scenes", side_effect=Exception("music failed")):
            result = pipeline_module._stage_music(summary, SAMPLE_SCRIPT_DATA, SAMPLE_TOPIC)
        assert result is None

    def test_stage_upload_handles_none_url(self, tmp_path):
        from src.run_summary import create_run_summary
        summary = create_run_summary(SAMPLE_TOPIC)
        video_path = tmp_path / "video.mp4"
        video_path.write_bytes(b"fake")
        with patch("src.pipeline.upload_video", return_value=None):
            result = pipeline_module._stage_upload(summary, video_path, SAMPLE_SCRIPT_DATA)
        assert result is None


class TestRunPipeline:
    @patch("src.pipeline.upload_video", return_value="https://youtube.com/shorts/test123")
    @patch("src.pipeline.create_video")
    @patch("src.pipeline.get_music_for_scenes", return_value=None)
    @patch("src.pipeline.generate_narration")
    @patch("src.pipeline.analyze_virality")
    @patch("src.pipeline.validate_script_data")
    @patch("src.pipeline.generate_enhanced_script", return_value=SAMPLE_SCRIPT_DATA)
    @patch("src.pipeline.generate_script", return_value=SAMPLE_SCRIPT_DATA)
    @patch("src.pipeline.get_best_topic", return_value=SAMPLE_TOPIC)
    @patch("src.pipeline.save_run_summary")
    @patch("src.pipeline.log_run_summary")
    def test_run_pipeline_success(
        self,
        mock_log,
        mock_save,
        mock_topic,
        mock_script,
        mock_enhanced,
        mock_validate,
        mock_virality,
        mock_narration,
        mock_music,
        mock_video,
        mock_upload,
        tmp_path,
    ):
        from src.qa_validator import ValidationResult
        from src.virality_optimizer import ViralityReport, FactorScore
        import time

        mock_validate.return_value = ValidationResult(passed=True)
        mock_virality.return_value = ViralityReport(
            topic=SAMPLE_TOPIC, title="Test", overall_score=0.75, factors=[], suggestions=[]
        )
        mock_narration.return_value = (tmp_path / "audio.mp3", 30.0)
        mock_video.return_value = tmp_path / "video.mp4"
        (tmp_path / "video.mp4").write_bytes(b"fake")

        with patch("src.pipeline.config") as mock_cfg:
            mock_cfg.LOG_LEVEL = "WARNING"
            mock_cfg.OUTPUT_DIR = str(tmp_path)
            # Should not raise
            try:
                pipeline_module.run_pipeline()
            except SystemExit as e:
                # If pipeline exits 0 (success), that's fine
                if e.code != 0:
                    pytest.fail(f"run_pipeline exited with code {e.code}")
