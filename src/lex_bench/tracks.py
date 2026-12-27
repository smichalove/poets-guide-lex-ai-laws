"""Paper 2 Study III two-track benchmark DAG planner with Arm B deduplication."""

from __future__ import annotations

from lex_bench.lexicon import ArmId, TrackMode


class TrackPlanner:
    """Produces deduplicated execution arm sequences for non-compacted, compacted, or both."""

    @staticmethod
    def plan(mode: TrackMode) -> tuple[ArmId, ...]:
        """Execute plan."""
        if mode is TrackMode.NON_COMPACTED:
            return (ArmId.A, ArmId.B, ArmId.C_NO_COMPACT)
        if mode is TrackMode.COMPACTED:
            return (ArmId.B, ArmId.D_COMPACT)
        return (ArmId.A, ArmId.B, ArmId.C_NO_COMPACT, ArmId.D_COMPACT)

    @staticmethod
    def membership(arm: ArmId) -> tuple[TrackMode, ...]:
        """Execute membership."""
        if arm is ArmId.B:
            return (TrackMode.NON_COMPACTED, TrackMode.COMPACTED)
        if arm in (ArmId.A, ArmId.C_NO_COMPACT):
            return (TrackMode.NON_COMPACTED,)
        return (TrackMode.COMPACTED,)
