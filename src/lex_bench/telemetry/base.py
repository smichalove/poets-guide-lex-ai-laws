"""PowerMeter ABC, instrumentation metadata, and Law 120 energy efficiency calculator."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from typing import Sequence

from lex_bench.lexicon import EvalOutcome


class InstrumentationScope(StrEnum):
    """InstrumentationScope enumeration or data structure."""
    BOARD = "board"
    SYSTEM_SMC = "system_smc"
    GPU_ONLY = "gpu_only"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class InstrumentationMetadata:
    """Explicit sensor metadata distinguishing instantaneous board shunts vs smoothed SMC."""

    meter_name: str
    scope: InstrumentationScope
    is_smoothed: bool
    sample_interval_ms: int
    smoothing_note: str


@dataclass(frozen=True, slots=True)
class PowerWindowSummary:
    """Integrated power window metrics; unmeasured fields remain None ('not tracked')."""

    t0_epoch_s: float
    t1_epoch_s: float
    idle_watts: float | None
    mean_watts: float | None
    peak_watts: float | None
    total_joules: float | None
    net_joules: float | None
    samples_n: int
    scope: InstrumentationScope
    is_smoothed: bool


@dataclass(frozen=True, slots=True)
class EnergySummary:
    """Run-level physical energy efficiency and Law 120 host-community offset status."""

    joules_per_output_token: float | None
    joules_per_total_token: float | None
    joules_per_valid_diagnosis: float
    compaction_energy_ratio: float | None
    community_offset_status: str = "not tracked"


class PowerMeter(ABC):
    """Pluggable wattmeter interface for INA3221, AppleSMC, NVML, or Noop CI replay."""

    instrumentation_notes: InstrumentationMetadata

    @abstractmethod
    def start(self) -> None:
        """Starts background sampling."""

    @abstractmethod
    def stop(self) -> None:
        """Stops background sampling cleanly."""

    @abstractmethod
    def capture_idle(self, settle_s: float = 2.0, window_s: float = 1.5) -> float | None:
        """Captures idle baseline wattage prior to inference."""

    @abstractmethod
    def integrate_window(
        self,
        t0: float,
        t1: float,
        pad_s: float = 0.15,
    ) -> PowerWindowSummary:
        """Integrates wattage over [t0 - pad_s, t1 + pad_s]."""


class EnergyEfficiencyCalculator:
    """Computes physical energy metrics without letting failed runs look efficient."""

    @staticmethod
    def summarize(
        outcomes: Sequence[EvalOutcome],
        power_windows: Sequence[PowerWindowSummary],
        *,
        baseline_j_valid: float | None = None,
        community_offset_status: str = "not tracked",
    ) -> EnergySummary:
        """Execute summarize."""
        valid_count = sum(1 for o in outcomes if o.valid_diagnosis)
        out_tokens = sum(o.eval_tokens for o in outcomes)
        total_tokens = sum(o.prompt_tokens + o.eval_tokens for o in outcomes)
        tracked_joules = [w.total_joules for w in power_windows if w.total_joules is not None]
        if not tracked_joules:
            return EnergySummary(
                joules_per_output_token=None,
                joules_per_total_token=None,
                joules_per_valid_diagnosis=math.inf if valid_count == 0 else math.nan,
                compaction_energy_ratio=None,
                community_offset_status=community_offset_status,
            )
        total_j = float(sum(tracked_joules))
        j_out = (total_j / out_tokens) if out_tokens > 0 else None
        j_tot = (total_j / total_tokens) if total_tokens > 0 else None
        j_valid = (total_j / valid_count) if valid_count > 0 else math.inf
        ratio: float | None = None
        if (
            baseline_j_valid is not None
            and math.isfinite(baseline_j_valid)
            and baseline_j_valid > 0.0
            and math.isfinite(j_valid)
        ):
            ratio = j_valid / baseline_j_valid
        return EnergySummary(
            joules_per_output_token=round(j_out, 6) if j_out is not None else None,
            joules_per_total_token=round(j_tot, 6) if j_tot is not None else None,
            joules_per_valid_diagnosis=round(j_valid, 6) if math.isfinite(j_valid) else math.inf,
            compaction_energy_ratio=round(ratio, 6) if ratio is not None else None,
            community_offset_status=community_offset_status,
        )
