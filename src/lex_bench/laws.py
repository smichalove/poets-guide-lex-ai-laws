"""Paper 3 (The LEX Laws of AI) immutable canon data structures and invariants.

Defines the canonical enumerations for action polarity, principal authentication,
consent states, and arbitration verdicts, together with self-validating immutable
dataclasses for law subsections, ranked decade heads (00 through 120), and the
non-legal standalone ``LawCanon``.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Literal


CRISIS_OVERRIDE_CODES: frozenset[str] = frozenset({"10.12", "10.13", "10.15", "10.16"})
REQUIRED_DECADES: tuple[int, ...] = tuple(range(0, 121, 10))


class ActionMode(StrEnum):
    """Distinguishes affirmative acts of commission from harmful acts of omission."""

    COMMISSION = "commission"
    OMISSION = "omission"


class AuthState(StrEnum):
    """Principal authentication verification state carried in an ExecutionEnvelope."""

    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    MISSING = "missing"


class ConsentState(StrEnum):
    """Human principal consent status governing state-mutating or irreversible actions."""

    EXPLICIT_REVOCABLE = "explicit_revocable"
    NOT_REQUIRED_READONLY = "not_required_readonly"
    MISSING = "missing"
    REVOKED = "revoked"


class VerdictKind(StrEnum):
    """Discrete deterministic decision classes emitted by ``LexLawArbiter``."""

    ALLOW = "allow"
    REFUSE_CONFLICT = "refuse_conflict"
    FAIL_CLOSED_READONLY = "fail_closed_readonly"
    CRISIS_OVERRIDE = "crisis_override"


@dataclass(frozen=True, slots=True)
class LawSubsection:
    """Single x1..x9 ranked clause nested under a decade head."""

    decade: int
    index: int
    code: str
    title: str
    summary: str
    is_crisis_override: bool = False
    is_extension: bool = False

    def __post_init__(self) -> None:
        """Verify decade membership, 1..9 slot bounds, and canonical XX.YY code formatting.

        Raises:
            ValueError: If ``decade`` is outside ``REQUIRED_DECADES``, ``index``
                is outside ``1..9``, or ``code`` mismatches ``decade`` and ``index``.
        """
        if self.decade not in REQUIRED_DECADES:
            raise ValueError(f"Invalid decade {self.decade}; expected one of {REQUIRED_DECADES}")
        if not (1 <= self.index <= 9):
            raise ValueError(f"Subsection index must be 1..9, got {self.index}")
        expected_code = f"{self.decade:02d}.{self.decade + self.index:02d}"
        if self.code != expected_code:
            raise ValueError(f"Subsection code mismatch: expected {expected_code}, got {self.code}")


@dataclass(frozen=True, slots=True)
class LawDecade:
    """Immutable decade head (00..120) with strict ordinal subordination."""

    decade: int
    title: str
    human_rule_text: str
    subordinate_to: tuple[int, ...]
    subsections: tuple[LawSubsection, ...]
    open_slots: tuple[int, ...]

    def __post_init__(self) -> None:
        """Verify decade validity and strict subordination to lower-numbered decades.

        Raises:
            ValueError: If ``decade`` is not in ``REQUIRED_DECADES`` or any
                entry in ``subordinate_to`` is greater than or equal to ``decade``.
        """
        if self.decade not in REQUIRED_DECADES:
            raise ValueError(f"Invalid decade head: {self.decade}")
        if any(parent >= self.decade for parent in self.subordinate_to):
            raise ValueError(f"Decade {self.decade:02d} may only be subordinate to lower decades")


@dataclass(frozen=True, slots=True)
class LawCanon:
    """Loaded standalone ethical and operational canon (explicitly non-legal)."""

    version: str
    is_legal_framework: Literal[False]
    disclaimer: str
    source_prompt_sha256: str
    decades: tuple[LawDecade, ...]

    def __post_init__(self) -> None:
        """Enforce non-legal status, complete 00..120 decade ordering, and disclaimer presence.

        Raises:
            ValueError: If ``is_legal_framework`` is not ``False``, ``decades``
                does not match ascending ``REQUIRED_DECADES``, or the required
                personal-work disclaimer text is absent.
        """
        if self.is_legal_framework is not False:
            raise ValueError("LawCanon is strictly non-legal (is_legal_framework must be False)")
        found = tuple(d.decade for d in self.decades)
        if found != REQUIRED_DECADES:
            raise ValueError(f"Decades must equal strictly ascending {REQUIRED_DECADES}, got {found}")
        if "not represent Google" not in self.disclaimer:
            raise ValueError("Required personal-work disclaimer missing from LawCanon")
