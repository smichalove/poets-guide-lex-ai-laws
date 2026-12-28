"""Paper 1 & 2 immutable data structures for lexical steering and anchor auditing.

Defines canonical enumerations for model architecture classes, render tiers,
Three-Pillar anchor kinds, benchmark tracks, experimental arms, and invariance
verdicts, alongside frozen dataclasses for routing, two-layer prompt composition,
third-order de-crutching, gate scoring, RPRI, and statistical comparisons.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

if sys.version_info >= (3, 11):
    from enum import StrEnum
else:
    from enum import Enum

    class StrEnum(str, Enum):
        """Compatibility backport of ``enum.StrEnum`` for Python 3.10 runtimes."""


class ArchitectureClass(StrEnum):
    """Hardware- and parameter-scale architecture tiers used for routing and invariance splits."""

    DENSE_LT_5B = "dense_lt_5b"
    DENSE_MID = "dense_mid"
    DENSE_31B = "dense_31b"
    SPARSE_MOE_26B_A4B = "sparse_moe_26b_a4b"
    SPARSE_MOE_20B_CLASS = "sparse_moe_20b_class"
    CLOUD_FRONTIER = "cloud_frontier"


class RenderTier(StrEnum):
    """Escalation tiers governing baseline, steered, and dense prompt rendering paths."""

    V1_BASE = "V1_BASE"
    V2_STEERED = "V2_STEERED"
    V3_DENSE_ESCALATION = "V3_DENSE_ESCALATION"


class PillarKind(StrEnum):
    """Three-Pillar lexical anchor categories audited within the Token 1-30 opening window."""

    ACTION_VERB = "action_verb"
    TECHNICAL_ADJ = "technical_adj"
    STRUCTURAL_MOD = "structural_mod"


class TrackMode(StrEnum):
    """Benchmark track partitioning separating non-compacted and compacted prompt studies."""

    NON_COMPACTED = "non-compacted"
    COMPACTED = "compacted"
    BOTH = "both"


class ArmId(StrEnum):
    """Experimental prompt-engineering arms evaluated across benchmark trials."""

    A = "A"
    B = "B"
    C_NO_COMPACT = "C_NoCompact"
    D_COMPACT = "D_Compact"


class InvarianceVerdict(StrEnum):
    """Cross-silicon and cross-family invariance classification thresholds."""

    INVARIANT = "INVARIANT"
    PARTIAL_DRIFT = "PARTIAL_DRIFT"
    ARCH_DEPENDENT = "ARCH_DEPENDENT"


@dataclass(frozen=True, slots=True)
class LexicalPillarProfile:
    """Three-pillar domain anchor dictionary for a single operational register."""

    domain_register: str
    action_verbs: tuple[str, ...]
    technical_adjectives: tuple[str, ...]
    structural_modifiers: tuple[str, ...]
    banned_openers: tuple[str, ...]
    front_load_window_tokens: int = 30


@dataclass(frozen=True, slots=True)
class AnchorAuditReport:
    """Audit result for Token 1-30 anchor density, banned openers, and KV headroom."""

    token_count: int
    word_count: int
    front_load_hits: dict[PillarKind, int]
    front_load_density: float
    banned_openers_found: tuple[str, ...]
    kv_headroom_ratio: float
    kv_headroom_pass: bool
    passes_single_tuple_law: bool


@dataclass(frozen=True, slots=True)
class RoutingRequest:
    """Input specification for Sparse MoE vs Dense vs Frontier capacity routing."""

    task_id: str
    word_count: int
    ocr_char_count: int | None
    requires_zero_slip_orthography: bool
    requires_open_world_recall: bool
    context_tokens: int
    vram_gb_budget: float | None = None


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    """Deterministic routing assignment respecting 16 GB VRAM single-slot and capacity ceilings."""

    selected_tier: RenderTier
    target_arch: ArchitectureClass
    model_tag: str
    num_ctx: int
    worker_slots: int
    reason_code: str
    parametric_ceiling_note: str


@dataclass(frozen=True, slots=True)
class CoupledSyntagmaticSpan:
    """Adjacency-preserving poetic or technical span locked against POS bag splitting."""

    span_id: str
    corpus: str
    work_title: str
    verbatim_coupled_span: str
    prosodic_cadence: str
    literary_role: str
    span_sha256: str
    pmi_locked: bool = True


@dataclass(frozen=True, slots=True)
class Layer1HygieneSpec:
    """Immutable Layer-1 global mechanical hygiene prompt specification (external .txt only)."""

    domain_register: str
    prompt_path: Path
    prompt_sha256: str
    word_count: int
    forbidden_global_operators: tuple[str, ...]
    invariant_rules: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Layer2IntentPayload:
    """Per-beat or per-chapter Layer-2 intent payload isolated from global hygiene."""

    unit_id: str
    beat_or_chapter_header: str
    tempo_class: str
    polarity_directive: str
    coupled_spans: tuple[CoupledSyntagmaticSpan, ...]
    verbatim_anchors: tuple[str, ...]
    source_payload: str
    stripped_foreign_columns: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ComposedPrompt:
    """Compiled two-layer prompt pair with content digests and optional compaction ratio."""

    system_text: str
    user_text: str
    system_sha256: str
    user_sha256: str
    system_word_count: int
    compaction_ratio_vs_baseline: float | None = None


@dataclass(frozen=True, slots=True)
class DeCrutchRule:
    """Cross-unit repetition cap for stateless parallel assembly."""

    token_or_regex: str
    max_corpus_occurrences: int
    exempt_unit_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DeCrutchReport:
    """Result of third-order cross-unit repetition and register-echo audit."""

    total_units: int
    cap_violations: dict[str, tuple[str, ...]]
    cross_register_echoes: dict[str, int]
    passes: bool


@dataclass(frozen=True, slots=True)
class GateResult:
    """Single deterministic structural or integrity evaluation gate outcome."""

    gate_id: str
    category: Literal["structural", "integrity"]
    passed: bool
    detail: str
    measured_value: float | str | None = None


@dataclass(frozen=True, slots=True)
class EvalOutcome:
    """Complete deterministic scoring record for one (unit, arm) trial."""

    unit_id: str
    arm: ArmId
    track_membership: tuple[TrackMode, ...]
    structural_pass: bool
    integrity_pass: bool
    valid_diagnosis: bool
    gates: tuple[GateResult, ...]
    raw_output: str
    word_count: int
    prompt_tokens: int
    eval_tokens: int
    token_count_source: Literal["api_exact", "estimated"]
    latency_s: float


@dataclass(frozen=True, slots=True)
class RPRIResult:
    """Recency-Pendulum Resistance Index summary for Arm B vs Arm C_NoCompact."""

    rpri: float
    mean_attract_b: float
    mean_attract_c: float
    mode_lock_flip_rate: float
    passthrough_swing: float


@dataclass(frozen=True, slots=True)
class StatisticalComparison:
    """Paired non-parametric significance test and PCG64 bootstrap confidence interval."""

    metric_name: str
    n_pairs: int
    test_name: Literal["exact_wilcoxon", "approx_wilcoxon", "exact_mcnemar"]
    p_value: float
    holm_adjusted_p: float | None
    mean_delta: float
    bootstrap_ci_low: float
    bootstrap_ci_high: float
    seed: int = 42
    resamples: int = 5000


@dataclass(frozen=True, slots=True)
class InvarianceReport:
    """Track-partitioned cross-silicon or cross-family invariance audit."""

    track: TrackMode
    partition: Literal["cross_silicon", "cross_family"]
    non_regression_agreement: float
    three_way_direction_agreement: float
    cohens_kappa: float
    integrity_flip_conflicts: int
    rpri_spread: float | None
    compaction_energy_ratio_spread: float | None
    verdict: InvarianceVerdict
