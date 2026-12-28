"""Unit tests for Paper 1/2 CapacityRouter tiers and ModelPolicyGuard enforcement.

Validates default Sparse MoE 26B routing on 16 GB VRAM budgets, V3 Dense 31B
escalation for degraded OCR stubs and zero-slip orthography workloads, cloud
frontier routing for open-world recall, and restricted-origin model blocking.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import pytest

from lex_bench.adapters.base import ModelPolicyGuard
from lex_bench.lexicon import ArchitectureClass, RenderTier, RoutingRequest
from lex_bench.router import CapacityRouter


def test_router_defaults_to_26b_single_slot_on_16gb_vram() -> None:
    """Verify CapacityRouter routes standard 16 GB VRAM requests to single-slot 26B MoE.

    Confirms a moderate-length OCR request without zero-slip orthography or
    open-world recall selects V2_STEERED, SPARSE_MOE_26B_A4B, 1 worker slot,
    and an 8192-token context window.
    """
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
    """Verify CapacityRouter escalates degraded OCR stubs and long zero-slip books to 31B.

    Checks that both low-character OCR stubs and long-form zero-slip orthography
    requests escalate to DENSE_31B under the V3_DENSE_ESCALATION render tier.
    """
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
    """Verify CapacityRouter routes requests requiring open-world recall to CLOUD_FRONTIER.

    Confirms setting requires_open_world_recall=True bypasses local weight tiers
    and selects ArchitectureClass.CLOUD_FRONTIER.
    """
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
    """Verify ModelPolicyGuard admits approved open weights and rejects restricted defaults.

    Confirms Western/US open-weight model identifiers pass validation, restricted
    families raise ValueError by default, and explicit allow_override=True unlocks
    controlled opt-in evaluation.
    """
    ModelPolicyGuard.assert_allowed("gemma4:26b")
    ModelPolicyGuard.assert_allowed("gpt-oss:20b")
    ModelPolicyGuard.assert_allowed("phi4-mini:3.8b")
    ModelPolicyGuard.assert_allowed("llama3.2:3b")
    with pytest.raises(ValueError, match="restricted-origin"):
        ModelPolicyGuard.assert_allowed("qwen2.5:7b")
    with pytest.raises(ValueError, match="restricted-origin"):
        ModelPolicyGuard.assert_allowed("deepseek-r1:14b")
    ModelPolicyGuard.assert_allowed("deepseek-r1:14b", allow_override=True)
