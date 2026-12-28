"""Zero-overhead NullPowerMeter for offline CI and cloud API executions.

Provides a compliant ``PowerMeter`` implementation that reports explicit ``None``
(``"not tracked"``) wattage and energy metrics whenever no hardware wattmeter is present.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from lex_bench.telemetry.base import (
    InstrumentationMetadata,
    InstrumentationScope,
    PowerMeter,
    PowerWindowSummary,
)


class NullPowerMeter(PowerMeter):
    """Explicitly tag wattage and energy as ``None`` when no hardware meter is attached."""

    def __init__(self) -> None:
        """Initialize metadata disclosing that no physical wattmeter is attached."""
        self.instrumentation_notes = InstrumentationMetadata(
            meter_name="noop",
            scope=InstrumentationScope.NONE,
            is_smoothed=False,
            sample_interval_ms=0,
            smoothing_note="No hardware wattmeter attached; Joules/Watts reported as not tracked.",
        )

    def start(self) -> None:
        """Perform a no-op start without spawning background sampling threads."""
        return None

    def stop(self) -> None:
        """Perform a no-op stop matching the ``PowerMeter`` lifecycle contract."""
        return None

    def capture_idle(self, settle_s: float = 2.0, window_s: float = 1.5) -> float | None:
        """Return ``None`` immediately to indicate idle wattage is not tracked.

        Args:
            settle_s (float): Requested stabilization delay in seconds (ignored).
            window_s (float): Requested idle sampling duration in seconds (ignored).

        Returns:
            float | None: Always ``None`` because no hardware sensor is attached.
        """
        return None

    def integrate_window(
        self,
        t0: float,
        t1: float,
        pad_s: float = 0.15,
    ) -> PowerWindowSummary:
        """Return an unmeasured ``PowerWindowSummary`` over the clamped padded window.

        Computes padded epoch bounds clamped at ``0.0`` and marks all power and energy
        fields as ``None`` with ``samples_n=0`` and ``scope=InstrumentationScope.NONE``.

        Args:
            t0 (float): Inference attempt start timestamp in UNIX epoch seconds.
            t1 (float): Inference attempt end timestamp in UNIX epoch seconds.
            pad_s (float): Symmetric padding in seconds applied around ``[t0, t1]``.

        Returns:
            PowerWindowSummary: Summary with padded timestamps, zero samples,
            ``InstrumentationScope.NONE``, and ``None`` wattage/energy fields.
        """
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
