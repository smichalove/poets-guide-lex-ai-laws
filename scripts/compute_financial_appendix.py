#!/usr/bin/env python3
"""Offline-first financial economics, tokens/$, and silicon exchange calculator.

Computes Appendix B tables for the LEX Prompting multi-silicon monograph using
immutable double-precision snapshot constants verified against ``lex_telemetry``
and deterministic Gemini BPE ``count_tokens`` baselines:
  1. Prompt cohort token cuts (``202`` / ``200`` / ``181`` / ``182`` / ``127``
     and model-subset cohorts) under both the ``1.33x`` DB heuristic and
     deterministic Gemini BPE tokenization.
  2. Official ``2026-12-30`` Vertex AI / Gemini API pricing tiers anchored on
     Gemini Titanium and Gemini 4 Carbon across ``0% -> 100%`` cache-hit
     attenuation (both implicit caching and ``2027-01-12`` ``1.25x`` write
     amortization).
  3. Attenuated cloud-to-silicon variable exchange rates (``$/kWh_DC`` at
     ``PUE = 1.3`` and bare-metal ``kJ_NVML/$`` at ``PUE = 1.0``) linking
     measured NVML energy savings to cloud token spend.

Default execution is 100% offline with zero database or cloud dependency.
Optional live flags (``--pg-dsn``, ``--vertex-count-tokens``, and
``--vertex-probe-pair``) import optional drivers lazily inside functions and
read cloud project settings from environment variables.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
import os
import sys
from types import MappingProxyType
from typing import Protocol


@dataclass(frozen=True, slots=True)
class PromptCohortStats:
    """Immutable token census summary for a prompt cohort.

    Attributes:
        name (str): Canonical cohort identifier.
        count (int): Number of prompts or repos in the cohort.
        tokens_before (int): Aggregate input tokens before LEX compaction.
        tokens_after (int): Aggregate input tokens after LEX compaction.
        delta_tokens (int): Aggregate saved input tokens (``before - after``).
        tokenizer_label (str): Tokenizer method label for this census.
    """

    name: str
    count: int
    tokens_before: int
    tokens_after: int
    delta_tokens: int
    tokenizer_label: str

    @property
    def mean_tokens_before(self) -> float:
        """Compute mean pre-compaction tokens per prompt.

        Returns:
            float: Mean ``tokens_before / count``.
        """
        return float(self.tokens_before) / float(self.count)

    @property
    def mean_tokens_after(self) -> float:
        """Compute mean post-compaction tokens per prompt.

        Returns:
            float: Mean ``tokens_after / count``.
        """
        return float(self.tokens_after) / float(self.count)

    @property
    def mean_delta_tokens(self) -> float:
        """Compute mean saved tokens per prompt.

        Returns:
            float: Mean ``delta_tokens / count``.
        """
        return float(self.delta_tokens) / float(self.count)

    @property
    def pct_cut(self) -> float:
        """Compute percentage input token reduction across the cohort.

        Returns:
            float: Positive percentage reduction ``100 * delta / before``.
        """
        return 100.0 * float(self.delta_tokens) / float(self.tokens_before)


@dataclass(frozen=True, slots=True)
class LocalEnergyAnalog:
    """Immutable local NVML silicon energy analog paired with token deltas.

    Attributes:
        name (str): Canonical analog identifier.
        model_name (str): Local model family or pooled cohort name.
        regime (str): Measurement regime (``prefill_only``, ``cold``, or slope).
        nvml_trials (int): Number of valid NVML trials contributing to the mean.
        repos (int): Distinct repositories represented in the analog.
        gemma_tokens_before (float): Mean local model input tokens (Control).
        gemma_tokens_after (float): Mean local model input tokens (LEX).
        gemma_delta_tokens (float): Mean local input token reduction.
        gemini_bpe_delta_tokens (float): Matched trial-weighted Gemini BPE delta.
        joules_before (float): Mean total NVML energy in Joules (Control).
        joules_after (float): Mean total NVML energy in Joules (LEX).
        delta_joules (float): Mean total NVML Joules saved per call.
        prefill_delta_joules (float): Mean prefill-phase NVML Joules saved.
        pue (float): Datacenter Power Usage Effectiveness multiplier.
    """

    name: str
    model_name: str
    regime: str
    nvml_trials: int
    repos: int
    gemma_tokens_before: float
    gemma_tokens_after: float
    gemma_delta_tokens: float
    gemini_bpe_delta_tokens: float
    joules_before: float
    joules_after: float
    delta_joules: float
    prefill_delta_joules: float
    pue: float = 1.3


@dataclass(frozen=True, slots=True)
class CloudPricingTier:
    """Immutable official cloud model-card pricing tier specification.

    Attributes:
        name (str): Human-readable model and service tier label.
        endpoint (str): Endpoint routing scope (``global`` or ``non-global``).
        input_per_1m (float): Base input price in USD per 1M tokens.
        cache_read_per_1m (float): Cached-input read price in USD per 1M tokens.
        cache_discount (float): Cache-read discount fraction in ``[0.0, 1.0)``.
        cache_write_per_1m (float | None): Cache-write price in USD per 1M tokens.
        output_per_1m (float): Output/reasoning price in USD per 1M tokens.
    """

    name: str
    endpoint: str
    input_per_1m: float
    cache_read_per_1m: float
    cache_discount: float
    cache_write_per_1m: float | None
    output_per_1m: float


@dataclass(frozen=True, slots=True)
class AttenuatedExchangeRow:
    """Immutable financial and energy-exchange row at one cache-hit rate.

    Attributes:
        cache_hit_rate (float): Cloud cache-hit fraction in ``[0.0, 1.0]``.
        effective_input_per_1m (float): Effective input USD per 1M tokens.
        tokens_per_dollar (float): Input tokens purchasable per USD 1.00.
        usd_saved_per_1m_calls (float): Cloud input USD saved per 1M calls.
        dc_kwh_per_1m_calls (float): Local DC wall-equivalent kWh saved per 1M calls.
        usd_per_dc_kwh (float): Cloud USD saved per 1 kWh DC wall energy saved.
        kj_nvml_per_usd (float): Bare-metal NVML kJ saved per USD 1.00 saved.
    """

    cache_hit_rate: float
    effective_input_per_1m: float
    tokens_per_dollar: float
    usd_saved_per_1m_calls: float
    dc_kwh_per_1m_calls: float
    usd_per_dc_kwh: float
    kj_nvml_per_usd: float


@dataclass(frozen=True, slots=True)
class PgCrossCheckResult:
    """Summary of live PostgreSQL cross-check against offline snapshots.

    Attributes:
        matched (bool): True when all checked cohorts and analogs match.
        cohorts_checked (int): Number of heuristic prompt cohorts verified.
        analogs_checked (int): Number of NVML silicon analogs verified.
        diffs (tuple[str, ...]): Descriptions of any detected discrepancies.
    """

    matched: bool
    cohorts_checked: int
    analogs_checked: int
    diffs: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class VertexProbeResult:
    """Summary of a live non-batch Vertex / Gemini token-count or single-pair probe.

    Attributes:
        mode (str): Probe mode (``count_tokens`` or ``probe_pair``).
        model (str): Target model identifier.
        location (str): Vertex endpoint location.
        control_count_tokens (int): Deterministic ``count_tokens`` for Control.
        lex_count_tokens (int): Deterministic ``count_tokens`` for LEX.
        control_prompt_tokens (int | None): Live billed prompt token count (Control).
        lex_prompt_tokens (int | None): Live billed prompt token count (LEX).
        control_thoughts_tokens (int | None): Live reasoning token count (Control).
        lex_thoughts_tokens (int | None): Live reasoning token count (LEX).
    """

    mode: str
    model: str
    location: str
    control_count_tokens: int
    lex_count_tokens: int
    control_prompt_tokens: int | None
    lex_prompt_tokens: int | None
    control_thoughts_tokens: int | None
    lex_thoughts_tokens: int | None


class _DbCursor(Protocol):
    """Minimal DB-API cursor protocol for strict mypy typing without Any."""

    def execute(self, query: str) -> None:
        """Execute a SQL statement on the database cursor.

        Args:
            query (str): SQL statement text to execute.
        """

    def fetchall(self) -> list[tuple[object, ...]]:
        """Fetch all remaining rows from the executed query.

        Returns:
            list[tuple[object, ...]]: List of result tuples.
        """

    def fetchone(self) -> tuple[object, ...] | None:
        """Fetch the next single row from the executed query.

        Returns:
            tuple[object, ...] | None: Result tuple or ``None`` if exhausted.
        """

    def close(self) -> None:
        """Close the cursor and release server resources."""


class _DbConnection(Protocol):
    """Minimal DB-API connection protocol for strict mypy typing without Any."""

    def cursor(self) -> _DbCursor:
        """Open a new database cursor on this connection.

        Returns:
            _DbCursor: Cursor instance supporting ``execute`` and ``fetchall``.
        """

    def close(self) -> None:
        """Close the database connection."""


class _GenAiCountResp(Protocol):
    """Minimal protocol for ``client.models.count_tokens`` response."""

    @property
    def total_tokens(self) -> int | None:
        """Return total token count computed by the API.

        Returns:
            int | None: Integer token count or ``None``.
        """


class _GenAiUsageMetadata(Protocol):
    """Minimal protocol for ``generate_content`` usage metadata."""

    @property
    def prompt_token_count(self) -> int | None:
        """Return billed prompt token count.

        Returns:
            int | None: Prompt token count or ``None``.
        """

    @property
    def thoughts_token_count(self) -> int | None:
        """Return billed reasoning/thoughts token count.

        Returns:
            int | None: Thoughts token count or ``None``.
        """


class _GenAiGenerateResp(Protocol):
    """Minimal protocol for ``client.models.generate_content`` response."""

    @property
    def usage_metadata(self) -> _GenAiUsageMetadata | None:
        """Return usage metadata for the generation call.

        Returns:
            _GenAiUsageMetadata | None: Metadata object or ``None``.
        """


class _GenAiModels(Protocol):
    """Minimal protocol for ``client.models`` namespace."""

    def count_tokens(self, *, model: str, contents: str) -> _GenAiCountResp:
        """Count tokens synchronously for a model and text payload.

        Args:
            model (str): Target model identifier.
            contents (str): Prompt text to tokenize.

        Returns:
            _GenAiCountResp: Response containing ``total_tokens``.
        """

    def generate_content(
        self,
        *,
        model: str,
        contents: str,
        config: object,
    ) -> _GenAiGenerateResp:
        """Run synchronous single-call content generation.

        Args:
            model (str): Target model identifier.
            contents (str): Prompt text.
            config (object): Generation configuration object.

        Returns:
            _GenAiGenerateResp: Response containing ``usage_metadata``.
        """


class _GenAiClient(Protocol):
    """Minimal protocol for ``google.genai.Client``."""

    @property
    def models(self) -> _GenAiModels:
        """Access the synchronous models API namespace.

        Returns:
            _GenAiModels: Models API namespace.
        """


DEFAULT_HIT_RATES: tuple[float, ...] = (0.0, 0.25, 0.50, 0.75, 0.90, 0.95, 1.0)

COHORT_SNAPSHOTS: tuple[PromptCohortStats, ...] = (
    PromptCohortStats(
        name="all_202_heuristic",
        count=202,
        tokens_before=236015,
        tokens_after=89219,
        delta_tokens=146796,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="nonnull_200_heuristic",
        count=200,
        tokens_before=234098,
        tokens_after=87418,
        delta_tokens=146680,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="clean_181_heuristic",
        count=181,
        tokens_before=207511,
        tokens_after=77440,
        delta_tokens=130071,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="clean_182_heuristic",
        count=182,
        tokens_before=207742,
        tokens_after=77543,
        delta_tokens=130199,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="v4_127_heuristic",
        count=127,
        tokens_before=139921,
        tokens_after=52499,
        delta_tokens=87422,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="v4_26b_cold_126_heuristic",
        count=126,
        tokens_before=139652,
        tokens_after=52268,
        delta_tokens=87384,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="v4_31b_37_heuristic",
        count=37,
        tokens_before=84447,
        tokens_after=21370,
        delta_tokens=63077,
        tokenizer_label="db_1.33x_heuristic",
    ),
    PromptCohortStats(
        name="nonnull_200_gemini_bpe",
        count=200,
        tokens_before=324073,
        tokens_after=133538,
        delta_tokens=190535,
        tokenizer_label="gemini_bpe_count_tokens",
    ),
    PromptCohortStats(
        name="clean_181_gemini_bpe",
        count=181,
        tokens_before=281082,
        tokens_after=115035,
        delta_tokens=166047,
        tokenizer_label="gemini_bpe_count_tokens",
    ),
    PromptCohortStats(
        name="v4_127_gemini_bpe",
        count=127,
        tokens_before=184897,
        tokens_after=77015,
        delta_tokens=107882,
        tokenizer_label="gemini_bpe_count_tokens",
    ),
    PromptCohortStats(
        name="v4_26b_cold_126_gemini_bpe",
        count=126,
        tokens_before=184647,
        tokens_after=76782,
        delta_tokens=107865,
        tokenizer_label="gemini_bpe_count_tokens",
    ),
    PromptCohortStats(
        name="v4_31b_37_gemini_bpe",
        count=37,
        tokens_before=112293,
        tokens_after=32212,
        delta_tokens=80081,
        tokenizer_label="gemini_bpe_count_tokens",
    ),
)

LOCAL_ANALOG_SNAPSHOTS: tuple[LocalEnergyAnalog, ...] = (
    LocalEnergyAnalog(
        name="gemma4_26b_prefill_only",
        model_name="gemma4:26b",
        regime="prefill_only",
        nvml_trials=3220,
        repos=127,
        gemma_tokens_before=1766.667701863354,
        gemma_tokens_after=660.6366459627329,
        gemma_delta_tokens=1106.0310559006211,
        gemini_bpe_delta_tokens=1106.71,
        joules_before=354.1408385093167,
        joules_after=178.66008074534176,
        delta_joules=175.48075776397494,
        prefill_delta_joules=153.06445962732957,
        pue=1.3,
    ),
    LocalEnergyAnalog(
        name="gemma4_26b_cold",
        model_name="gemma4:26b",
        regime="cold",
        nvml_trials=3210,
        repos=126,
        gemma_tokens_before=1771.258566978193,
        gemma_tokens_after=661.8348909657321,
        gemma_delta_tokens=1109.423676012461,
        gemini_bpe_delta_tokens=1110.11,
        joules_before=526.146230529595,
        joules_after=401.6124797507788,
        delta_joules=124.5337507788162,
        prefill_delta_joules=76.52753894081004,
        pue=1.3,
    ),
    LocalEnergyAnalog(
        name="gemma4_31b_prefill_only",
        model_name="gemma4:31b",
        regime="prefill_only",
        nvml_trials=370,
        repos=37,
        gemma_tokens_before=3079.135135135135,
        gemma_tokens_after=913.2972972972973,
        gemma_delta_tokens=2165.837837837838,
        gemini_bpe_delta_tokens=80081.0 / 37.0,
        joules_before=1281.5859459459464,
        joules_after=453.71913513513516,
        delta_joules=827.8668108108112,
        prefill_delta_joules=778.6462702702693,
        pue=1.3,
    ),
    LocalEnergyAnalog(
        name="gemma4_31b_cold",
        model_name="gemma4:31b",
        regime="cold",
        nvml_trials=370,
        repos=37,
        gemma_tokens_before=3079.135135135135,
        gemma_tokens_after=913.2972972972973,
        gemma_delta_tokens=2165.837837837838,
        gemini_bpe_delta_tokens=80081.0 / 37.0,
        joules_before=2129.670756756757,
        joules_after=1281.988972972973,
        delta_joules=847.681783783784,
        prefill_delta_joules=737.3716756756754,
        pue=1.3,
    ),
    LocalEnergyAnalog(
        name="v4_pooled_prefill_only",
        model_name="v4_pooled",
        regime="prefill_only",
        nvml_trials=3590,
        repos=127,
        gemma_tokens_before=1901.9359331476323,
        gemma_tokens_after=686.6768802228412,
        gemma_delta_tokens=1215.259052924791,
        gemini_bpe_delta_tokens=1215.72,
        joules_before=449.72710306406685,
        joules_after=207.0087855153206,
        delta_joules=242.71831754874625,
        prefill_delta_joules=217.53946518105903,
        pue=1.3,
    ),
    LocalEnergyAnalog(
        name="v4_pooled_cold",
        model_name="v4_pooled",
        regime="cold",
        nvml_trials=3580,
        repos=126,
        gemma_tokens_before=1906.4301675977654,
        gemma_tokens_after=687.8240223463687,
        gemma_delta_tokens=1218.6061452513966,
        gemini_bpe_delta_tokens=1219.07,
        joules_before=691.8736256983249,
        joules_after=492.6011117318437,
        delta_joules=199.2725139664812,
        prefill_delta_joules=144.82707262569815,
        pue=1.3,
    ),
    LocalEnergyAnalog(
        name="v4_ols_slope_per_1k",
        model_name="v4_ols_causal",
        regime="cold_slope_per_1k",
        nvml_trials=343,
        repos=126,
        gemma_tokens_before=1000.0,
        gemma_tokens_after=0.0,
        gemma_delta_tokens=1000.0,
        gemini_bpe_delta_tokens=1000.0,
        joules_before=107.97,
        joules_after=0.0,
        delta_joules=107.97,
        prefill_delta_joules=107.97,
        pue=1.3,
    ),
)

PRICING_TIERS: tuple[CloudPricingTier, ...] = (
    CloudPricingTier(
        name="Gemini Titanium (Priority, Non-global)",
        endpoint="non-global",
        input_per_1m=11.88,
        cache_read_per_1m=0.594,
        cache_discount=0.95,
        cache_write_per_1m=14.85,
        output_per_1m=59.40,
    ),
    CloudPricingTier(
        name="Gemini Titanium (Priority, Global)",
        endpoint="global",
        input_per_1m=10.80,
        cache_read_per_1m=0.54,
        cache_discount=0.95,
        cache_write_per_1m=13.50,
        output_per_1m=54.00,
    ),
    CloudPricingTier(
        name="Gemini Titanium (Standard, Non-global)",
        endpoint="non-global",
        input_per_1m=6.60,
        cache_read_per_1m=0.33,
        cache_discount=0.95,
        cache_write_per_1m=8.25,
        output_per_1m=33.00,
    ),
    CloudPricingTier(
        name="Gemini Titanium (Standard, Global)",
        endpoint="global",
        input_per_1m=6.00,
        cache_read_per_1m=0.30,
        cache_discount=0.95,
        cache_write_per_1m=7.50,
        output_per_1m=30.00,
    ),
    CloudPricingTier(
        name="Gemini 4 Carbon (Priority, Non-global)",
        endpoint="non-global",
        input_per_1m=7.92,
        cache_read_per_1m=0.396,
        cache_discount=0.95,
        cache_write_per_1m=9.90,
        output_per_1m=39.60,
    ),
    CloudPricingTier(
        name="Gemini 4 Carbon (Priority, Global)",
        endpoint="global",
        input_per_1m=7.20,
        cache_read_per_1m=0.36,
        cache_discount=0.95,
        cache_write_per_1m=9.00,
        output_per_1m=36.00,
    ),
    CloudPricingTier(
        name="Gemini 4 Carbon (Standard, Non-global)",
        endpoint="non-global",
        input_per_1m=4.40,
        cache_read_per_1m=0.22,
        cache_discount=0.95,
        cache_write_per_1m=5.50,
        output_per_1m=22.00,
    ),
    CloudPricingTier(
        name="Gemini 4 Carbon (Standard, Global)",
        endpoint="global",
        input_per_1m=4.00,
        cache_read_per_1m=0.20,
        cache_discount=0.95,
        cache_write_per_1m=5.00,
        output_per_1m=20.00,
    ),
    CloudPricingTier(
        name="Gemini 3.1 Pro Preview (Standard, Global >200K)",
        endpoint="global",
        input_per_1m=4.00,
        cache_read_per_1m=0.40,
        cache_discount=0.90,
        cache_write_per_1m=None,
        output_per_1m=18.00,
    ),
    CloudPricingTier(
        name="Gemini 4 Neon (Standard, Global)",
        endpoint="global",
        input_per_1m=3.00,
        cache_read_per_1m=0.15,
        cache_discount=0.95,
        cache_write_per_1m=3.75,
        output_per_1m=15.00,
    ),
)

COHORT_BY_NAME: MappingProxyType[str, PromptCohortStats] = MappingProxyType(
    {cohort.name: cohort for cohort in COHORT_SNAPSHOTS}
)
ANALOG_BY_NAME: MappingProxyType[str, LocalEnergyAnalog] = MappingProxyType(
    {analog.name: analog for analog in LOCAL_ANALOG_SNAPSHOTS}
)
TIER_BY_NAME: MappingProxyType[str, CloudPricingTier] = MappingProxyType(
    {tier.name: tier for tier in PRICING_TIERS}
)

_SAMPLE_CONTROL_PROMPT: str = (
    "You are a helpful AI assistant. Carefully analyze the incoming codebase "
    "context, summarize all safety invariants, and output strict JSON."
)
_SAMPLE_LEX_PROMPT: str = (
    "ROLE: Safety Auditor.\nTASK: Summarize invariants.\nFORMAT: JSON."
)


def effective_input_price(
    base_price_per_1m: float,
    cache_hit_rate: float,
    cache_discount: float,
    *,
    include_write_surcharge: bool = False,
) -> float:
    """Compute effective cloud input price per 1M tokens at a cache-hit rate.

    Args:
        base_price_per_1m (float): Published uncached input USD per 1M tokens.
        cache_hit_rate (float): Fraction of input prefix served from cache in
            ``[0.0, 1.0]``.
        cache_discount (float): Cache-read discount fraction in ``[0.0, 1.0)``.
        include_write_surcharge (bool): If True, amortize the ``1.25x``
            cache-write surcharge across misses (``h == 0`` opts out at ``1.0x``).

    Returns:
        float: Effective input rate in USD per 1M tokens.

    Raises:
        ValueError: If ``base_price_per_1m <= 0.0``, ``cache_hit_rate`` is
            outside ``[0.0, 1.0]``, or ``cache_discount`` is outside ``[0.0, 1.0)``.
    """
    if not math.isfinite(base_price_per_1m) or base_price_per_1m <= 0.0:
        raise ValueError(f"base_price_per_1m must be > 0.0, got {base_price_per_1m}")
    if not math.isfinite(cache_hit_rate) or not (0.0 <= cache_hit_rate <= 1.0):
        raise ValueError(f"cache_hit_rate must be in [0.0, 1.0], got {cache_hit_rate}")
    if not math.isfinite(cache_discount) or not (0.0 <= cache_discount < 1.0):
        raise ValueError(f"cache_discount must be in [0.0, 1.0), got {cache_discount}")

    if not include_write_surcharge:
        return base_price_per_1m * (1.0 - cache_hit_rate * cache_discount)
    if cache_hit_rate == 0.0:
        return base_price_per_1m
    return base_price_per_1m * (
        1.25 * (1.0 - cache_hit_rate) + cache_hit_rate * (1.0 - cache_discount)
    )


def tokens_per_dollar(eff_price_per_1m: float) -> float:
    """Compute saved or purchased input tokens per USD 1.00.

    Args:
        eff_price_per_1m (float): Effective input price in USD per 1M tokens.

    Returns:
        float: Number of input tokens corresponding to USD 1.00.

    Raises:
        ValueError: If ``eff_price_per_1m <= 0.0`` or non-finite.
    """
    if not math.isfinite(eff_price_per_1m) or eff_price_per_1m <= 0.0:
        raise ValueError(f"eff_price_per_1m must be > 0.0, got {eff_price_per_1m}")
    return 1_000_000.0 / eff_price_per_1m


def cloud_savings_per_1m_calls(delta_tokens: float, eff_price_per_1m: float) -> float:
    """Compute cloud input USD saved across 1,000,000 calls.

    Since ``1,000,000 * delta_tokens / 1,000,000 == delta_tokens``, this equals
    ``delta_tokens * eff_price_per_1m``.

    Args:
        delta_tokens (float): Mean input tokens saved per call.
        eff_price_per_1m (float): Effective input price in USD per 1M tokens.

    Returns:
        float: Cloud input savings in USD per 1M calls.

    Raises:
        ValueError: If ``eff_price_per_1m <= 0.0`` or inputs are non-finite.
    """
    if not math.isfinite(delta_tokens):
        raise ValueError(f"delta_tokens must be finite, got {delta_tokens}")
    if not math.isfinite(eff_price_per_1m) or eff_price_per_1m <= 0.0:
        raise ValueError(f"eff_price_per_1m must be > 0.0, got {eff_price_per_1m}")
    return delta_tokens * eff_price_per_1m


def dc_kwh_per_1m_calls(
    delta_joules: float,
    *,
    pue: float = 1.3,
    local_warm_hit_rate: float = 0.0,
) -> float:
    """Compute datacenter wall-equivalent kWh saved per 1,000,000 local calls.

    Args:
        delta_joules (float): Bare-metal NVML Joules saved per call.
        pue (float): Datacenter Power Usage Effectiveness multiplier (``> 0.0``).
        local_warm_hit_rate (float): Local KV-prefix cache-hit fraction in
            ``[0.0, 1.0]`` attenuating marginal prefill energy.

    Returns:
        float: Datacenter wall-equivalent electricity saved in kWh per 1M calls.

    Raises:
        ValueError: If ``pue <= 0.0`` or ``local_warm_hit_rate`` is outside
            ``[0.0, 1.0]``.
    """
    if not math.isfinite(delta_joules):
        raise ValueError(f"delta_joules must be finite, got {delta_joules}")
    if not math.isfinite(pue) or pue <= 0.0:
        raise ValueError(f"pue must be > 0.0, got {pue}")
    if not math.isfinite(local_warm_hit_rate) or not (0.0 <= local_warm_hit_rate <= 1.0):
        raise ValueError(
            f"local_warm_hit_rate must be in [0.0, 1.0], got {local_warm_hit_rate}"
        )
    return (1.0 - local_warm_hit_rate) * (delta_joules / 3.6) * pue


def compute_attenuation_schedule(
    delta_tokens: float,
    tier: CloudPricingTier,
    hit_rates: tuple[float, ...] = DEFAULT_HIT_RATES,
    *,
    include_write_surcharge: bool = False,
) -> list[AttenuatedExchangeRow]:
    """Compute cloud price and USD-savings schedule across cache-hit rates.

    Energy-exchange fields (``dc_kwh_per_1m_calls``, ``usd_per_dc_kwh``, and
    ``kj_nvml_per_usd``) remain ``0.0`` when no local silicon analog is bound.

    Args:
        delta_tokens (float): Mean input tokens saved per call.
        tier (CloudPricingTier): Target cloud pricing tier specification.
        hit_rates (tuple[float, ...]): Cache-hit fractions to evaluate.
        include_write_surcharge (bool): Whether to apply the ``1.25x`` write fee.

    Returns:
        list[AttenuatedExchangeRow]: Ordered attenuation schedule rows.
    """
    rows: list[AttenuatedExchangeRow] = []
    for hit_rate in hit_rates:
        eff = effective_input_price(
            tier.input_per_1m,
            hit_rate,
            tier.cache_discount,
            include_write_surcharge=include_write_surcharge,
        )
        tpd = tokens_per_dollar(eff)
        usd_saved = cloud_savings_per_1m_calls(delta_tokens, eff)
        rows.append(
            AttenuatedExchangeRow(
                cache_hit_rate=hit_rate,
                effective_input_per_1m=eff,
                tokens_per_dollar=tpd,
                usd_saved_per_1m_calls=usd_saved,
                dc_kwh_per_1m_calls=0.0,
                usd_per_dc_kwh=0.0,
                kj_nvml_per_usd=0.0,
            )
        )
    return rows


def compute_exchange_schedule(
    analog: LocalEnergyAnalog,
    tier: CloudPricingTier,
    hit_rates: tuple[float, ...] = DEFAULT_HIT_RATES,
    *,
    local_warm_hit_rate: float = 0.0,
    include_write_surcharge: bool = False,
) -> list[AttenuatedExchangeRow]:
    """Compute cloud-to-silicon exchange rates across cache-hit attenuation.

    When ``local_warm_hit_rate == 1.0`` or ``dc_kwh_per_1m_calls <= 0.0``, both
    ``usd_per_dc_kwh`` and ``kj_nvml_per_usd`` safely guard to ``0.0``.

    Args:
        analog (LocalEnergyAnalog): Matched local NVML + Gemini BPE analog.
        tier (CloudPricingTier): Target cloud pricing tier specification.
        hit_rates (tuple[float, ...]): Cloud cache-hit fractions to evaluate.
        local_warm_hit_rate (float): Local warm-prefix hit fraction in ``[0.0, 1.0]``.
        include_write_surcharge (bool): Whether to apply the ``1.25x`` write fee.

    Returns:
        list[AttenuatedExchangeRow]: Exchange-rate rows across ``hit_rates``.
    """
    dc_kwh = dc_kwh_per_1m_calls(
        analog.delta_joules,
        pue=analog.pue,
        local_warm_hit_rate=local_warm_hit_rate,
    )
    rows: list[AttenuatedExchangeRow] = []
    for hit_rate in hit_rates:
        eff = effective_input_price(
            tier.input_per_1m,
            hit_rate,
            tier.cache_discount,
            include_write_surcharge=include_write_surcharge,
        )
        tpd = tokens_per_dollar(eff)
        usd_saved = cloud_savings_per_1m_calls(analog.gemini_bpe_delta_tokens, eff)
        usd_per_kwh = (usd_saved / dc_kwh) if dc_kwh > 0.0 else 0.0
        kj_nvml_per_usd = (
            ((1.0 - local_warm_hit_rate) * analog.delta_joules * 1000.0 / usd_saved)
            if (dc_kwh > 0.0 and usd_saved > 0.0)
            else 0.0
        )
        rows.append(
            AttenuatedExchangeRow(
                cache_hit_rate=hit_rate,
                effective_input_per_1m=eff,
                tokens_per_dollar=tpd,
                usd_saved_per_1m_calls=usd_saved,
                dc_kwh_per_1m_calls=dc_kwh,
                usd_per_dc_kwh=usd_per_kwh,
                kj_nvml_per_usd=kj_nvml_per_usd,
            )
        )
    return rows


def _to_int(val: object) -> int:
    """Convert a database cell value to ``int``.

    Args:
        val (object): Raw cell value.

    Returns:
        int: Parsed integer value.
    """
    return int(str(val))


def _to_float(val: object) -> float:
    """Convert a database cell value to ``float``.

    Args:
        val (object): Raw cell value.

    Returns:
        float: Parsed floating-point value.
    """
    return float(str(val))


def verify_pg_snapshots(pg_dsn: str) -> PgCrossCheckResult:
    """Cross-check offline snapshot constants against live PostgreSQL ``lex_telemetry``.

    Lazily imports ``psycopg2`` so offline callers and CI require zero database
    drivers.

    Args:
        pg_dsn (str): PostgreSQL connection string for ``lex_telemetry``.

    Returns:
        PgCrossCheckResult: Exact discrepancy audit across heuristic cohorts and
        NVML silicon analogs.
    """
    import psycopg2

    cohort_sql = (
        "WITH cohorts AS ("
        " SELECT 'all_202_heuristic' AS c, tokens_before, tokens_after FROM prompt_defects"
        " UNION ALL"
        " SELECT 'nonnull_200_heuristic', tokens_before, tokens_after FROM prompt_defects"
        " WHERE non_dense_text IS NOT NULL AND compacted_text IS NOT NULL"
        " UNION ALL"
        " SELECT 'clean_181_heuristic', tokens_before, tokens_after FROM prompt_defects"
        " WHERE words_before > 0 AND (words_after::float / words_before) BETWEEN 0.14 AND 0.99"
        " AND non_dense_text IS NOT NULL"
        " UNION ALL"
        " SELECT 'clean_182_heuristic', tokens_before, tokens_after FROM prompt_defects"
        " WHERE words_before > 0 AND (words_after::float / words_before) BETWEEN 0.14 AND 0.99"
        " UNION ALL"
        " SELECT 'v4_127_heuristic', tokens_before, tokens_after FROM prompt_defects"
        " WHERE defect_id IN (SELECT DISTINCT defect_id FROM silicon_runs WHERE schema_version = 4)"
        " UNION ALL"
        " SELECT 'v4_26b_cold_126_heuristic', tokens_before, tokens_after FROM prompt_defects"
        " WHERE defect_id IN (SELECT DISTINCT defect_id FROM silicon_runs"
        " WHERE schema_version = 4 AND model_name='gemma4:26b' AND cache_mode='cold')"
        " UNION ALL"
        " SELECT 'v4_31b_37_heuristic', tokens_before, tokens_after FROM prompt_defects"
        " WHERE defect_id IN (SELECT DISTINCT defect_id FROM silicon_runs"
        " WHERE schema_version = 4 AND model_name='gemma4:31b')"
        ") SELECT c, COUNT(*), SUM(tokens_before), SUM(tokens_after),"
        " SUM(tokens_before - tokens_after) FROM cohorts GROUP BY c ORDER BY c;"
    )
    nvml_sql = (
        "SELECT COALESCE(model_name, 'v4_pooled') || '_' || cache_mode AS k,"
        " COUNT(*), COUNT(DISTINCT defect_id),"
        " AVG(prompt_tokens) FILTER (WHERE arm='Control_ABAB'),"
        " AVG(prompt_tokens) FILTER (WHERE arm='LEX_ABAB'),"
        " AVG(joules) FILTER (WHERE arm='Control_ABAB'),"
        " AVG(joules) FILTER (WHERE arm='LEX_ABAB'),"
        " AVG(prefill_joules) FILTER (WHERE arm='Control_ABAB' AND prefill_joules > 0),"
        " AVG(prefill_joules) FILTER (WHERE arm='LEX_ABAB' AND prefill_joules > 0)"
        " FROM silicon_runs WHERE schema_version = 4 AND joules > 0"
        " AND cache_mode IN ('prefill_only', 'cold')"
        " GROUP BY GROUPING SETS ((model_name, cache_mode), (cache_mode))"
        " ORDER BY k;"
    )

    conn: _DbConnection = psycopg2.connect(pg_dsn)
    diffs: list[str] = []
    cohorts_checked = 0
    analogs_checked = 0
    try:
        cur = conn.cursor()
        try:
            cur.execute(cohort_sql)
            for row in cur.fetchall():
                name = str(row[0])
                snap = COHORT_BY_NAME.get(name)
                if snap is None:
                    diffs.append(f"Missing offline cohort snapshot: {name}")
                    continue
                cohorts_checked += 1
                live_vals = (_to_int(row[1]), _to_int(row[2]), _to_int(row[3]), _to_int(row[4]))
                snap_vals = (snap.count, snap.tokens_before, snap.tokens_after, snap.delta_tokens)
                if live_vals != snap_vals:
                    diffs.append(f"{name}: live={live_vals} != snapshot={snap_vals}")

            cur.execute(nvml_sql)
            for row in cur.fetchall():
                raw_key = str(row[0]).replace(":", "_")
                snap_analog = ANALOG_BY_NAME.get(raw_key)
                if snap_analog is None:
                    diffs.append(f"Missing offline analog snapshot: {raw_key}")
                    continue
                analogs_checked += 1
                c_ptok, l_ptok = _to_float(row[3]), _to_float(row[4])
                c_j, l_j = _to_float(row[5]), _to_float(row[6])
                c_pj, l_pj = _to_float(row[7]), _to_float(row[8])
                checks = (
                    ("nvml_trials", float(_to_int(row[1])), float(snap_analog.nvml_trials)),
                    ("repos", float(_to_int(row[2])), float(snap_analog.repos)),
                    ("gemma_tokens_before", c_ptok, snap_analog.gemma_tokens_before),
                    ("gemma_tokens_after", l_ptok, snap_analog.gemma_tokens_after),
                    ("joules_before", c_j, snap_analog.joules_before),
                    ("joules_after", l_j, snap_analog.joules_after),
                    ("delta_joules", c_j - l_j, snap_analog.delta_joules),
                    ("prefill_delta_joules", c_pj - l_pj, snap_analog.prefill_delta_joules),
                )
                for field_name, live_v, snap_v in checks:
                    if not math.isclose(live_v, snap_v, rel_tol=1e-9, abs_tol=1e-9):
                        diffs.append(f"{raw_key}.{field_name}: live={live_v} != snapshot={snap_v}")
        finally:
            cur.close()
    finally:
        conn.close()

    return PgCrossCheckResult(
        matched=(len(diffs) == 0),
        cohorts_checked=cohorts_checked,
        analogs_checked=analogs_checked,
        diffs=tuple(diffs),
    )


def _fetch_probe_texts(pg_dsn: str | None) -> tuple[str, str]:
    """Load Control and LEX texts for live Vertex probing (with safe built-in fallback).

    Args:
        pg_dsn (str | None): Optional PostgreSQL DSN to load ``defect_id = 3``.

    Returns:
        tuple[str, str]: ``(control_text, lex_text)`` pair.
    """
    if not pg_dsn:
        return (_SAMPLE_CONTROL_PROMPT, _SAMPLE_LEX_PROMPT)

    import psycopg2

    conn: _DbConnection = psycopg2.connect(pg_dsn)
    try:
        cur = conn.cursor()
        try:
            cur.execute(
                "SELECT non_dense_text, compacted_text FROM prompt_defects WHERE defect_id = 3;"
            )
            row = cur.fetchone()
            if row is not None and row[0] is not None and row[1] is not None:
                return (str(row[0]), str(row[1]))
        finally:
            cur.close()
    finally:
        conn.close()
    return (_SAMPLE_CONTROL_PROMPT, _SAMPLE_LEX_PROMPT)


def run_vertex_probe(
    *,
    model: str,
    probe_generate: bool,
    pg_dsn: str | None = None,
) -> VertexProbeResult:
    """Run a non-batch Vertex / Gemini ``count_tokens`` or single-pair probe.

    Reads ``GOOGLE_CLOUD_PROJECT`` and ``GOOGLE_CLOUD_LOCATION`` from environment
    variables and imports ``google.genai`` lazily.

    Args:
        model (str): Target Vertex Gemini model name.
        probe_generate (bool): When True, also execute 1 Control + 1 LEX
            synchronous ``generate_content`` call (``max_output_tokens=32``).
        pg_dsn (str | None): Optional PostgreSQL DSN to pull ``defect_id = 3``.

    Returns:
        VertexProbeResult: Token count and optional ``usage_metadata`` comparison.

    Raises:
        RuntimeError: If ``GOOGLE_CLOUD_PROJECT`` is unset or empty.
    """
    project = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    if not project:
        raise RuntimeError(
            "GOOGLE_CLOUD_PROJECT environment variable must be set for Vertex probes."
        )
    location = os.environ.get("GOOGLE_CLOUD_LOCATION", "global").strip() or "global"

    from google import genai
    from google.genai import types

    client: _GenAiClient = genai.Client(vertexai=True, project=project, location=location)
    ctrl_text, lex_text = _fetch_probe_texts(pg_dsn)

    ctrl_cnt = client.models.count_tokens(model=model, contents=ctrl_text).total_tokens
    lex_cnt = client.models.count_tokens(model=model, contents=lex_text).total_tokens
    c_tok = int(ctrl_cnt) if ctrl_cnt is not None else 0
    l_tok = int(lex_cnt) if lex_cnt is not None else 0

    if not probe_generate:
        return VertexProbeResult(
            mode="count_tokens",
            model=model,
            location=location,
            control_count_tokens=c_tok,
            lex_count_tokens=l_tok,
            control_prompt_tokens=None,
            lex_prompt_tokens=None,
            control_thoughts_tokens=None,
            lex_thoughts_tokens=None,
        )

    cfg = types.GenerateContentConfig(max_output_tokens=32, temperature=0.0)
    ctrl_gen = client.models.generate_content(model=model, contents=ctrl_text, config=cfg)
    lex_gen = client.models.generate_content(model=model, contents=lex_text, config=cfg)
    ctrl_meta = ctrl_gen.usage_metadata
    lex_meta = lex_gen.usage_metadata
    return VertexProbeResult(
        mode="probe_pair",
        model=model,
        location=location,
        control_count_tokens=c_tok,
        lex_count_tokens=l_tok,
        control_prompt_tokens=(ctrl_meta.prompt_token_count if ctrl_meta is not None else None),
        lex_prompt_tokens=(lex_meta.prompt_token_count if lex_meta is not None else None),
        control_thoughts_tokens=(
            ctrl_meta.thoughts_token_count if ctrl_meta is not None else None
        ),
        lex_thoughts_tokens=(lex_meta.thoughts_token_count if lex_meta is not None else None),
    )


def format_report_text() -> str:
    """Format deterministic offline Appendix B tables in plain ASCII.

    Returns:
        str: Multi-section human-readable report matching Appendix B tables.
    """
    lines: list[str] = []
    carbon_std = TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
    carbon_pri = TIER_BY_NAME["Gemini 4 Carbon (Priority, Non-global)"]
    tit_std = TIER_BY_NAME["Gemini Titanium (Standard, Global)"]
    tit_pri = TIER_BY_NAME["Gemini Titanium (Priority, Non-global)"]
    headline_tiers = (carbon_std, tit_std, carbon_pri, tit_pri)

    lines.append("=== 1. Cohort Token Census & Headline $/1M Calls (h=0% -> h=100%) ===")
    lines.append(
        f"{'Cohort':<28} {'N':>4} {'Cut Tok':>9} {'Mean Cut':>9} {'% Cut':>7}"
        f" {'CarbonStd $4':>16} {'TitPriReg $11.88':>18}"
    )
    for cohort in COHORT_SNAPSHOTS:
        c0 = cloud_savings_per_1m_calls(cohort.mean_delta_tokens, carbon_std.input_per_1m)
        c1 = cloud_savings_per_1m_calls(
            cohort.mean_delta_tokens,
            effective_input_price(carbon_std.input_per_1m, 1.0, carbon_std.cache_discount),
        )
        t0 = cloud_savings_per_1m_calls(cohort.mean_delta_tokens, tit_pri.input_per_1m)
        t1 = cloud_savings_per_1m_calls(
            cohort.mean_delta_tokens,
            effective_input_price(tit_pri.input_per_1m, 1.0, tit_pri.cache_discount),
        )
        lines.append(
            f"{cohort.name:<28} {cohort.count:>4d} {cohort.delta_tokens:>9d}"
            f" {cohort.mean_delta_tokens:>9.2f} {cohort.pct_cut:>6.2f}%"
            f" ${c0:>7.2f}->${c1:<6.2f} ${t0:>8.2f}->${t1:<7.2f}"
        )

    lines.append("")
    lines.append("=== 2. Official 2026-12-30 Pricing Tiers & Uncached tokens/$ ===")
    lines.append(
        f"{'Tier':<48} {'Input':>7} {'Read':>7} {'Disc':>5} {'Write':>7} {'Out':>7} {'tok/$ (h=0)':>12}"
    )
    for tier in PRICING_TIERS:
        write_s = f"${tier.cache_write_per_1m:>5.2f}" if tier.cache_write_per_1m else "  N/A "
        tpd = tokens_per_dollar(tier.input_per_1m)
        lines.append(
            f"{tier.name:<48} ${tier.input_per_1m:>5.2f} ${tier.cache_read_per_1m:>5.3f}"
            f" {tier.cache_discount * 100:>4.0f}% {write_s} ${tier.output_per_1m:>5.2f}"
            f" {tpd:>11,.0f}"
        )

    clean_181 = COHORT_BY_NAME["clean_181_gemini_bpe"]
    lines.append("")
    lines.append(
        "=== 3. Attenuation Schedule: clean_181_gemini_bpe "
        f"({clean_181.mean_delta_tokens:.2f} tok/call) ==="
    )
    for tier in headline_tiers:
        lines.append(f"-- {tier.name} (base=${tier.input_per_1m:.2f}/1M) --")
        sched_impl = compute_attenuation_schedule(clean_181.mean_delta_tokens, tier)
        sched_write = compute_attenuation_schedule(
            clean_181.mean_delta_tokens,
            tier,
            include_write_surcharge=True,
        )
        lines.append(
            f"{'Hit%':>6} {'P_eff(Impl)':>12} {'tok/$ (Impl)':>13} {'$/1M (Impl)':>12}"
            f" {'P_eff(1.25xW)':>14} {'$/1M (1.25xW)':>14}"
        )
        for ri, rw in zip(sched_impl, sched_write, strict=True):
            lines.append(
                f"{ri.cache_hit_rate * 100:>5.0f}% ${ri.effective_input_per_1m:>10.4f}"
                f" {ri.tokens_per_dollar:>13,.0f} ${ri.usd_saved_per_1m_calls:>10.2f}"
                f" ${rw.effective_input_per_1m:>12.4f} ${rw.usd_saved_per_1m_calls:>12.2f}"
            )

    lines.append("")
    lines.append("=== 4. Local Silicon Energy Analogs (V4 NVML, PUE=1.3) ===")
    lines.append(
        f"{'Analog':<26} {'NVML':>5} {'Gemma dTok':>11} {'GemBPE dTok':>12}"
        f" {'Delta J':>9} {'DC kWh/1M':>10}"
    )
    for analog in LOCAL_ANALOG_SNAPSHOTS:
        kwh = dc_kwh_per_1m_calls(analog.delta_joules, pue=analog.pue)
        lines.append(
            f"{analog.name:<26} {analog.nvml_trials:>5d} {analog.gemma_delta_tokens:>11.2f}"
            f" {analog.gemini_bpe_delta_tokens:>12.2f} {analog.delta_joules:>9.2f}"
            f" {kwh:>10.2f}"
        )

    lines.append("")
    lines.append("=== 5. Attenuated Cloud-to-Silicon Variable Exchange Rate (h=0%, 50%, 90%, 100%) ===")
    exchange_analogs = (
        ANALOG_BY_NAME["gemma4_26b_prefill_only"],
        ANALOG_BY_NAME["gemma4_26b_cold"],
        ANALOG_BY_NAME["gemma4_31b_prefill_only"],
        ANALOG_BY_NAME["gemma4_31b_cold"],
        ANALOG_BY_NAME["v4_ols_slope_per_1k"],
    )
    exchange_hits = (0.0, 0.50, 0.90, 1.0)
    for analog in exchange_analogs:
        for tier in (carbon_std, tit_pri):
            rows = compute_exchange_schedule(analog, tier, hit_rates=exchange_hits)
            r0, r50, r90, r100 = rows[0], rows[1], rows[2], rows[3]
            lines.append(
                f"{analog.name:<24} | {tier.name:<38} | "
                f"h=0%: ${r0.usd_per_dc_kwh:>6.2f}/kWh ({r0.kj_nvml_per_usd:>5.1f} kJ/$) | "
                f"h=50%: ${r50.usd_per_dc_kwh:>6.2f}/kWh ({r50.kj_nvml_per_usd:>5.1f} kJ/$) | "
                f"h=90%: ${r90.usd_per_dc_kwh:>5.2f}/kWh ({r90.kj_nvml_per_usd:>5.1f} kJ/$) | "
                f"h=100%: ${r100.usd_per_dc_kwh:>5.2f}/kWh ({r100.kj_nvml_per_usd:>6.1f} kJ/$)"
            )
    return "\n".join(lines)


def build_json_payload(
    *,
    pg_check: PgCrossCheckResult | None = None,
    vertex_probe: VertexProbeResult | None = None,
) -> dict[str, object]:
    """Assemble deterministic JSON-serializable report payload.

    Args:
        pg_check (PgCrossCheckResult | None): Optional live PostgreSQL audit.
        vertex_probe (VertexProbeResult | None): Optional live Vertex probe.

    Returns:
        dict[str, object]: Structured report dictionary ready for ``json.dumps``.
    """
    clean_181 = COHORT_BY_NAME["clean_181_gemini_bpe"]
    attenuation: dict[str, list[dict[str, float]]] = {}
    for tier in PRICING_TIERS:
        attenuation[tier.name] = [
            asdict(r) for r in compute_attenuation_schedule(clean_181.mean_delta_tokens, tier)
        ]

    exchanges: dict[str, dict[str, list[dict[str, float]]]] = {}
    for analog in LOCAL_ANALOG_SNAPSHOTS:
        per_tier: dict[str, list[dict[str, float]]] = {}
        for tier in PRICING_TIERS:
            per_tier[tier.name] = [asdict(r) for r in compute_exchange_schedule(analog, tier)]
        exchanges[analog.name] = per_tier

    payload: dict[str, object] = {
        "cohorts": [asdict(c) for c in COHORT_SNAPSHOTS],
        "pricing_tiers": [asdict(t) for t in PRICING_TIERS],
        "local_analogs": [asdict(a) for a in LOCAL_ANALOG_SNAPSHOTS],
        "clean_181_attenuation": attenuation,
        "exchange_schedules": exchanges,
    }
    if pg_check is not None:
        payload["pg_cross_check"] = asdict(pg_check)
    if vertex_probe is not None:
        payload["vertex_probe"] = asdict(vertex_probe)
    return payload


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for the financial appendix calculator.

    Args:
        argv (list[str] | None): Optional argument vector override.

    Returns:
        argparse.Namespace: Parsed CLI flags.
    """
    parser = argparse.ArgumentParser(
        description="Compute Appendix B financial economics and silicon exchange tables."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit full deterministic schedule as JSON instead of ASCII tables.",
    )
    parser.add_argument(
        "--pg-dsn",
        type=str,
        default=None,
        help="Optional PostgreSQL DSN to cross-check live lex_telemetry snapshots.",
    )
    parser.add_argument(
        "--vertex-count-tokens",
        action="store_true",
        help="Run optional synchronous Vertex count_tokens probe (uses GOOGLE_CLOUD_PROJECT).",
    )
    parser.add_argument(
        "--vertex-probe-pair",
        action="store_true",
        help="Run optional 1-pair synchronous generate_content usage_metadata probe.",
    )
    parser.add_argument(
        "--vertex-model",
        type=str,
        default="gemini-4-carbon",
        help="Target Vertex/Gemini model for optional live probes (default: gemini-4-carbon).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Execute CLI entrypoint for offline tables and optional live cross-checks.

    Args:
        argv (list[str] | None): Optional argument list for testing.

    Returns:
        int: Process exit code (``0`` on success, non-zero on validation/probe errors).
    """
    args = _parse_args(argv)
    pg_check: PgCrossCheckResult | None = None
    vertex_probe: VertexProbeResult | None = None

    if args.pg_dsn:
        pg_check = verify_pg_snapshots(args.pg_dsn)

    if args.vertex_count_tokens or args.vertex_probe_pair:
        try:
            vertex_probe = run_vertex_probe(
                model=args.vertex_model,
                probe_generate=bool(args.vertex_probe_pair),
                pg_dsn=args.pg_dsn,
            )
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    if args.json:
        print(json.dumps(build_json_payload(pg_check=pg_check, vertex_probe=vertex_probe), indent=2))
    else:
        print(format_report_text())
        if pg_check is not None:
            status = "MATCH" if pg_check.matched else "MISMATCH"
            print(
                f"\n[PostgreSQL Cross-Check: {status} | "
                f"cohorts={pg_check.cohorts_checked}, analogs={pg_check.analogs_checked}]"
            )
            for diff in pg_check.diffs:
                print(f"  DIFF: {diff}", file=sys.stderr)
        if vertex_probe is not None:
            print(
                f"\n[Vertex Probe ({vertex_probe.mode}) | model={vertex_probe.model} | "
                f"location={vertex_probe.location}]"
            )
            print(
                f"  count_tokens: Control={vertex_probe.control_count_tokens}, "
                f"LEX={vertex_probe.lex_count_tokens}"
            )
            if vertex_probe.mode == "probe_pair":
                print(
                    f"  usage_metadata prompt: Control={vertex_probe.control_prompt_tokens}, "
                    f"LEX={vertex_probe.lex_prompt_tokens} | "
                    f"thoughts: Control={vertex_probe.control_thoughts_tokens}, "
                    f"LEX={vertex_probe.lex_thoughts_tokens}"
                )

    if pg_check is not None and not pg_check.matched:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
