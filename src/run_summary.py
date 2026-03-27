"""run_summary.py — Pipeline run summary logger for the Chinese Viral Videos
Factory pipeline.

Collects metrics from each pipeline run and writes a structured JSON summary
to the artifacts directory for debugging and monitoring.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import config

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class StageTiming:
    """Timing record for a single pipeline stage."""

    stage_name: str
    started_at: float
    finished_at: float = 0.0
    success: bool = True
    error: str = ""

    @property
    def duration(self) -> float:
        """Duration of the stage in seconds."""
        return max(0.0, self.finished_at - self.started_at)


@dataclass
class RunSummary:
    """Complete summary of a single pipeline run."""

    run_id: str
    topic: str
    started_at: float = field(default_factory=time.time)
    finished_at: float = 0.0
    success: bool = False
    video_path: str = ""
    upload_url: str = ""
    virality_score: float = 0.0
    stages: list[StageTiming] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    script_word_count: int = 0
    tags_count: int = 0
    audio_duration: float = 0.0

    @property
    def total_duration(self) -> float:
        """Total pipeline duration in seconds."""
        return max(0.0, self.finished_at - self.started_at)

    def begin_stage(self, stage_name: str) -> StageTiming:
        """Record the start of a pipeline stage.

        Args:
            stage_name: Human-readable name of the stage.

        Returns:
            A StageTiming instance (stored in self.stages).
        """
        timing = StageTiming(stage_name=stage_name, started_at=time.time())
        self.stages.append(timing)
        logger.info("[Stage] %s — started", stage_name)
        return timing

    def end_stage(
        self,
        timing: StageTiming,
        success: bool = True,
        error: str = "",
    ) -> None:
        """Record the end of a pipeline stage.

        Args:
            timing:  The StageTiming instance returned by begin_stage.
            success: Whether the stage completed successfully.
            error:   Optional error message.
        """
        timing.finished_at = time.time()
        timing.success = success
        timing.error = error
        status = "✅" if success else "❌"
        logger.info(
            "[Stage] %s — %s (%.1fs)", timing.stage_name, status, timing.duration
        )
        if not success and error:
            self.errors.append(f"{timing.stage_name}: {error}")

    def add_warning(self, message: str) -> None:
        """Add a warning to the run summary."""
        self.warnings.append(message)
        logger.warning("Run warning: %s", message)

    def format_summary(self) -> str:
        """Return a human-readable summary string."""
        status = "✅ SUCCESS" if self.success else "❌ FAILED"
        lines = [
            "=" * 60,
            f"🇨🇳 Chinese Viral Videos Factory — Run Summary",
            f"   Run ID   : {self.run_id}",
            f"   Topic    : {self.topic}",
            f"   Status   : {status}",
            f"   Duration : {self.total_duration:.1f}s",
            f"   Virality : {self.virality_score:.1f}%",
            "=" * 60,
        ]
        for stage in self.stages:
            mark = "✅" if stage.success else "❌"
            lines.append(f"  {mark} {stage.stage_name:<30} {stage.duration:.1f}s")
        if self.errors:
            lines.append("")
            lines.append("Errors:")
            for e in self.errors:
                lines.append(f"  • {e}")
        if self.warnings:
            lines.append("")
            lines.append("Warnings:")
            for w in self.warnings:
                lines.append(f"  • {w}")
        lines.append("=" * 60)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def create_run_summary(topic: str) -> RunSummary:
    """Create a new RunSummary for a pipeline run.

    Args:
        topic: The video topic being processed.

    Returns:
        A new RunSummary instance.
    """
    run_id = f"run_{int(time.time())}"
    return RunSummary(run_id=run_id, topic=topic)


def save_run_summary(summary: RunSummary) -> Path:
    """Write a RunSummary to JSON in the artifacts directory.

    Args:
        summary: The completed RunSummary.

    Returns:
        Path to the written JSON file.
    """
    artifacts_dir = Path(getattr(config, "ARTIFACTS_DIR", "artifacts"))
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    output_path = artifacts_dir / f"{summary.run_id}.json"
    data = asdict(summary)
    output_path.write_text(json.dumps(data, indent=2, default=str))
    logger.info("Run summary saved: %s", output_path)
    return output_path


def log_run_summary(summary: RunSummary) -> None:
    """Print the run summary to the logger.

    Args:
        summary: The completed RunSummary.
    """
    logger.info("\n%s", summary.format_summary())
