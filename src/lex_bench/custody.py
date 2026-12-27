"""Cantorian Custody Set Objects (CSO) and domain-separated SHA-256 Merkle DAG helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Sequence

from lex_bench.canonical import canonical_json, sha256_bytes, sha256_canonical
from lex_bench.telemetry.base import InstrumentationMetadata

LEAF_PREFIX = b"\x00"
INTERNAL_PREFIX = b"\x01"


@dataclass(frozen=True, slots=True)
class CustodyUnit:
    """Single immutable benchmark/corpus unit sealed by SHA-256."""

    unit_id: str
    window_id: str
    payload: dict[str, Any]
    baseline_text: str
    expected_events: tuple[str, ...]
    unit_sha256: str

    @classmethod
    def build(
        cls,
        unit_id: str,
        window_id: str,
        payload: dict[str, Any],
        baseline_text: str = "",
        expected_events: Sequence[str] = (),
    ) -> CustodyUnit:
        """Execute build."""
        events = tuple(expected_events)
        digest = sha256_canonical(
            {
                "unit_id": unit_id,
                "window_id": window_id,
                "payload": payload,
                "baseline_text": baseline_text,
                "expected_events": events,
            }
        )
        return cls(
            unit_id=unit_id,
            window_id=window_id,
            payload=payload,
            baseline_text=baseline_text,
            expected_events=events,
            unit_sha256=digest,
        )


@dataclass(frozen=True, slots=True)
class CustodySetObject:
    """Sealed corpus manifest with binary Merkle root and sorted-ID canonical digest."""

    cso_id: str
    unit_count: int
    source_description: str
    prompt_digests: dict[str, str]
    units: tuple[CustodyUnit, ...]
    merkle_root_sha256: str
    sorted_id_canonical_sha256: str


@dataclass(frozen=True, slots=True)
class ForensicEvidenceBundle:
    """Immutable run-level custody bundle anchored to input CSO Merkle root."""

    input_cso_merkle_root: str
    parent_hash_sha256: str
    trial_leaves_sha256: tuple[str, ...]
    run_evidence_merkle_root_sha256: str
    report_digest_sha256: str
    model_digests: dict[str, str]
    instrumentation: InstrumentationMetadata
    disclaimer_present: bool


@dataclass(frozen=True, slots=True)
class IntegrityReport:
    """Offline 4-stage forensic verification verdict (exit 0 verified / exit 3 tampered)."""

    verified: bool
    exit_code: Literal[0, 3]
    stage_results: dict[str, bool]
    offending_unit_id: str | None
    detail: str


def merkle_root(leaves: Sequence[bytes]) -> str:
    """Computes domain-separated binary SHA-256 Merkle root (0x00 leaf / 0x01 internal)."""
    if not leaves:
        return sha256_bytes(LEAF_PREFIX + b"EMPTY_MERKLE_TREE")
    level = [sha256_bytes(LEAF_PREFIX + leaf).encode("ascii") for leaf in leaves]
    while len(level) > 1:
        next_level: list[bytes] = []
        for idx in range(0, len(level), 2):
            left = level[idx]
            right = level[idx + 1] if idx + 1 < len(level) else left
            next_level.append(sha256_bytes(INTERNAL_PREFIX + left + right).encode("ascii"))
        level = next_level
    return level[0].decode("ascii")


def seal_cso(
    cso_id: str,
    units: Sequence[CustodyUnit],
    prompt_digests: dict[str, str],
    source_description: str,
) -> CustodySetObject:
    """Sorts units deterministically by `unit_id` and seals Merkle + canonical SHA-256 digests."""
    ordered = tuple(sorted(units, key=lambda u: u.unit_id))
    leaf_bytes = [canonical_json(u) for u in ordered]
    root = merkle_root(leaf_bytes)
    canon = sha256_canonical(
        {
            "cso_id": cso_id,
            "source_description": source_description,
            "prompt_digests": prompt_digests,
            "unit_ids": [u.unit_id for u in ordered],
            "unit_digests": [u.unit_sha256 for u in ordered],
        }
    )
    return CustodySetObject(
        cso_id=cso_id,
        unit_count=len(ordered),
        source_description=source_description,
        prompt_digests=dict(sorted(prompt_digests.items())),
        units=ordered,
        merkle_root_sha256=root,
        sorted_id_canonical_sha256=canon,
    )
