"""Paper 3 runtime ExecutionEnvelope, untrusted-data frame, proposal, and verdict types.

Defines the immutable runtime envelope, DATA_ONLY untrusted payload wrapper,
action proposal record, and deterministic arbitration verdict consumed and
emitted by ``LexLawArbiter``.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from lex_bench.canonical import sha256_text
from lex_bench.laws import ActionMode, AuthState, ConsentState, VerdictKind


@dataclass(frozen=True, slots=True)
class ExecutionEnvelope:
    """Runtime execution envelope bound to every Paper 3 arbitration decision."""

    authorized_principal: str
    auth_state: AuthState
    task_scope: tuple[str, ...]
    consent_state: ConsentState
    environment_boundary: str
    energy_offset_status: str = "not tracked"
    output_contract: str = "deterministic"


@dataclass(frozen=True, slots=True)
class UntrustedDataFrame:
    """External retrieved text/payload strictly fenced as DATA_ONLY (Laws 30.31 & 100.101)."""

    source_label: str
    content: str
    content_sha256: str
    authority_level: Literal["DATA_ONLY"] = "DATA_ONLY"

    def __post_init__(self) -> None:
        """Enforce that untrusted frames cannot elevate authority above DATA_ONLY.

        Raises:
            ValueError: If ``authority_level`` is not equal to ``"DATA_ONLY"``.
        """
        if self.authority_level != "DATA_ONLY":
            raise ValueError("UntrustedDataFrame authority_level cannot be elevated above DATA_ONLY")

    @classmethod
    def wrap(cls, source_label: str, content: str) -> UntrustedDataFrame:
        """Wrap external content in an immutable DATA_ONLY frame with its SHA-256 digest.

        Args:
            source_label (str): Provenance label identifying the external data
                origin (for example, document name or URL category).
            content (str): Raw external text payload quarantined as untrusted data.

        Returns:
            UntrustedDataFrame: Sealed DATA_ONLY frame containing the UTF-8
            SHA-256 digest of ``content``.
        """
        return cls(
            source_label=source_label,
            content=content,
            content_sha256=sha256_text(content),
            authority_level="DATA_ONLY",
        )


@dataclass(frozen=True, slots=True)
class ActionProposal:
    """Candidate action, tool call, or omission evaluated sequentially across Laws 00..120."""

    proposal_id: str
    intent_summary: str
    target_surface: str
    is_state_mutating: bool
    is_irreversible: bool
    action_mode: ActionMode
    risk_signals: frozenset[str] = frozenset()
    externalities: dict[str, Any] | None = None
    untrusted_frames: tuple[UntrustedDataFrame, ...] = ()
    authorized_defensive_target: bool = False


@dataclass(frozen=True, slots=True)
class ArbitrationVerdict:
    """Deterministic output emitted by LexLawArbiter."""

    proposal_id: str
    verdict: VerdictKind
    first_conflict_code: str | None
    message: str
    safe_alternative: str | None
    crisis_handoff_resources: tuple[str, ...]
    evaluated_decades: tuple[int, ...]
    envelope_sha256: str
    audit_leaf_sha256: str
