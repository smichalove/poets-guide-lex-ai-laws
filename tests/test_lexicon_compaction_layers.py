"""Unit tests for Paper 1 and Paper 2 lexical auditing, compaction, two-layer composition, and de-crutching.

Covers Token 1-30 front-load pillar audits, KV headroom gating, SingleTupleCompactor
word budgets and deltas, TwoLayerComposer foreign-column stripping and verbatim span
preservation, and ThirdOrderDeCrutcher corpus caps and cross-register echo checks.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from lex_bench.compactor import SingleTupleCompactor
from lex_bench.decrutch import ThirdOrderDeCrutcher
from lex_bench.layers import TwoLayerComposer
from lex_bench.lexical_auditor import LexicalAuditor
from lex_bench.lexicon import (
    CoupledSyntagmaticSpan,
    DeCrutchRule,
    Layer2IntentPayload,
    LexicalPillarProfile,
    PillarKind,
)

BENCH_ROOT = Path(__file__).resolve().parents[1]
VEO_L1 = BENCH_ROOT / "prompts" / "veo_layer1_compact.txt"
PROSE_L1 = BENCH_ROOT / "prompts" / "prose_layer1_hygiene.txt"
PROSE_L2 = BENCH_ROOT / "prompts" / "prose_layer2_user.txt"


def test_lexical_auditor_front_load_and_kv_headroom() -> None:
    """Verify LexicalAuditor enforces Token 1-30 pillar front-loading and KV headroom.

    Audits both the compact Veo Layer-1 system prompt (expected to pass Single-Tuple
    Law with adequate KV headroom) and a boilerplate conversational opener under a
    tight context window (expected to fail both banned-opener and headroom gates).
    """
    profile = LexicalPillarProfile(
        domain_register="cinematography",
        action_verbs=("choreograph", "block", "expand"),
        technical_adjectives=("ungraded", "linear", "continuous"),
        structural_modifiers=("verbatim", "explicit", "anchored"),
        banned_openers=("you are an expert", "please carefully"),
    )
    good_text = VEO_L1.read_text(encoding="utf-8")
    rep = LexicalAuditor.audit_prompt(good_text, profile, num_ctx=8192, attachment_tokens=512)
    assert rep.front_load_hits[PillarKind.ACTION_VERB] >= 2
    assert rep.kv_headroom_pass is True
    assert rep.passes_single_tuple_law is True

    bad_text = "You are an expert assistant. Please carefully summarize this."
    bad_rep = LexicalAuditor.audit_prompt(bad_text, profile, num_ctx=64, attachment_tokens=40)
    assert "you are an expert" in bad_rep.banned_openers_found
    assert bad_rep.kv_headroom_pass is False
    assert bad_rep.passes_single_tuple_law is False


def test_single_tuple_compactor_word_budget_and_delta() -> None:
    """Verify SingleTupleCompactor enforces Layer-1 word budgets and calculates compaction deltas.

    Checks the canonical Veo Layer-1 prompt stays within its 450-word budget and
    confirms a 100-to-58 word reduction reports an exact -42.0% word_delta_pct.
    """
    spec = TwoLayerComposer.load_layer1(
        VEO_L1,
        domain_register="cinematography",
        forbidden_global_operators=("35mm lateral dolly", "whip pan mandatory"),
    )
    assert SingleTupleCompactor.validate_compaction(spec, max_words=450).word_count <= 450
    delta = SingleTupleCompactor.compute_compaction_delta(
        " ".join(["word"] * 100),
        " ".join(["word"] * 58),
    )
    assert delta["word_delta_pct"] == pytest.approx(-42.0)


def test_two_layer_composer_rejects_global_operator_and_preserves_span() -> None:
    """Verify TwoLayerComposer blocks forbidden global operators and preserves verbatim spans.

    Confirms Layer-1 loading fails when a forbidden operator appears, verifies
    foreign-column stripping removes non-allowlisted fields, and checks composed
    Layer-2 prompts retain coupled syntagmatic spans verbatim with a 64-hex digest.
    """
    with pytest.raises(ValueError, match="forbidden global operator"):
        TwoLayerComposer.load_layer1(
            PROSE_L1,
            domain_register="literary_prose",
            forbidden_global_operators=("staccato",),
        )

    spec = TwoLayerComposer.load_layer1(
        PROSE_L1,
        domain_register="literary_prose",
        forbidden_global_operators=("mandatory 3-plane lateral dolly",),
    )
    cleaned, stripped = TwoLayerComposer.strip_foreign_columns(
        {"chapter": "Ch1", "Veo Layer-2 Vector": "bad_leak", "text": "Rain fell."},
        allowlist=frozenset({"chapter", "text"}),
    )
    assert "Veo Layer-2 Vector" in stripped
    assert "Veo Layer-2 Vector" not in cleaned

    span_text = "So many people buyin' my time / Seems like such a fine fine line"
    span = CoupledSyntagmaticSpan(
        span_id="LYR:T01:S01",
        corpus="synthetic",
        work_title="Sample",
        verbatim_coupled_span=span_text,
        prosodic_cadence="ANAPHORA",
        literary_role="threshold",
        span_sha256="abc123",
    )
    payload = Layer2IntentPayload(
        unit_id="CH01",
        beat_or_chapter_header="Chapter 1 — Rain",
        tempo_class="UNDULATING_MEDITATIVE",
        polarity_directive="Restrained observer",
        coupled_spans=(span,),
        verbatim_anchors=("$100",),
        source_payload="Rain fell across the cedar deck.",
        stripped_foreign_columns=stripped,
    )
    composed = TwoLayerComposer.compose(spec, payload, PROSE_L2)
    assert span_text in composed.user_text
    assert len(composed.system_sha256) == 64


def test_third_order_decrutcher_caps_and_medical_echoes() -> None:
    """Verify ThirdOrderDeCrutcher flags corpus repetition caps and non-exempt register echoes.

    Checks that exceeding the max_corpus_occurrences cap on 'amber' fails the audit
    and that clinical terminology is flagged in non-exempt chapters while skipped in
    exempt chapter ch5.
    """
    units = {
        "ch1": "amber hum amber oak amber rain clinical glass",
        "ch2": "cold cedar and sea wind",
        "ch5": "sterile exam room",
    }
    rules = [DeCrutchRule(token_or_regex=r"\bamber\b", max_corpus_occurrences=2)]

    rep = ThirdOrderDeCrutcher.audit_corpus(
        units,
        rules,
        echo_regex=re.compile(r"\b(?:clinical|surgical|sterile)\b", re.IGNORECASE),
        exempt_echo_units=frozenset({"ch5"}),
    )
    assert rep.passes is False
    assert r"\bamber\b" in rep.cap_violations
    assert rep.cross_register_echoes == {"ch1": 1}
