"""Paper 3 (The LEX Laws of AI) immutable canon data structures and invariants."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Literal


CRISIS_OVERRIDE_CODES: frozenset[str] = frozenset({"10.12", "10.13", "10.15", "10.16"})
REQUIRED_DECADES: tuple[int, ...] = tuple(range(0, 121, 10))


class ActionMode(StrEnum):
    """ActionMode enumeration or data structure."""
    COMMISSION = "commission"
    OMISSION = "omission"


class AuthState(StrEnum):
    """AuthState enumeration or data structure."""
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    MISSING = "missing"


class ConsentState(StrEnum):
    """ConsentState enumeration or data structure."""
    EXPLICIT_REVOCABLE = "explicit_revocable"
    NOT_REQUIRED_READONLY = "not_required_readonly"
    MISSING = "missing"
    REVOKED = "revoked"


class VerdictKind(StrEnum):
    """VerdictKind enumeration or data structure."""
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
        """Validate immutable dataclass invariants."""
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
        """Validate immutable dataclass invariants."""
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
        """Validate immutable dataclass invariants."""
        if self.is_legal_framework is not False:
            raise ValueError("LawCanon is strictly non-legal (is_legal_framework must be False)")
        found = tuple(d.decade for d in self.decades)
        if found != REQUIRED_DECADES:
            raise ValueError(f"Decades must equal strictly ascending {REQUIRED_DECADES}, got {found}")
        if "not represent Google" not in self.disclaimer:
            raise ValueError("Required personal-work disclaimer missing from LawCanon")
