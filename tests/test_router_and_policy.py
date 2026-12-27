"""Pre-implementation tests for Paper 1/2 capacity routing and ModelPolicyGuard."""

from __future__ import annotations

import pytest

from lex_bench.adapters.base import ModelPolicyGuard
from lex_bench.lexicon import ArchitectureClass, RenderTier, RoutingRequest
from lex_bench.router import CapacityRouter


def test_router_defaults_to_26b_single_slot_on_16gb_vram() -> None:
    """Verify router defaults to 26b single slot on 16gb vram."""
    req = RoutingRequest(
        task_id="T1",
        word_count=320,
        ocr_char_count=1400,
        requires_zero_slip_orthography=False,
        requires_open_world_recall=False,
        context_tokens=4096,
        vram_gb_budget=16.0,
    )
    dec = CapacityRouter.route(req)
    assert dec.selected_tier is RenderTier.V2_STEERED
    assert dec.target_arch is ArchitectureClass.SPARSE_MOE_26B_A4B
    assert dec.worker_slots == 1
    assert dec.num_ctx == 8192


def test_router_escalates_degraded_stub_and_print_book_to_31b() -> None:
    """Verify router escalates degraded stub and print book to 31b."""
    stub = RoutingRequest(
        task_id="T2",
        word_count=150,
        ocr_char_count=220,
        requires_zero_slip_orthography=False,
        requires_open_world_recall=False,
        context_tokens=4096,
        vram_gb_budget=24.0,
    )
    assert CapacityRouter.route(stub).target_arch is ArchitectureClass.DENSE_31B
    assert CapacityRouter.route(stub).selected_tier is RenderTier.V3_DENSE_ESCALATION

    book = RoutingRequest(
        task_id="T3",
        word_count=2600,
        ocr_char_count=None,
        requires_zero_slip_orthography=True,
        requires_open_world_recall=False,
        context_tokens=8192,
        vram_gb_budget=64.0,
    )
    assert CapacityRouter.route(book).target_arch is ArchitectureClass.DENSE_31B


def test_router_flags_open_world_recall_to_frontier() -> None:
    """Verify router flags open world recall to frontier."""
    req = RoutingRequest(
        task_id="T4",
        word_count=100,
        ocr_char_count=None,
        requires_zero_slip_orthography=False,
        requires_open_world_recall=True,
        context_tokens=2048,
    )
    assert CapacityRouter.route(req).target_arch is ArchitectureClass.CLOUD_FRONTIER


def test_model_policy_guard_blocks_restricted_defaults() -> None:
    """Verify model policy guard blocks restricted defaults."""
    ModelPolicyGuard.assert_allowed("gemma4:26b")
    ModelPolicyGuard.assert_allowed("gpt-oss:20b")
    ModelPolicyGuard.assert_allowed("phi4-mini:3.8b")
    ModelPolicyGuard.assert_allowed("llama3.2:3b")
    with pytest.raises(ValueError, match="restricted-origin"):
        ModelPolicyGuard.assert_allowed("qwen2.5:7b")
    with pytest.raises(ValueError, match="restricted-origin"):
        ModelPolicyGuard.assert_allowed("deepseek-r1:14b")
    ModelPolicyGuard.assert_allowed("deepseek-r1:14b", allow_override=True)
