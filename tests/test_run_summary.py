"""Tests for src/run_summary.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import time
from pathlib import Path
from unittest.mock import patch

import pytest

from src.run_summary import (
    RunSummary,
    StageTiming,
    create_run_summary,
    log_run_summary,
    save_run_summary,
)

SAMPLE_TOPIC = "Viral Chinese street performer goes global"


class TestStageTiming:
    def test_duration_calculated(self):
        t = StageTiming(stage_name="Test Stage", started_at=100.0, finished_at=110.0)
        assert t.duration == 10.0

    def test_duration_zero_when_not_finished(self):
        t = StageTiming(stage_name="Test Stage", started_at=100.0)
        assert t.duration == 0.0

    def test_default_success_true(self):
        t = StageTiming(stage_name="Test", started_at=0.0)
        assert t.success is True


class TestRunSummary:
    def test_create_run_summary(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        assert isinstance(summary, RunSummary)
        assert summary.topic == SAMPLE_TOPIC
        assert summary.run_id.startswith("run_")

    def test_total_duration(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.started_at = 100.0
        summary.finished_at = 145.0
        assert summary.total_duration == 45.0

    def test_begin_stage_adds_to_stages(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        t = summary.begin_stage("Stage 1")
        assert len(summary.stages) == 1
        assert t.stage_name == "Stage 1"

    def test_end_stage_records_finish(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        t = summary.begin_stage("Stage 1")
        time.sleep(0.01)
        summary.end_stage(t)
        assert t.finished_at > t.started_at
        assert t.success is True

    def test_end_stage_failure_adds_error(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        t = summary.begin_stage("Bad Stage")
        summary.end_stage(t, success=False, error="Something went wrong")
        assert not t.success
        assert any("Something went wrong" in e for e in summary.errors)

    def test_add_warning(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.add_warning("Music not available")
        assert "Music not available" in summary.warnings

    def test_format_summary_contains_topic(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.finished_at = time.time()
        summary.success = True
        report = summary.format_summary()
        assert SAMPLE_TOPIC in report

    def test_format_summary_shows_success(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.finished_at = time.time()
        summary.success = True
        report = summary.format_summary()
        assert "SUCCESS" in report

    def test_format_summary_shows_failure(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.finished_at = time.time()
        summary.success = False
        report = summary.format_summary()
        assert "FAILED" in report


class TestSaveRunSummary:
    def test_saves_json_file(self, tmp_path):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.finished_at = time.time()
        summary.success = True

        with patch("src.run_summary.config") as mock_cfg:
            mock_cfg.ARTIFACTS_DIR = str(tmp_path)
            saved_path = save_run_summary(summary)

        assert saved_path.exists()
        assert saved_path.suffix == ".json"

    def test_saved_file_contains_topic(self, tmp_path):
        import json
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.finished_at = time.time()

        with patch("src.run_summary.config") as mock_cfg:
            mock_cfg.ARTIFACTS_DIR = str(tmp_path)
            saved_path = save_run_summary(summary)

        data = json.loads(saved_path.read_text())
        assert data["topic"] == SAMPLE_TOPIC


class TestLogRunSummary:
    def test_does_not_raise(self):
        summary = create_run_summary(SAMPLE_TOPIC)
        summary.finished_at = time.time()
        # Should not raise
        log_run_summary(summary)
