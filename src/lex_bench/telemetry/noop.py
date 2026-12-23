"""Zero-overhead NullPowerMeter for offline CI and cloud API executions."""

from __future__ import annotations

from lex_bench.telemetry.base import (
    InstrumentationMetadata,
    InstrumentationScope,
    PowerMeter,
    PowerWindowSummary,
)


class NullPowerMeter(PowerMeter):
    """Explicitly tags wattage/energy as None ('not tracked') when no hardware meter is attached."""

    def __init__(self) -> None:
        self.instrumentation_notes = InstrumentationMetadata(
            meter_name="noop",
            scope=InstrumentationScope.NONE,
            is_smoothed=False,
            sample_interval_ms=0,
            smoothing_note="No hardware wattmeter attached; Joules/Watts reported as not tracked.",
        )

    def start(self) -> None:
        return None

    def stop(self) -> None:
        return None

    def capture_idle(self, settle_s: float = 2.0, window_s: float = 1.5) -> float | None:
        return None

    def integrate_window(
        self,
        t0: float,
        t1: float,
        pad_s: float = 0.15,
    ) -> PowerWindowSummary:
        return PowerWindowSummary(
            t0_epoch_s=max(0.0, t0 - pad_s),
            t1_epoch_s=max(0.0, t1 + pad_s),
            idle_watts=None,
            mean_watts=None,
            peak_watts=None,
            total_joules=None,
            net_joules=None,
            samples_n=0,
            scope=InstrumentationScope.NONE,
            is_smoothed=False,
        )
