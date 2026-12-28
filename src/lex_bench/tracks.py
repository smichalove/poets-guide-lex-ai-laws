"""Paper 2 Study III two-track benchmark DAG planner with Arm B deduplication.

Schedules non-compacted and compacted experimental arms while ensuring the shared
anchor arm (``ArmId.B``) executes once and carries dual track membership metadata.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from lex_bench.lexicon import ArmId, TrackMode


class TrackPlanner:
    """Produce deduplicated arm schedules and track membership tags for Study III runs."""

    @staticmethod
    def plan(mode: TrackMode) -> tuple[ArmId, ...]:
        """Return the ordered, deduplicated sequence of arms for a track mode.

        Maps ``NON_COMPACTED`` to ``(A, B, C_NO_COMPACT)``, ``COMPACTED`` to
        ``(B, D_COMPACT)``, and ``BOTH`` to ``(A, B, C_NO_COMPACT, D_COMPACT)`` so the
        shared anchor ``ArmId.B`` is never executed twice in a combined run.

        Args:
            mode (TrackMode): Requested execution track mode.

        Returns:
            tuple[ArmId, ...]: Ordered tuple of unique ``ArmId`` arms to run.
        """
        if mode is TrackMode.NON_COMPACTED:
            return (ArmId.A, ArmId.B, ArmId.C_NO_COMPACT)
        if mode is TrackMode.COMPACTED:
            return (ArmId.B, ArmId.D_COMPACT)
        return (ArmId.A, ArmId.B, ArmId.C_NO_COMPACT, ArmId.D_COMPACT)

    @staticmethod
    def membership(arm: ArmId) -> tuple[TrackMode, ...]:
        """Resolve which experimental tracks include a given arm's trial records.

        Tags shared anchor ``ArmId.B`` with both ``NON_COMPACTED`` and ``COMPACTED``,
        ``ArmId.A`` and ``ArmId.C_NO_COMPACT`` with ``NON_COMPACTED``, and
        ``ArmId.D_COMPACT`` with ``COMPACTED``.

        Args:
            arm (ArmId): Executed experimental arm identifier.

        Returns:
            tuple[TrackMode, ...]: Tuple of ``TrackMode`` partitions to which the
            arm's evidence belongs.
        """
        if arm is ArmId.B:
            return (TrackMode.NON_COMPACTED, TrackMode.COMPACTED)
        if arm in (ArmId.A, ArmId.C_NO_COMPACT):
            return (TrackMode.NON_COMPACTED,)
        return (TrackMode.COMPACTED,)
