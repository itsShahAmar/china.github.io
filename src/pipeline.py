"""pipeline.py — Main orchestration pipeline for the Chinese Viral Videos Factory.

Runs the full 9-stage automated pipeline:
  1. Trend discovery — find the best viral Chinese topic
  2. Script generation — AI-powered English script for US audiences
  3. Enhanced script — step-by-step explanation enhancement
  4. QA validation — content policy + quality check
  5. Virality optimisation — score and suggest improvements
  6. TTS narration — US English voice synthesis
  7. Music selection — background music
  8. Video assembly — 1080×1920 Shorts video
  9. Upload — YouTube Shorts upload

Run with::

    python -m src.pipeline
"""

from __future__ import annotations

import logging
import os
import sys
import time
from pathlib import Path

import config
from src.run_summary import RunSummary, create_run_summary, log_run_summary, save_run_summary
from src.trending import get_best_topic
from src.scriptwriter import generate_script
from src.enhanced_scriptwriter import generate_enhanced_script
from src.qa_validator import validate_script_data
from src.virality_optimizer import analyze_virality
from src.tts import generate_narration
from src.music_selector import get_music_for_scenes
from src.video_creator import create_video
from src.uploader import upload_video

logging.basicConfig(
    level=getattr(logging, getattr(config, "LOG_LEVEL", "INFO")),
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pipeline stages
# ---------------------------------------------------------------------------

def _stage_trending(summary: RunSummary) -> str:
    """Stage 1: Discover the best trending viral Chinese topic."""
    t = summary.begin_stage("1. Trend Discovery")
    try:
        topic = get_best_topic()
        summary.topic = topic
        logger.info("🇨🇳 Selected topic: %s", topic)
        summary.end_stage(t)
        return topic
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        raise


def _stage_script(summary: RunSummary, topic: str) -> dict:
    """Stage 2: Generate a US-English explanation script."""
    t = summary.begin_stage("2. Script Generation")
    try:
        script_data = generate_script(topic)
        summary.script_word_count = len(script_data.get("script", "").split())
        summary.tags_count = len(script_data.get("tags", []))
        logger.info("📝 Script generated (%d words)", summary.script_word_count)
        summary.end_stage(t)
        return script_data
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        raise


def _stage_enhanced_script(summary: RunSummary, topic: str, script_data: dict) -> dict:
    """Stage 3: Enhance script with step-by-step explanation structure."""
    t = summary.begin_stage("3. Enhanced Script")
    try:
        enhanced = generate_enhanced_script(topic)
        # Merge: keep AI-enhanced script if it's longer/richer
        if len(enhanced.get("script", "")) > len(script_data.get("script", "")):
            script_data = enhanced
        summary.end_stage(t)
        return script_data
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        summary.add_warning(f"Enhanced script failed, using base script: {exc}")
        return script_data


def _stage_qa(summary: RunSummary, script_data: dict) -> dict:
    """Stage 4: QA validation."""
    t = summary.begin_stage("4. QA Validation")
    try:
        result = validate_script_data(script_data)
        for warn in result.warnings:
            summary.add_warning(warn)
        if not result.passed:
            logger.warning("QA validation failed: %s", result.errors)
            for err in result.errors:
                summary.add_warning(f"QA: {err}")
        summary.end_stage(t, success=result.passed)
        return script_data
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        summary.add_warning(f"QA validation error: {exc}")
        return script_data


def _stage_virality(summary: RunSummary, script_data: dict, topic: str) -> None:
    """Stage 5: Virality optimisation analysis."""
    t = summary.begin_stage("5. Virality Optimisation")
    try:
        report = analyze_virality(script_data, topic)
        summary.virality_score = report.overall_percentage
        logger.info("🔥 Virality score: %.1f%%", report.overall_percentage)
        for suggestion in report.suggestions[:5]:
            logger.info("  💡 %s", suggestion)
        summary.end_stage(t)
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        summary.add_warning(f"Virality analysis failed: {exc}")


def _stage_tts(summary: RunSummary, script_data: dict) -> tuple[Path, float]:
    """Stage 6: TTS narration generation."""
    t = summary.begin_stage("6. TTS Narration")
    try:
        output_dir = Path(getattr(config, "OUTPUT_DIR", "output"))
        audio_path, duration = generate_narration(
            script=script_data["script"],
            output_dir=output_dir,
        )
        summary.audio_duration = duration
        logger.info("🎙️ Narration generated: %.1fs", duration)
        summary.end_stage(t)
        return audio_path, duration
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        raise


def _stage_music(summary: RunSummary, script_data: dict, topic: str) -> Path | None:
    """Stage 7: Background music selection."""
    t = summary.begin_stage("7. Music Selection")
    try:
        music_path = get_music_for_scenes(script_data.get("scenes", []), topic)
        logger.info("🎵 Music: %s", music_path or "none")
        summary.end_stage(t)
        return music_path
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        summary.add_warning(f"Music selection failed: {exc}")
        return None


def _stage_video(
    summary: RunSummary,
    audio_path: Path,
    script_data: dict,
    audio_duration: float,
    music_path: Path | None,
) -> Path:
    """Stage 8: Video assembly."""
    t = summary.begin_stage("8. Video Assembly")
    try:
        video_path = create_video(
            audio_path=audio_path,
            script_text=script_data["script"],
            scenes=script_data.get("scenes", []),
            audio_duration=audio_duration,
            hook_text=script_data.get("hook", ""),
            music_path=music_path,
        )
        summary.video_path = str(video_path)
        logger.info("🎬 Video assembled: %s", video_path)
        summary.end_stage(t)
        return video_path
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        raise


def _stage_upload(summary: RunSummary, video_path: Path, script_data: dict) -> str | None:
    """Stage 9: YouTube upload."""
    t = summary.begin_stage("9. YouTube Upload")
    try:
        url = upload_video(
            video_path=video_path,
            title=script_data.get("title", ""),
            description=script_data.get("description", ""),
            tags=script_data.get("tags", []),
        )
        summary.upload_url = url or ""
        if url:
            logger.info("🚀 Uploaded: %s", url)
        else:
            logger.warning("Upload returned no URL")
        summary.end_stage(t, success=bool(url))
        return url
    except Exception as exc:  # noqa: BLE001
        summary.end_stage(t, success=False, error=str(exc))
        summary.add_warning(f"Upload failed: {exc}")
        return None


# ---------------------------------------------------------------------------
# Main pipeline entry point
# ---------------------------------------------------------------------------

def run_pipeline() -> None:
    """Run the complete Chinese Viral Videos Factory pipeline.

    Executes all 9 stages in sequence.  Failures in non-critical stages
    (enhanced script, QA, virality, music) are logged as warnings and do
    not abort the run.  Critical stages (trending, script, TTS, video)
    will raise on failure.
    """
    logger.info("=" * 60)
    logger.info("🇨🇳 Chinese Viral Videos Factory — Pipeline Starting")
    logger.info("=" * 60)

    summary = create_run_summary(topic="")

    try:
        # Stage 1: Trending
        topic = _stage_trending(summary)

        # Stage 2: Script
        script_data = _stage_script(summary, topic)

        # Stage 3: Enhanced script (non-critical)
        script_data = _stage_enhanced_script(summary, topic, script_data)

        # Stage 4: QA (non-critical failures)
        script_data = _stage_qa(summary, script_data)

        # Stage 5: Virality (non-critical)
        _stage_virality(summary, script_data, topic)

        # Stage 6: TTS
        audio_path, audio_duration = _stage_tts(summary, script_data)

        # Stage 7: Music (non-critical)
        music_path = _stage_music(summary, script_data, topic)

        # Stage 8: Video
        video_path = _stage_video(summary, audio_path, script_data, audio_duration, music_path)

        # Stage 9: Upload
        _stage_upload(summary, video_path, script_data)

        summary.success = True

    except Exception as exc:  # noqa: BLE001
        logger.error("Pipeline failed: %s", exc, exc_info=True)
        summary.success = False
        summary.errors.append(str(exc))

    finally:
        summary.finished_at = time.time()
        log_run_summary(summary)
        save_run_summary(summary)

    if not summary.success:
        sys.exit(1)


if __name__ == "__main__":
    run_pipeline()
