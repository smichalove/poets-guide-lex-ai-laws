"""Hardware power telemetry interfaces and Law 120 energy efficiency helpers.

Re-exports the ``PowerMeter`` abstract contract, instrumentation metadata types,
per-window power summaries, and the ``EnergyEfficiencyCalculator`` aggregator.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from lex_bench.telemetry.base import (
    EnergyEfficiencyCalculator,
    EnergySummary,
    InstrumentationMetadata,
    InstrumentationScope,
    PowerMeter,
    PowerWindowSummary,
)

__all__ = [
    "EnergyEfficiencyCalculator",
    "EnergySummary",
    "InstrumentationMetadata",
    "InstrumentationScope",
    "PowerMeter",
    "PowerWindowSummary",
]
