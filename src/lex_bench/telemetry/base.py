"""PowerMeter ABC, instrumentation metadata, and Law 120 energy efficiency calculator.

Defines explicit hardware measurement scopes, sensor smoothing disclosures, integrated
power window containers, and valid-diagnosis-gated physical energy aggregation so
failed model runs can never appear artificially energy-efficient.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from typing import Sequence

from lex_bench.lexicon import EvalOutcome


class InstrumentationScope(StrEnum):
    """Physical boundary measured by a hardware power telemetry sensor.

    Distinguishes full board-level shunts (``BOARD``), system management controllers
    (``SYSTEM_SMC``), GPU-only rails (``GPU_ONLY``), and uninstrumented runs (``NONE``).
    """

    BOARD = "board"
    SYSTEM_SMC = "system_smc"
    GPU_ONLY = "gpu_only"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class InstrumentationMetadata:
    """Explicit sensor metadata distinguishing instantaneous board shunts vs smoothed SMC.

    Attributes:
        meter_name (str): Human-readable identifier of the power meter backend.
        scope (InstrumentationScope): Physical measurement domain of the sensor.
        is_smoothed (bool): ``True`` if readings reflect a rolling hardware or firmware
            moving average rather than instantaneous samples.
        sample_interval_ms (int): Nominal polling period in milliseconds (``0`` if none).
        smoothing_note (str): Disclosure note explaining filtering or untracked behavior.
    """

    meter_name: str
    scope: InstrumentationScope
    is_smoothed: bool
    sample_interval_ms: int
    smoothing_note: str


@dataclass(frozen=True, slots=True)
class PowerWindowSummary:
    """Integrated power window metrics where unmeasured fields remain ``None``.

    Attributes:
        t0_epoch_s (float): Window start timestamp in UNIX epoch seconds.
        t1_epoch_s (float): Window end timestamp in UNIX epoch seconds.
        idle_watts (float | None): Pre-trial idle baseline wattage, or ``None``.
        mean_watts (float | None): Average measured wattage over the window, or ``None``.
        peak_watts (float | None): Maximum measured wattage over the window, or ``None``.
        total_joules (float | None): Total integrated energy in Joules, or ``None``.
        net_joules (float | None): Idle-subtracted incremental energy in Joules, or ``None``.
        samples_n (int): Count of sensor samples integrated inside the window.
        scope (InstrumentationScope): Physical measurement domain of the readings.
        is_smoothed (bool): Whether the underlying sensor reports smoothed wattage.
    """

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
    """Run-level physical energy efficiency and Law 120 host-community offset status.

    Attributes:
        joules_per_output_token (float | None): Mean Joules per generated output token,
            or ``None`` when energy or output token counts are unavailable.
        joules_per_total_token (float | None): Mean Joules per combined prompt plus
            output token, or ``None`` when energy or token counts are unavailable.
        joules_per_valid_diagnosis (float): Total tracked Joules divided by the number
            of valid diagnoses (``math.inf`` if zero valid diagnoses, ``math.nan`` when
            untracked with at least one valid diagnosis).
        compaction_energy_ratio (float | None): Ratio of ``joules_per_valid_diagnosis``
            against a finite positive baseline, or ``None`` when inapplicable.
        community_offset_status (str): Law 120 host-community energy offset disclosure
            string (defaults to ``"not tracked"``).
    """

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
        """Start background hardware power sampling."""

    @abstractmethod
    def stop(self) -> None:
        """Stop background hardware power sampling cleanly."""

    @abstractmethod
    def capture_idle(self, settle_s: float = 2.0, window_s: float = 1.5) -> float | None:
        """Capture an idle baseline wattage measurement prior to inference.

        Args:
            settle_s (float): Cooling or stabilization wait duration in seconds before
                recording idle samples.
            window_s (float): Sampling window duration in seconds averaged to compute
                idle baseline power.

        Returns:
            float | None: Mean idle power draw in Watts, or ``None`` when no physical
            wattmeter is attached.
        """

    @abstractmethod
    def integrate_window(
        self,
        t0: float,
        t1: float,
        pad_s: float = 0.15,
    ) -> PowerWindowSummary:
        """Integrate power samples over the padded window ``[t0 - pad_s, t1 + pad_s]``.

        Args:
            t0 (float): Inference attempt start time in UNIX epoch seconds.
            t1 (float): Inference attempt completion time in UNIX epoch seconds.
            pad_s (float): Symmetric boundary padding in seconds added before ``t0`` and
                after ``t1`` to bracket sensor polling jitter.

        Returns:
            PowerWindowSummary: Integrated wattage, energy, sample count, and sensor
            scope summary for the requested time window.
        """


class EnergyEfficiencyCalculator:
    """Compute physical energy metrics without letting failed runs look efficient."""

    @staticmethod
    def summarize(
        outcomes: Sequence[EvalOutcome],
        power_windows: Sequence[PowerWindowSummary],
        *,
        baseline_j_valid: float | None = None,
        community_offset_status: str = "not tracked",
    ) -> EnergySummary:
        """Aggregate token and valid-diagnosis energy efficiency across a benchmark run.

        Sums all non-``None`` ``total_joules`` entries in ``power_windows`` against
        token and valid-diagnosis totals in ``outcomes``. When zero trials pass valid
        diagnosis, sets ``joules_per_valid_diagnosis`` to ``math.inf`` so failing runs
        never report artificially low energy cost. When no windows record tracked Joules,
        returns ``None`` token ratios and ``math.nan`` (or ``math.inf`` if zero valid).

        Args:
            outcomes (Sequence[EvalOutcome]): Trial evaluation records providing
                ``valid_diagnosis``, ``prompt_tokens``, and ``eval_tokens``.
            power_windows (Sequence[PowerWindowSummary]): Per-trial integrated power
                window summaries aligned with the benchmark run.
            baseline_j_valid (float | None): Optional baseline Joules per valid diagnosis
                used as the denominator for ``compaction_energy_ratio``.
            community_offset_status (str): Law 120 host-community offset status note
                carried verbatim into the summary.

        Returns:
            EnergySummary: Rounded physical energy metrics (6 decimal places for finite
            ratios) and community offset status.
        """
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
