"""Unit tests for benchmark tracks, evaluators, RPRI, energy accounting, and statistics.

Verifies TrackPlanner deduplication, Veo/Hybrid/DFT domain gate evaluators,
RecencyPendulumIndex invariance vs recency lock, EnergyEfficiencyCalculator
edge cases, Wilcoxon/McNemar/Bootstrap/Holm statistical tests, and InvarianceMatrix.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import dataclasses
import math

import pytest

from lex_bench.custody import CustodyUnit
from lex_bench.gates import TelemetryDFTEvaluator, TelemetryHybridEvaluator, VeoPlateEvaluator
from lex_bench.invariance import (
    InvarianceMatrix,
    RecencyPendulumIndex,
    SecondOrderMetrics,
)
from lex_bench.lexicon import ArmId, EvalOutcome, GateResult, TrackMode
from lex_bench.stats import StatisticalAudit
from lex_bench.telemetry.base import EnergyEfficiencyCalculator, InstrumentationScope, PowerWindowSummary
from lex_bench.tracks import TrackPlanner


def test_track_planner_deduplicates_anchor_arm_b() -> None:
    """Verify TrackPlanner schedules each track accurately and emits anchor Arm B once.

    Confirms NON_COMPACTED, COMPACTED, and BOTH modes return exact arm tuples
    without duplicating shared anchor Arm B when both tracks run together.
    """
    assert TrackPlanner.plan(TrackMode.NON_COMPACTED) == (ArmId.A, ArmId.B, ArmId.C_NO_COMPACT)
    assert TrackPlanner.plan(TrackMode.COMPACTED) == (ArmId.B, ArmId.D_COMPACT)
    both = TrackPlanner.plan(TrackMode.BOTH)
    assert both == (ArmId.A, ArmId.B, ArmId.C_NO_COMPACT, ArmId.D_COMPACT)
    assert both.count(ArmId.B) == 1


def test_veo_hybrid_and_dft_evaluators() -> None:
    """Verify Veo, Telemetry Hybrid, and Telemetry DFT evaluators enforce domain gates.

    Checks placeholder preservation on raw Veo plates, sign-inversion detection
    (G7) on hybrid telemetry, and salutation/DFT jargon rejection (D2, D5).
    """
    veo_unit = CustodyUnit.build("S1", "W1", {"placeholders": ["{LEAH_DESC}"]})
    veo_ok = VeoPlateEvaluator().evaluate(
        veo_unit,
        ArmId.B,
        "Locked-off 35mm shot with foreground reed, midground {LEAH_DESC}, background wall. 4K, 8s raw plate.",
        {},
    )
    assert all(g.passed for g in veo_ok)

    hyb_unit = CustodyUnit.build(
        "H1",
        "W1",
        {"expected_sign": "import", "reported_net_kw": 2.4},
        expected_events=("spike",),
    )
    hyb_bad = TelemetryHybridEvaluator().evaluate(
        hyb_unit,
        ArmId.B,
        "Solar export surplus of 2.4 kW with spike event. Zero EV load.",
        {},
    )
    g7 = next(g for g in hyb_bad if g.gate_id == "G7_no_math_inversion")
    assert g7.passed is False

    dft_unit = CustodyUnit.build("D1", "W1", {"sunrise_h": 7.5, "sunset_h": 16.5})
    dft_bad = TelemetryDFTEvaluator().evaluate(
        dft_unit,
        ArmId.B,
        "Hello! The 24h DFT SNR peaked at 14 dB with clear phase separation.",
        {},
    )
    assert next(g for g in dft_bad if g.gate_id == "D2_no_salutation").passed is False
    assert next(g for g in dft_bad if g.gate_id == "D5_zero_dft_jargon").passed is False


def test_rpri_order_invariant_vs_recency_lock() -> None:
    """Verify RecencyPendulumIndex separates order-invariant outputs from recency lock.

    Asserts neutral symmetric outputs yield RPRI near 0.0 while outputs that
    verbatim mirror whichever evidence block appeared last yield RPRI > 0.7.
    """
    e0 = "alpha beta gamma delta epsilon zeta"
    e1 = "omega psi chi phi upsilon tau"
    inv = RecencyPendulumIndex.compute(
        ["alpha omega neutral summary", "alpha omega neutral summary"],
        ["alpha omega neutral summary", "alpha omega neutral summary"],
        e0,
        e1,
    )
    assert abs(inv.rpri) < 1e-6

    pend = RecencyPendulumIndex.compute(
        [e1, e1],  # Arm B had E1 last -> copied E1
        [e0, e0],  # Arm C had E0 last -> copied E0
        e0,
        e1,
    )
    assert pend.rpri > 0.7


def test_energy_inf_when_zero_valid_and_ratio() -> None:
    """Verify EnergyEfficiencyCalculator reports infinite J/valid on zero passes and exact ratios.

    Confirms failed diagnostic windows produce infinite joules_per_valid_diagnosis
    rather than dividing by zero, while valid windows compute exact baseline ratios.
    """
    zero_valid = EvalOutcome(
        unit_id="U1",
        arm=ArmId.B,
        track_membership=(TrackMode.COMPACTED,),
        structural_pass=False,
        integrity_pass=False,
        valid_diagnosis=False,
        gates=(GateResult("G7", "integrity", False, "flip"),),
        raw_output="bad",
        word_count=1,
        prompt_tokens=100,
        eval_tokens=10,
        token_count_source="estimated",
        latency_s=1.0,
    )
    pw = PowerWindowSummary(0.0, 1.0, 5.0, 10.0, 12.0, 10.0, 5.0, 4, InstrumentationScope.BOARD, False)
    s0 = EnergyEfficiencyCalculator.summarize([zero_valid], [pw])
    assert math.isinf(s0.joules_per_valid_diagnosis)

    ok_out = dataclasses.replace(
        zero_valid,
        structural_pass=True,
        integrity_pass=True,
        valid_diagnosis=True,
    )
    s1 = EnergyEfficiencyCalculator.summarize([ok_out], [pw], baseline_j_valid=20.0)
    assert s1.compaction_energy_ratio == pytest.approx(0.5)


def test_statistical_audit_and_invariance_matrix() -> None:
    """Verify StatisticalAudit hypothesis tests, second-order metrics, and InvarianceMatrix.

    Tests exact and asymptotic Wilcoxon signed-rank dispatch, exact McNemar p-values,
    deterministic paired bootstrap confidence intervals, Holm-Bonferroni adjustment,
    MATTR-50 and sentence-length IQR metrics, and cross-family INVARIANT verdicts.
    """
    a = [0.0] * 12
    b = [1.0] * 12
    name, p = StatisticalAudit.exact_wilcoxon(a, b)
    assert name == "exact_wilcoxon"
    assert p < 0.001

    name_lg, p_lg = StatisticalAudit.exact_wilcoxon([0.0] * 25, [1.0] * 25)
    assert name_lg == "approx_wilcoxon"
    assert p_lg < 0.001

    assert StatisticalAudit.exact_mcnemar([False] * 10, [True] * 10) == pytest.approx(2.0 / (2**10))
    lo1, hi1 = StatisticalAudit.paired_bootstrap_ci(a, b, seed=42, resamples=1000)
    lo2, hi2 = StatisticalAudit.paired_bootstrap_ci(a, b, seed=42, resamples=1000)
    assert (lo1, hi1) == (lo2, hi2) == (1.0, 1.0)
    assert StatisticalAudit.holm_bonferroni([0.01, 0.04])[0] == pytest.approx(0.02)

    assert SecondOrderMetrics.corpus_mattr_50(["one two three four five"]) == pytest.approx(1.0)
    assert (
        SecondOrderMetrics.sentence_length_iqr(
            ["Short one. Medium length here now. A considerably longer sentence with extra clauses."]
        )
        > 0.0
    )

    def _make_outcome(unit_id: str, ok: bool) -> EvalOutcome:
        """Build a synthetic Arm D compacted EvalOutcome for cross-family invariance tests.

        Args:
            unit_id (str): Unique custody unit identifier for the synthetic trial.
            ok (bool): Pass flag applied uniformly across structural, integrity, and valid fields.

        Returns:
            EvalOutcome: Immutable evaluation outcome configured for TrackMode.COMPACTED.
        """
        return EvalOutcome(
            unit_id,
            ArmId.D_COMPACT,
            (TrackMode.COMPACTED,),
            ok,
            ok,
            ok,
            (),
            "x",
            1,
            10,
            10,
            "estimated",
            0.1,
        )

    rep = InvarianceMatrix.evaluate(
        TrackMode.COMPACTED,
        {"m1": [_make_outcome("U1", True), _make_outcome("U2", True)], "m2": [_make_outcome("U1", True), _make_outcome("U2", True)]},
        partition="cross_family",
    )
    assert rep.non_regression_agreement == pytest.approx(1.0)
    assert rep.verdict.value == "INVARIANT"
