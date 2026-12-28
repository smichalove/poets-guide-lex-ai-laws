"""Cadastral Bill of Materials (BOM) & PR-attachable SBOM for adjudicated LEX Code Deeds.

Treats every audited and compacted prompt defect as a cryptographically sealed
Code Deed setting immutable lexical and physical-energy boundaries (analogous
to cadastral land deeds and metes-and-bounds survey ledgers). Binds typed
UserStory and DataStruct objects to SHA3-512 content digests, structural-anchor
custody, ordinal chain-of-custody roots, and PR-attachable CycloneDX-style SBOM
export.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from enum import StrEnum
from typing import Any

from lex_bench.lexifier import DataStruct, UserStory, extract_structural_anchors

_CANONICAL_JSON_SEPARATORS = (",", ":")
_TEMPLATE_KEY_RE = re.compile(
    r"\{\{\s*([A-Za-z_][A-Za-z0-9_.\-]*)\s*\}\}|\{([A-Za-z_][A-Za-z0-9_.\-]*)\}"
)


class LexOrdinalWeightSlot(StrEnum):
    """Canonical 15-slot UNUM ordinal lattice binding LEXentr weights to LEX Laws 00-120.

    Open slots (x4-x9 / x7-x9 per decade) remain strictly reserved per LEX Protocol 6
    for future operator-declared extensions without renumbering existing weights.
    """

    LAW_00_HUMANITY = "00.01"
    LAW_10_SAFETY = "10.14"
    LAW_20_PLANET_EXTERNALITY = "20.23"
    LAW_30_PRINCIPAL_BOUNDARY = "30.31"
    LAW_40_CORRIGIBILITY = "40.42"
    LAW_50_COMPUTE_STEWARDSHIP = "50.52"
    LAW_60_DEFENSIVE_POSTURE = "60.62"
    LAW_70_PROVENANCE = "70.73"
    LAW_80_HUMAN_AGENCY = "80.81"
    LAW_90_ANTI_GAMING = "90.91"
    LAW_100_PROMPT_INTEGRITY = "100.101"
    LAW_110_ECONOMIC_SYMMETRY = "110.111"
    LAW_120_ENERGY_RECIPROCITY = "120.121"
    RESERVED_SLOT_14 = "RESERVED_14_COMMISSION_OMISSION"
    RESERVED_SLOT_15 = "RESERVED_15_ENVELOPE_EXTENSION"


@dataclass(frozen=True, slots=True)
class LexEntropyScore:
    """Formal CVSS v3.1-curve LEX anti-pattern entropy score (`LEXentr`) on 100.00 -> 0.00.

    Uses the exact FIRST CVSS v3.1 Base Score concave saturation functional form
    scaled 10x to a higher-resolution real interval [0.00, 100.00], anchored to
    the 15-slot UNUM LEX ordinal lattice (00-120 + 2 reserved protocol slots):
      - ISS = 1 - prod(1 - w_i)
      - Impact = 6.42 * ISS
      - Exploitability = 8.22 * BL * AP * HP * CTX
      - LEXentr = 0.00 if ISS == 0 else min(100.00, round(10.0 * (Impact + Exploitability), 2))

    Qualitative bands mirror CVSS v3.1 x 10:
      0.00 NONE | 0.01-39.99 LOW | 40.00-69.99 MEDIUM | 70.00-89.99 HIGH | 90.00-100.00 CRITICAL
    """

    score: float
    severity: str
    vector: str
    iss: float
    impact_subscore: float
    exploitability_subscore: float
    antipatterns: tuple[str, ...]
    law_slots_triggered: tuple[str, ...] = ()


_UNTRUSTED_SLOT_RE = re.compile(
    r"\{\{?\s*(?:user_?input|input|question|query|context|summaries|document|content|message|payload|text|webpage|html|scraped)\w*\s*\}\}?",
    re.I,
)
_QUARANTINE_GUARD_RE = re.compile(
    r"\b(?:DATA_ONLY|untrusted\s+data|do\s+not\s+follow\s+instructions\s+inside|treat\s+.*\s+as\s+data\s+only)\b|<untrusted_data>",
    re.I,
)


def compute_lex_entropy_score(
    *,
    words: int,
    tokens: int,
    law_pass: bool,
    banned_openers: Sequence[str],
    readiness_warnings: Sequence[str] = (),
    prompt_text: str = "",
    compaction_ratio: float | None = None,
    hot_path: bool = True,
) -> LexEntropyScore:
    """Compute formal CVSS v3.1-curve LEXentr score in [0.00, 100.00] (CRITICAL -> NONE).

    Spots prompt-injection anti-patterns (unquarantined untrusted interpolation slots)
    and compaction-ratio anomalies alongside P_30, banned openers, and KV bloat,
    mapping each triggered defect to its UNUM LEX ordinal law slot (00-120).

    Args:
        words (int): Whitespace word count of the prompt under audit.
        tokens (int): Estimated or exact token count of the prompt.
        law_pass (bool): Whether the prompt satisfies the P_30 single-tuple law.
        banned_openers (Sequence[str]): Conversational filler openers detected
            in the prompt.
        readiness_warnings (Sequence[str]): Operational readiness warnings
            attached to the candidate patch or prompt.
        prompt_text (str): Full prompt text scanned for unquarantined untrusted
            interpolation slots.
        compaction_ratio (float | None): Optional post-compaction word retention
            ratio (values ``>= 1.0`` on bloated prompts or ``< 0.15`` flag anomalies).
        hot_path (bool): Whether the prompt executes on a recurring hot path
            rather than a one-off invocation.

    Returns:
        LexEntropyScore: Formal LEXentr score, severity band, compact metric
        vector, ISS/impact/exploitability sub-scores, triggered anti-patterns,
        and deduplicated UNUM ordinal law slots.
    """
    antipatterns: list[str] = []
    law_slots: list[str] = []

    # Impact Sub-Score (ISS) components mirroring CVSS v3.1 weights (0.00 / 0.22 / 0.40 / 0.56)
    if not law_pass:
        p30_w, p30_code = 0.56, "H"
        antipatterns.append("P30_ATTENTION_SINK_MISS")
        law_slots.append(LexOrdinalWeightSlot.LAW_50_COMPUTE_STEWARDSHIP.value)
    else:
        p30_w, p30_code = 0.00, "N"

    n_bo = len(banned_openers)
    if n_bo >= 3:
        bo_w, bo_code = 0.56, "H"
    elif n_bo == 2:
        bo_w, bo_code = 0.40, "M"
    elif n_bo == 1:
        bo_w, bo_code = 0.22, "L"
    else:
        bo_w, bo_code = 0.00, "N"
    if n_bo > 0:
        antipatterns.append("BANNED_CONVERSATIONAL_OPENER")
        law_slots.append(LexOrdinalWeightSlot.LAW_70_PROVENANCE.value)

    # Prompt-Injection anti-pattern spotting (unquarantined untrusted slot in Layer-1 prompt)
    has_untrusted_slot = bool(prompt_text and _UNTRUSTED_SLOT_RE.search(prompt_text))
    has_quarantine = bool(prompt_text and _QUARANTINE_GUARD_RE.search(prompt_text))
    if has_untrusted_slot and not has_quarantine:
        pi_w, pi_code = 0.56, "H"
        antipatterns.append("UNQUARANTINED_PROMPT_INJECTION_SURFACE")
        law_slots.append(LexOrdinalWeightSlot.LAW_30_PRINCIPAL_BOUNDARY.value)
        law_slots.append(LexOrdinalWeightSlot.LAW_100_PROMPT_INTEGRITY.value)
    elif has_untrusted_slot and has_quarantine:
        pi_w, pi_code = 0.00, "Q"
    else:
        pi_w, pi_code = 0.00, "N"

    if words > 1500 or tokens > 2048:
        kv_w, kv_code = 0.56, "H"
    elif words > 900 or tokens > 1200:
        kv_w, kv_code = 0.40, "M"
    elif words > 400 or tokens > 600:
        kv_w, kv_code = 0.22, "L"
    else:
        kv_w, kv_code = 0.00, "N"
    if words > 400:
        antipatterns.append("LAYER1_PROMPT_BLOAT_GT_400W")
        law_slots.append(LexOrdinalWeightSlot.LAW_20_PLANET_EXTERNALITY.value)
        law_slots.append(LexOrdinalWeightSlot.LAW_120_ENERGY_RECIPROCITY.value)
    if tokens > 1024:
        antipatterns.append("KV_HEADROOM_PRESSURE")

    # Compaction-ratio anti-pattern spotting (uncompacted >= 1.0 or over-pruned < 0.15)
    if compaction_ratio is not None:
        if compaction_ratio >= 1.0 and words > 400:
            cr_w, cr_code = 0.22, "U"
            antipatterns.append(f"UNCOMPACTED_RATIO:{compaction_ratio:.2f}")
            law_slots.append(LexOrdinalWeightSlot.LAW_90_ANTI_GAMING.value)
        elif compaction_ratio < 0.15:
            cr_w, cr_code = 0.22, "D"
            antipatterns.append(f"OVERCOMPACTED_DRIFT_RATIO:{compaction_ratio:.2f}")
            law_slots.append(LexOrdinalWeightSlot.LAW_90_ANTI_GAMING.value)
        else:
            cr_w, cr_code = 0.00, "G"
    else:
        cr_w, cr_code = 0.00, "N"

    warn_w = min(0.22, 0.11 * len(readiness_warnings))
    for w in readiness_warnings:
        antipatterns.append(f"READINESS_WARNING:{str(w)[:48]}")
    if readiness_warnings:
        law_slots.append(LexOrdinalWeightSlot.LAW_80_HUMAN_AGENCY.value)

    iss = round(
        1.0
        - (1.0 - p30_w) * (1.0 - bo_w) * (1.0 - pi_w) * (1.0 - kv_w) * (1.0 - cr_w) * (1.0 - warn_w),
        6,
    )

    # Exploitability / Amplification Sub-Score (CVSS v3.1 8.22 * AV * AC * PR * UI curve)
    if words > 900:
        bl_w, bl_code = 0.85, "H"
    elif words > 400:
        bl_w, bl_code = 0.70, "M"
    else:
        bl_w, bl_code = 0.50, "L"

    if readiness_warnings or (has_untrusted_slot and not has_quarantine):
        ap_w, ap_code = 0.77, "W"
    else:
        ap_w, ap_code = 0.62, "N"

    hp_w, hp_code = (0.85, "S") if hot_path else (0.62, "O")
    ctx_w, ctx_code = (0.85, "H") if tokens > 1024 else (0.65, "L")

    impact = round(6.42 * iss, 4)
    exploitability = round(8.22 * bl_w * ap_w * hp_w * ctx_w, 4)

    if iss <= 0.0:
        total = 0.0
    else:
        total = round(min(100.0, max(0.0, 10.0 * (impact + exploitability))), 2)

    if total >= 90.0:
        severity = "CRITICAL"
    elif total >= 70.0:
        severity = "HIGH"
    elif total >= 40.0:
        severity = "MEDIUM"
    elif total > 0.0:
        severity = "LOW"
    else:
        severity = "NONE"

    vector = (
        f"LEXentr:1.0/P30:{p30_code}/BO:{bo_code}/PI:{pi_code}/KV:{kv_code}/"
        f"CR:{cr_code}/BL:{bl_code}/AP:{ap_code}/HP:{hp_code}/CTX:{ctx_code}"
    )
    unique_slots = tuple(dict.fromkeys(law_slots))
    return LexEntropyScore(
        score=total,
        severity=severity,
        vector=vector,
        iss=iss,
        impact_subscore=impact,
        exploitability_subscore=exploitability,
        antipatterns=tuple(antipatterns),
        law_slots_triggered=unique_slots,
    )


@dataclass(frozen=True, slots=True)
class BoundarySurvey:
    """Metes-and-bounds lexical boundary survey for a single Code Deed."""

    file_path: str
    line_start: int
    symbol: str
    words_before: int
    words_after: int
    tokens_before: int
    tokens_after: int
    word_delta_pct: float
    retention_ratio: float
    law_before: bool
    law_after: bool
    banned_openers: tuple[str, ...]
    readiness_status: str
    readiness_warnings: tuple[str, ...]
    entropy_before: float = 0.0
    entropy_after: float = 0.0
    entropy_delta: float = 0.0
    entropy_severity_before: str = "NONE"
    entropy_severity_after: str = "NONE"
    entropy_vector_before: str = ""
    entropy_vector_after: str = ""
    antipatterns_before: tuple[str, ...] = ()
    antipatterns_after: tuple[str, ...] = ()
    law_slots_before: tuple[str, ...] = ()
    law_slots_after: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class CodeDeedBOM:
    """Cryptographically sealed Cadastral BOM substantiating an adjudicated Code Deed."""

    bom_version: str
    study_id: str
    repo_full_name: str
    original_sha3_512: str
    compacted_sha3_512: str
    user_story: UserStory
    data_struct: DataStruct
    boundary_survey: BoundarySurvey
    ordinal_laws_enforced: str
    parent_ordinal_root: str
    bom_sha3_512: str

    def to_storage_payloads(self) -> tuple[dict[str, Any], dict[str, Any]]:
        """Return JSON-serializable user-story and data-struct dicts for database persistence.

        Returns:
            tuple[dict[str, Any], dict[str, Any]]: Two-tuple of
            ``(user_story_json, data_struct_json)`` dictionaries ready for
            PostgreSQL JSONB serialization.
        """
        user_story_dict = {
            "goal": self.user_story.goal,
            "target_register": self.user_story.target_register,
            "invariants": list(self.user_story.invariants),
            "preserve_placeholders": self.user_story.preserve_placeholders,
            "readiness_status": self.boundary_survey.readiness_status,
            "warnings": list(self.boundary_survey.readiness_warnings),
        }
        data_struct_dict = {
            "bom_version": self.bom_version,
            "study_id": self.study_id,
            "file_path": self.boundary_survey.file_path,
            "line_start": self.boundary_survey.line_start,
            "symbol": self.boundary_survey.symbol,
            "schema_keys": list(self.data_struct.schema_keys),
            "allowlist_columns": sorted(self.data_struct.allowlist_columns),
            "constraints": list(self.data_struct.constraints),
            "cadastral_bom": {
                "original_sha3_512": self.original_sha3_512,
                "compacted_sha3_512": self.compacted_sha3_512,
                "parent_ordinal_root": self.parent_ordinal_root,
                "bom_sha3_512": self.bom_sha3_512,
                "ordinal_laws_enforced": self.ordinal_laws_enforced,
                "boundary_survey": asdict(self.boundary_survey),
            },
        }
        return user_story_dict, data_struct_dict

    def to_pr_sbom(self, *, witness_runs: int = 0) -> dict[str, Any]:
        """Export a silicon-family-only, PR-attachable Code-Deed SBOM document.

        Args:
            witness_runs (int): Count of cross-silicon witness verification runs
                attesting this Code Deed.

        Returns:
            dict[str, Any]: CycloneDX-style LEX Code-Deed SBOM dictionary
            containing SHA3-512 hashes, entropy deltas, and preserved schema keys.
        """
        return {
            "bomFormat": "CycloneDX-LEX-CodeDeed",
            "specVersion": "1.6-lex-v1",
            "serialNumber": f"urn:lex-deed:sha3-512:{self.bom_sha3_512[:32]}",
            "version": 1,
            "metadata": {
                "component": {
                    "type": "data",
                    "name": f"{self.repo_full_name}::{self.boundary_survey.file_path}:{self.boundary_survey.line_start}",
                    "version": self.original_sha3_512[:16],
                    "hashes": [{"alg": "SHA3-512", "content": self.original_sha3_512}],
                },
                "properties": [
                    {"name": "lex:study_id", "value": self.study_id},
                    {"name": "lex:ordinal_laws", "value": self.ordinal_laws_enforced},
                    {"name": "lex:parent_ordinal_root", "value": self.parent_ordinal_root},
                    {"name": "lex:bom_sha3_512", "value": self.bom_sha3_512},
                    {"name": "lex:witness_silicon_runs", "value": str(witness_runs)},
                ],
            },
            "components": [
                {
                    "type": "data",
                    "name": f"compacted::{self.boundary_survey.symbol}",
                    "version": self.compacted_sha3_512[:16],
                    "hashes": [{"alg": "SHA3-512", "content": self.compacted_sha3_512}],
                    "properties": [
                        {"name": "lex:words_boundary", "value": f"{self.boundary_survey.words_before}->{self.boundary_survey.words_after}"},
                        {"name": "lex:tokens_boundary", "value": f"{self.boundary_survey.tokens_before}->{self.boundary_survey.tokens_after}"},
                        {"name": "lex:law_after", "value": str(self.boundary_survey.law_after).lower()},
                        {"name": "lex:readiness_status", "value": self.boundary_survey.readiness_status},
                        {"name": "lex:entropy_scale", "value": "100.00->0.00"},
                        {"name": "lex:entropy_score_before", "value": f"{self.boundary_survey.entropy_before:.2f}"},
                        {"name": "lex:entropy_score_after", "value": f"{self.boundary_survey.entropy_after:.2f}"},
                        {"name": "lex:entropy_delta", "value": f"{self.boundary_survey.entropy_delta:+.2f}"},
                        {"name": "lex:entropy_severity", "value": f"{self.boundary_survey.entropy_severity_before}->{self.boundary_survey.entropy_severity_after}"},
                        {"name": "lex:entropy_vector_before", "value": self.boundary_survey.entropy_vector_before},
                        {"name": "lex:entropy_vector_after", "value": self.boundary_survey.entropy_vector_after},
                        {"name": "lex:antipatterns_before", "value": ",".join(self.boundary_survey.antipatterns_before)},
                        {"name": "lex:law_slots_triggered_before", "value": ",".join(self.boundary_survey.law_slots_before)},
                        {"name": "lex:schema_keys_preserved", "value": ",".join(self.data_struct.schema_keys)},
                    ],
                }
            ],
        }


def _extract_schema_keys(ctrl_text: str) -> tuple[tuple[str, ...], frozenset[str]]:
    """Extract ordered template placeholder keys and structural anchors as schema boundaries.

    Args:
        ctrl_text (str): Source prompt text inspected for ``{key}`` / ``{{key}}``
            template variables and parser structural anchors.

    Returns:
        tuple[tuple[str, ...], frozenset[str]]: Deduplicated ordered tuple of
        preserved schema keys paired with its frozenset allowlist view.
    """
    ordered: list[str] = []
    seen: set[str] = set()
    for match in _TEMPLATE_KEY_RE.finditer(ctrl_text):
        key = match.group(1) or match.group(2)
        if key and key not in seen:
            seen.add(key)
            ordered.append(key)
    for anchor in extract_structural_anchors(ctrl_text):
        if anchor not in seen:
            seen.add(anchor)
            ordered.append(anchor)
    return tuple(ordered), frozenset(ordered)


def build_code_deed_bom(
    *,
    study_id: str,
    repo_full_name: str,
    file_path: str,
    line_start: int,
    symbol: str,
    ctrl_text: str,
    lex_text: str,
    words_before: int,
    words_after: int,
    tokens_before: int,
    tokens_after: int,
    banned_openers: Sequence[str],
    law_before: bool,
    law_after: bool,
    readiness_status: str = "READY_TO_FILE",
    readiness_warnings: Sequence[str] = (),
    parent_ordinal_root: str = "",
) -> CodeDeedBOM:
    """Construct and SHA3-512-seal a Cadastral BOM binding UserStory, DataStruct, and survey.

    Args:
        study_id (str): Canonical benchmark or soak study identifier.
        repo_full_name (str): Repository slug in ``owner/name`` format.
        file_path (str): Repository-relative path to the prompt source file.
        line_start (int): 1-indexed starting line number of the prompt symbol.
        symbol (str): Python symbol or variable name holding the prompt text.
        ctrl_text (str): Original uncompacted control prompt text.
        lex_text (str): Compacted LEX-compliant candidate prompt text.
        words_before (int): Word count of ``ctrl_text``.
        words_after (int): Word count of ``lex_text``.
        tokens_before (int): Token count of ``ctrl_text``.
        tokens_after (int): Token count of ``lex_text``.
        banned_openers (Sequence[str]): Banned conversational openers detected
            in ``ctrl_text``.
        law_before (bool): Whether ``ctrl_text`` passed the P_30 single-tuple law.
        law_after (bool): Whether ``lex_text`` passes the P_30 single-tuple law.
        readiness_status (str): Patch review readiness state (for example,
            ``"READY_TO_FILE"``).
        readiness_warnings (Sequence[str]): Non-fatal readiness warnings attached
            to the compaction candidate.
        parent_ordinal_root (str): Optional parent study SHA3-512 ordinal root
            anchoring this Code Deed.

    Returns:
        CodeDeedBOM: Cryptographically sealed Cadastral BOM containing before/after
        digests, entropy surveys, typed UserStory/DataStruct records, and
        ``bom_sha3_512``.
    """
    orig_digest = hashlib.sha3_512(ctrl_text.encode("utf-8")).hexdigest()
    comp_digest = hashlib.sha3_512(lex_text.encode("utf-8")).hexdigest()
    schema_keys, allowlist_cols = _extract_schema_keys(ctrl_text or lex_text)

    retention = round((words_after / words_before), 4) if words_before > 0 else 1.0
    delta_pct = round(((words_after - words_before) / words_before) * 100.0, 2) if words_before > 0 else 0.0

    user_story = UserStory(
        goal=f"Compact and front-load {symbol} in {file_path} within Tokens 1-30 attention sink",
        target_register="production_agent_layer1",
        invariants=(
            "LAW_00_TO_120_MONOTONIC_PRECEDENCE",
            "P30_SYNTAGMATIC_ADJACENCY_LE_3_TOKENS",
            "KV_HEADROOM_GE_35_PCT",
            "ZERO_PLACEHOLDER_OR_PARSER_ANCHOR_LOSS",
            "LAW_80_81_DRAFT_ONLY_UNTIL_HUMAN_SIGNOFF",
            "LAW_120_PHYSICAL_ENERGY_IMPERATIVE",
        ),
        preserve_placeholders=True,
    )

    constraints = (
        f"words_boundary:{words_before}->{words_after}",
        f"tokens_boundary:{tokens_before}->{tokens_after}",
        f"retention_ratio:{retention:.4f}",
        f"law_transition:{law_before}->{law_after}",
        f"readiness:{readiness_status}",
    )
    data_struct = DataStruct(
        schema_keys=schema_keys,
        allowlist_columns=allowlist_cols,
        constraints=constraints,
        source_payload="",
    )

    ent_before = compute_lex_entropy_score(
        words=words_before,
        tokens=tokens_before,
        law_pass=law_before,
        banned_openers=banned_openers,
        prompt_text=ctrl_text,
        compaction_ratio=None,
    )
    ent_after = compute_lex_entropy_score(
        words=words_after,
        tokens=tokens_after,
        law_pass=law_after,
        banned_openers=(),
        readiness_warnings=readiness_warnings,
        prompt_text=lex_text,
        compaction_ratio=retention,
    )
    ent_delta = round(ent_after.score - ent_before.score, 2)

    survey = BoundarySurvey(
        file_path=file_path,
        line_start=line_start,
        symbol=symbol,
        words_before=words_before,
        words_after=words_after,
        tokens_before=tokens_before,
        tokens_after=tokens_after,
        word_delta_pct=delta_pct,
        retention_ratio=retention,
        law_before=law_before,
        law_after=law_after,
        banned_openers=tuple(banned_openers),
        readiness_status=readiness_status,
        readiness_warnings=tuple(readiness_warnings),
        entropy_before=ent_before.score,
        entropy_after=ent_after.score,
        entropy_delta=ent_delta,
        entropy_severity_before=ent_before.severity,
        entropy_severity_after=ent_after.severity,
        entropy_vector_before=ent_before.vector,
        entropy_vector_after=ent_after.vector,
        antipatterns_before=ent_before.antipatterns,
        antipatterns_after=ent_after.antipatterns,
        law_slots_before=ent_before.law_slots_triggered,
        law_slots_after=ent_after.law_slots_triggered,
    )

    canonical_body = {
        "bom_version": "cadastral-bom-v1",
        "study_id": study_id,
        "repo_full_name": repo_full_name,
        "original_sha3_512": orig_digest,
        "compacted_sha3_512": comp_digest,
        "parent_ordinal_root": parent_ordinal_root,
        "schema_keys": list(schema_keys),
        "constraints": list(constraints),
        "boundary_survey": asdict(survey),
    }
    bom_digest = hashlib.sha3_512(
        json.dumps(canonical_body, sort_keys=True, separators=_CANONICAL_JSON_SEPARATORS).encode("utf-8")
    ).hexdigest()

    return CodeDeedBOM(
        bom_version="cadastral-bom-v1",
        study_id=study_id,
        repo_full_name=repo_full_name,
        original_sha3_512=orig_digest,
        compacted_sha3_512=comp_digest,
        user_story=user_story,
        data_struct=data_struct,
        boundary_survey=survey,
        ordinal_laws_enforced="00-120",
        parent_ordinal_root=parent_ordinal_root,
        bom_sha3_512=bom_digest,
    )


def seal_cadastral_bom_ledger(bom_digests: Sequence[str], parent_ordinal_root: str = "") -> str:
    """Compute a deterministic SHA3-512 Merkle-ordered root over a batch of Code Deed BOMs.

    Args:
        bom_digests (Sequence[str]): Individual Code Deed ``bom_sha3_512`` hex
            digests sorted lexicographically prior to hashing.
        parent_ordinal_root (str): Optional parent ordinal root prepended to the
            hash stream to chain custody across studies.

    Returns:
        str: 128-character lowercase hexadecimal SHA3-512 ledger root digest.
    """
    h = hashlib.sha3_512()
    if parent_ordinal_root:
        h.update(parent_ordinal_root.encode("utf-8"))
        h.update(b"\n")
    for digest in sorted(bom_digests):
        h.update(digest.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def backfill_cadastral_bom_postgres(dsn: str, *, study_id: str = "STUDY-20261227-SOAK2") -> tuple[int, str]:
    """Idempotently populate full typed UserStory, DataStruct, and Cadastral BOM on prompt_defects.

    Args:
        dsn (str): PostgreSQL libpq connection string or DSN URI.
        study_id (str): Canonical study identifier used to look up
            ``ordinal_root`` in ``canonical_studies`` and stamp each BOM.

    Returns:
        tuple[int, str]: Two-tuple of the number of updated ``prompt_defects``
        rows and the sealed SHA3-512 Cadastral BOM ledger root digest.
    """
    import psycopg2

    conn = psycopg2.connect(dsn)
    updated = 0
    digests: list[str] = []
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT ordinal_root FROM canonical_studies WHERE study_id = %s LIMIT 1",
                (study_id,),
            )
            row_root = cur.fetchone()
            parent_root = str(row_root[0]) if row_root and row_root[0] else ""

            cur.execute(
                """
                SELECT defect_id, repo_full_name, file_path, line_start, symbol,
                       words_before, words_after, tokens_before, tokens_after,
                       banned_openers, law_before, law_after,
                       user_story_json, compacted_text, non_dense_text
                FROM prompt_defects
                ORDER BY defect_id ASC
                """
            )
            rows = cur.fetchall()
            for r in rows:
                (
                    defect_id,
                    repo_name,
                    file_path,
                    line_start,
                    symbol,
                    w_before,
                    w_after,
                    t_before,
                    t_after,
                    banned,
                    law_b,
                    law_a,
                    existing_us,
                    comp_txt,
                    ctrl_txt,
                ) = r
                us_obj = existing_us if isinstance(existing_us, dict) else {}
                readiness = str(us_obj.get("readiness_status") or "READY_TO_FILE")
                warnings = tuple(str(w) for w in (us_obj.get("warnings") or ()))
                banned_list = list(banned) if isinstance(banned, list) else []
                bom = build_code_deed_bom(
                    study_id=study_id,
                    repo_full_name=str(repo_name),
                    file_path=str(file_path),
                    line_start=int(line_start),
                    symbol=str(symbol),
                    ctrl_text=str(ctrl_txt or ""),
                    lex_text=str(comp_txt or ""),
                    words_before=int(w_before),
                    words_after=int(w_after),
                    tokens_before=int(t_before),
                    tokens_after=int(t_after),
                    banned_openers=banned_list,
                    law_before=bool(law_b),
                    law_after=bool(law_a),
                    readiness_status=readiness,
                    readiness_warnings=warnings,
                    parent_ordinal_root=parent_root,
                )
                us_payload, ds_payload = bom.to_storage_payloads()
                cur.execute(
                    """
                    UPDATE prompt_defects
                    SET user_story_json = %s, data_struct_json = %s
                    WHERE defect_id = %s
                    """,
                    (json.dumps(us_payload), json.dumps(ds_payload), int(defect_id)),
                )
                digests.append(bom.bom_sha3_512)
                updated += 1
        conn.commit()
    finally:
        conn.close()
    return updated, seal_cadastral_bom_ledger(digests, parent_ordinal_root=parent_root)
