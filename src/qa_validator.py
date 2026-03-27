"""qa_validator.py — Quality assurance validator for the Chinese Viral Videos
Factory pipeline.

Validates generated scripts and video metadata before upload, checking for:
  - Forbidden / inappropriate terms
  - Script length requirements
  - Required metadata fields
  - Tag count minimums
  - Misinformation-risk terms
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Forbidden terms (content policy + misinformation prevention)
# ---------------------------------------------------------------------------

_FORBIDDEN_SCRIPT_TERMS: frozenset[str] = frozenset({
    # Adult / harmful content
    "nsfw", "explicit", "adult content", "pornography",
    # Violence
    "murder", "kill", "assault", "attack",
    # Misinformation / political bias
    "propaganda", "bioweapon", "deep state", "conspiracy",
    "fake news", "hoax", "they don't want you to know",
    "secret agenda", "cover up", "coverup",
    "ccp overthrow", "genocide", "invasion", "espionage",
    # Hate speech
    "racist", "hate speech", "slur",
    # Medical misinformation
    "cure cancer", "miracle cure", "doctors won't tell",
})

# ---------------------------------------------------------------------------
# Validation thresholds
# ---------------------------------------------------------------------------

_MIN_SCRIPT_WORDS = 50
_MAX_SCRIPT_WORDS = 300
_MIN_TAGS = 10
_MAX_TAGS = 35
_MAX_TITLE_CHARS = 100
_MIN_TITLE_CHARS = 10


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class ValidationResult:
    """Result of a QA validation check."""

    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        """Add a validation error (causes passed=False)."""
        self.errors.append(message)
        self.passed = False

    def add_warning(self, message: str) -> None:
        """Add a validation warning (does not affect passed)."""
        self.warnings.append(message)

    def format_report(self) -> str:
        """Return a human-readable validation report."""
        status = "✅ PASSED" if self.passed else "❌ FAILED"
        lines = [f"QA Validation: {status}"]
        for err in self.errors:
            lines.append(f"  ERROR: {err}")
        for warn in self.warnings:
            lines.append(f"  WARN:  {warn}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Validators
# ---------------------------------------------------------------------------

def _check_forbidden_terms(text: str, field_name: str, result: ValidationResult) -> None:
    """Check *text* for forbidden terms and add errors to *result*."""
    lower = text.lower()
    for term in _FORBIDDEN_SCRIPT_TERMS:
        if term in lower:
            result.add_error(f"Forbidden term '{term}' found in {field_name}")


def _check_script_length(script: str, result: ValidationResult) -> None:
    """Validate script word count is within acceptable bounds."""
    word_count = len(script.split())
    if word_count < _MIN_SCRIPT_WORDS:
        result.add_error(
            f"Script too short: {word_count} words (minimum {_MIN_SCRIPT_WORDS})"
        )
    elif word_count > _MAX_SCRIPT_WORDS:
        result.add_warning(
            f"Script may be too long: {word_count} words (recommended max {_MAX_SCRIPT_WORDS})"
        )


def _check_title(title: str, result: ValidationResult) -> None:
    """Validate video title."""
    if not title or not title.strip():
        result.add_error("Title is empty")
        return
    length = len(title)
    if length < _MIN_TITLE_CHARS:
        result.add_error(f"Title too short: {length} chars (minimum {_MIN_TITLE_CHARS})")
    if length > _MAX_TITLE_CHARS:
        result.add_warning(f"Title may be too long: {length} chars (recommended max {_MAX_TITLE_CHARS})")


def _check_tags(tags: list[str], result: ValidationResult) -> None:
    """Validate tag list."""
    n = len(tags)
    if n < _MIN_TAGS:
        result.add_error(f"Too few tags: {n} (minimum {_MIN_TAGS})")
    if n > _MAX_TAGS:
        result.add_warning(f"Too many tags: {n} (YouTube max is 30, recommended max {_MAX_TAGS})")


def _check_description(description: str, result: ValidationResult) -> None:
    """Validate video description."""
    if not description or not description.strip():
        result.add_warning("Description is empty — adding one improves SEO")
        return
    _check_forbidden_terms(description, "description", result)


def _check_hook(hook: str, result: ValidationResult) -> None:
    """Validate the video hook."""
    if not hook or not hook.strip():
        result.add_warning("No hook provided — hook-first captions improve retention")
        return
    if len(hook.split()) > 25:
        result.add_warning("Hook may be too long — aim for 10–15 words maximum")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def validate_script_data(script_data: dict[str, Any]) -> ValidationResult:
    """Validate a complete script data dictionary.

    Args:
        script_data: Dict with keys: title, script, hook, tags, description.

    Returns:
        A ValidationResult indicating pass/fail and any errors/warnings.
    """
    result = ValidationResult(passed=True)

    title = script_data.get("title", "")
    script = script_data.get("script", "")
    hook = script_data.get("hook", "")
    tags = script_data.get("tags", [])
    description = script_data.get("description", "")

    _check_title(title, result)
    _check_forbidden_terms(title, "title", result)
    _check_script_length(script, result)
    _check_forbidden_terms(script, "script", result)
    _check_hook(hook, result)
    _check_tags(tags, result)
    _check_description(description, result)

    logger.info("QA validation: %s | errors=%d warnings=%d",
                "PASSED" if result.passed else "FAILED",
                len(result.errors), len(result.warnings))
    return result


def is_valid(script_data: dict[str, Any]) -> bool:
    """Quick boolean check — returns True if script data passes validation.

    Args:
        script_data: The script data dict to validate.

    Returns:
        True if valid, False if any hard errors found.
    """
    return validate_script_data(script_data).passed
