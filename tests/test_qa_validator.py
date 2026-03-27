"""Tests for src/qa_validator.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import pytest

from src.qa_validator import (
    ValidationResult,
    is_valid,
    validate_script_data,
)

_GOOD_SCRIPT = {
    "title": "Why China Is Going Viral Over This Incredible Street Performer",
    "script": (
        "Stop scrolling. This Chinese street performer just made 40 million people "
        "stop and watch. Here is what is happening: in the middle of a busy Beijing "
        "market, this elderly martial arts master began a demonstration that nobody "
        "expected. The crowd went silent. Then they erupted. This is why this video "
        "has been shared across Douyin and Bilibili in the past 24 hours. "
        "The cultural context here matters. In China, elderly masters who have "
        "dedicated their lives to a single discipline are deeply respected. "
        "Subscribe and hit the bell to see more incredible viral content from China."
    ),
    "hook": "Stop scrolling — this Chinese street performer just broke the internet.",
    "tags": [
        "china", "chinese", "viral", "street performer", "kung fu",
        "china viral", "douyin", "bilibili", "amazing china", "chinese culture",
        "incredible", "shorts", "viral video", "china trending", "chinese talent",
    ],
    "description": (
        "We break down why this Chinese street performer went viral on Douyin and Bilibili. "
        "Subscribe for daily viral Chinese content explained in English."
    ),
}

_BAD_SCRIPT_FORBIDDEN = {
    **_GOOD_SCRIPT,
    "script": "This is china propaganda video that is fake news about Chinese people.",
}

_BAD_SCRIPT_TOO_SHORT = {
    **_GOOD_SCRIPT,
    "script": "This is too short.",
}

_BAD_SCRIPT_NO_TITLE = {
    **_GOOD_SCRIPT,
    "title": "",
}

_BAD_SCRIPT_FEW_TAGS = {
    **_GOOD_SCRIPT,
    "tags": ["china", "viral"],
}


class TestValidationResult:
    def test_defaults_to_passed(self):
        result = ValidationResult(passed=True)
        assert result.passed is True
        assert result.errors == []
        assert result.warnings == []

    def test_add_error_sets_failed(self):
        result = ValidationResult(passed=True)
        result.add_error("Something wrong")
        assert result.passed is False
        assert len(result.errors) == 1

    def test_add_warning_does_not_fail(self):
        result = ValidationResult(passed=True)
        result.add_warning("Minor concern")
        assert result.passed is True
        assert len(result.warnings) == 1

    def test_format_report_includes_status(self):
        result = ValidationResult(passed=True)
        report = result.format_report()
        assert "PASSED" in report


class TestValidateScriptData:
    def test_good_script_passes(self):
        result = validate_script_data(_GOOD_SCRIPT)
        assert result.passed is True

    def test_forbidden_term_fails(self):
        result = validate_script_data(_BAD_SCRIPT_FORBIDDEN)
        assert result.passed is False

    def test_short_script_fails(self):
        result = validate_script_data(_BAD_SCRIPT_TOO_SHORT)
        assert result.passed is False

    def test_empty_title_fails(self):
        result = validate_script_data(_BAD_SCRIPT_NO_TITLE)
        assert result.passed is False

    def test_few_tags_fails(self):
        result = validate_script_data(_BAD_SCRIPT_FEW_TAGS)
        assert result.passed is False

    def test_returns_validation_result(self):
        result = validate_script_data(_GOOD_SCRIPT)
        assert isinstance(result, ValidationResult)

    def test_missing_script_key(self):
        data = {"title": "Test", "tags": ["china"] * 15}
        result = validate_script_data(data)
        # Should fail on script length
        assert result.passed is False


class TestIsValid:
    def test_good_script_is_valid(self):
        assert is_valid(_GOOD_SCRIPT) is True

    def test_forbidden_script_is_invalid(self):
        assert is_valid(_BAD_SCRIPT_FORBIDDEN) is False

    def test_short_script_is_invalid(self):
        assert is_valid(_BAD_SCRIPT_TOO_SHORT) is False
