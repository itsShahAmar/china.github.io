"""Tests for src/cta_engine.py — Chinese Viral Videos Factory."""

from __future__ import annotations

import pytest

from src.cta_engine import (
    CTAContext,
    CTAStrategy,
    CTAType,
    InjectedScript,
    generate_ab_variants,
    generate_hook,
    get_ending_card_text,
    get_subscribe_prompt_for_caption,
    inject_cta_into_script,
    select_cta_strategy,
)


SAMPLE_TOPIC = "Chinese viral video street performer"
SAMPLE_SCRIPT = (
    "This Chinese street performer just broke the internet. "
    "Here is what happened and why 40 million people watched it."
)


class TestCTAContext:
    def test_creates_with_defaults(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC)
        assert ctx.topic == SAMPLE_TOPIC
        assert ctx.category == "informative"
        assert ctx.ab_variant == "A"

    def test_custom_category(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, category="funny")
        assert ctx.category == "funny"


class TestGenerateHook:
    def test_returns_string(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC)
        hook = generate_hook(ctx)
        assert isinstance(hook, str)
        assert len(hook) > 10

    def test_hook_non_empty_for_entertainment(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, category="entertainment")
        hook = generate_hook(ctx)
        assert hook


class TestSelectCTAStrategy:
    def test_minimal_for_very_short_video(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=15.0)
        strategy = select_cta_strategy(ctx)
        assert strategy == CTAStrategy.MINIMAL

    def test_sandwich_for_medium_video(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=30.0)
        strategy = select_cta_strategy(ctx)
        assert strategy in (CTAStrategy.SANDWICH, CTAStrategy.TRIPLE, CTAStrategy.MINIMAL)

    def test_returns_valid_strategy(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=45.0)
        strategy = select_cta_strategy(ctx)
        assert isinstance(strategy, CTAStrategy)


class TestInjectCTAIntoScript:
    def test_returns_injected_script(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=45.0)
        result = inject_cta_into_script(SAMPLE_SCRIPT, ctx)
        assert isinstance(result, InjectedScript)

    def test_injected_script_longer(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=45.0)
        result = inject_cta_into_script(SAMPLE_SCRIPT, ctx)
        assert len(result.injected_script) >= len(SAMPLE_SCRIPT)

    def test_original_script_preserved(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC)
        result = inject_cta_into_script(SAMPLE_SCRIPT, ctx)
        assert result.original_script == SAMPLE_SCRIPT

    def test_hook_present(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=45.0)
        result = inject_cta_into_script(SAMPLE_SCRIPT, ctx)
        assert isinstance(result.hook, str)
        assert len(result.hook) > 0

    def test_strategy_recorded(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC, video_duration=45.0)
        result = inject_cta_into_script(SAMPLE_SCRIPT, ctx)
        assert isinstance(result.strategy, CTAStrategy)


class TestGenerateABVariants:
    def test_returns_two_variants(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC)
        variants = generate_ab_variants(SAMPLE_SCRIPT, ctx)
        assert len(variants) == 2

    def test_variants_have_different_ab_labels(self):
        ctx = CTAContext(topic=SAMPLE_TOPIC)
        variants = generate_ab_variants(SAMPLE_SCRIPT, ctx)
        ab_labels = {v.ab_variant for v in variants}
        assert "A" in ab_labels
        assert "B" in ab_labels


class TestEndingCard:
    def test_get_ending_card_text_returns_string(self):
        text = get_ending_card_text()
        assert isinstance(text, str)
        assert len(text) > 5

    def test_ending_card_mentions_china_or_subscribe(self):
        # Run a few times to check
        found = False
        for _ in range(10):
            text = get_ending_card_text().lower()
            if "china" in text or "subscribe" in text or "viral" in text:
                found = True
                break
        assert found


class TestSubscribePrompt:
    def test_returns_string(self):
        prompt = get_subscribe_prompt_for_caption()
        assert isinstance(prompt, str)
        assert len(prompt) > 3
