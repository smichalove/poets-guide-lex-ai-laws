"""Offline unit and CLI tests for scripts/compute_financial_appendix.py.

Verifies effective input pricing under implicit caching and 1.25x write
amortization, tokens-per-dollar purchasing power, cohort savings across the
202/200/181/127 telemetry snapshots, PUE=1.3 datacenter energy analogs,
the attenuated cloud-to-silicon variable exchange rate physical identity, and
100% offline CLI JSON output without database or cloud network access.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = ROOT / "scripts" / "compute_financial_appendix.py"
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import compute_financial_appendix as fa


def test_effective_input_price_implicit_write_surcharge_and_bounds() -> None:
    """Verify effective_input_price for implicit caching, 1.25x writes, and invalid bounds."""
    carbon_std = fa.TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
    tit_pri = fa.TIER_BY_NAME["Gemini Titanium (Priority, Non-global)"]
    pro_31 = fa.TIER_BY_NAME["Gemini 3.1 Pro Preview (Standard, Global >200K)"]

    assert fa.effective_input_price(
        carbon_std.input_per_1m, 0.0, carbon_std.cache_discount
    ) == pytest.approx(4.00, rel=1e-12)
    assert fa.effective_input_price(
        carbon_std.input_per_1m, 1.0, carbon_std.cache_discount
    ) == pytest.approx(0.20, rel=1e-12)

    assert fa.effective_input_price(
        tit_pri.input_per_1m, 0.0, tit_pri.cache_discount
    ) == pytest.approx(11.88, rel=1e-12)
    assert fa.effective_input_price(
        tit_pri.input_per_1m, 1.0, tit_pri.cache_discount
    ) == pytest.approx(0.594, rel=1e-12)

    assert fa.effective_input_price(
        pro_31.input_per_1m, 1.0, pro_31.cache_discount
    ) == pytest.approx(0.40, rel=1e-12)

    # 1.25x cache-write surcharge amortization (d=0.95): opt-out at h=0, 0.65x at h=0.50
    assert fa.effective_input_price(
        carbon_std.input_per_1m, 0.0, 0.95, include_write_surcharge=True
    ) == pytest.approx(carbon_std.input_per_1m, rel=1e-12)
    assert fa.effective_input_price(
        carbon_std.input_per_1m, 0.50, 0.95, include_write_surcharge=True
    ) == pytest.approx(0.65 * carbon_std.input_per_1m, rel=1e-12)
    assert fa.effective_input_price(
        carbon_std.input_per_1m, 0.10, 0.95, include_write_surcharge=True
    ) > carbon_std.input_per_1m

    for hit_rate in (0.21, 0.25, 0.50, 0.75, 0.90, 1.0):
        assert (
            fa.effective_input_price(
                carbon_std.input_per_1m,
                hit_rate,
                0.95,
                include_write_surcharge=True,
            )
            <= carbon_std.input_per_1m
        )

    invalid_cases: tuple[tuple[float, float, float], ...] = (
        (4.0, -0.01, 0.95),
        (4.0, 1.01, 0.95),
        (4.0, 0.5, -0.05),
        (4.0, 0.5, 1.0),
        (4.0, 0.5, 1.1),
        (0.0, 0.5, 0.95),
        (-4.0, 0.5, 0.95),
        (float("nan"), 0.5, 0.95),
        (4.0, float("inf"), 0.95),
        (4.0, 0.5, float("nan")),
    )
    for base, hit, disc in invalid_cases:
        with pytest.raises(ValueError):
            fa.effective_input_price(base, hit, disc)


def test_tokens_per_dollar_across_anchor_tiers() -> None:
    """Verify tokens_per_dollar purchasing power for Carbon and Titanium anchor tiers."""
    carbon_std = fa.TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
    tit_std = fa.TIER_BY_NAME["Gemini Titanium (Standard, Global)"]
    tit_pri = fa.TIER_BY_NAME["Gemini Titanium (Priority, Non-global)"]

    c_h0 = fa.effective_input_price(carbon_std.input_per_1m, 0.0, carbon_std.cache_discount)
    c_h1 = fa.effective_input_price(carbon_std.input_per_1m, 1.0, carbon_std.cache_discount)
    assert fa.tokens_per_dollar(c_h0) == pytest.approx(250_000.0, rel=1e-9)
    assert fa.tokens_per_dollar(c_h1) == pytest.approx(5_000_000.0, rel=1e-9)

    ts_h0 = fa.effective_input_price(tit_std.input_per_1m, 0.0, tit_std.cache_discount)
    ts_h1 = fa.effective_input_price(tit_std.input_per_1m, 1.0, tit_std.cache_discount)
    assert fa.tokens_per_dollar(ts_h0) == pytest.approx(166_666.67, abs=0.01)
    assert fa.tokens_per_dollar(ts_h1) == pytest.approx(3_333_333.33, abs=0.01)

    tp_h0 = fa.effective_input_price(tit_pri.input_per_1m, 0.0, tit_pri.cache_discount)
    tp_h1 = fa.effective_input_price(tit_pri.input_per_1m, 1.0, tit_pri.cache_discount)
    assert fa.tokens_per_dollar(tp_h0) == pytest.approx(84_175.08, abs=0.01)
    assert fa.tokens_per_dollar(tp_h1) == pytest.approx(1_683_501.68, abs=0.01)

    for bad_price in (0.0, -1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            fa.tokens_per_dollar(bad_price)


def test_cloud_savings_per_1m_calls_across_all_four_cohorts() -> None:
    """Verify cloud_savings_per_1m_calls and attenuation schedules across 202/200/181/127."""
    carbon_std = fa.TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
    tit_pri = fa.TIER_BY_NAME["Gemini Titanium (Priority, Non-global)"]

    expected_cohorts: tuple[tuple[str, int, float, float, float, float], ...] = (
        ("all_202_heuristic", 202, 2906.85, 145.34, 8633.35, 431.67),
        ("nonnull_200_gemini_bpe", 200, 3810.70, 190.54, 11317.78, 565.89),
        ("clean_181_gemini_bpe", 181, 3669.55, 183.48, 10898.55, 544.93),
        ("v4_127_gemini_bpe", 127, 3397.86, 169.89, 10091.64, 504.58),
    )

    c_h0 = fa.effective_input_price(carbon_std.input_per_1m, 0.0, carbon_std.cache_discount)
    c_h1 = fa.effective_input_price(carbon_std.input_per_1m, 1.0, carbon_std.cache_discount)
    t_h0 = fa.effective_input_price(tit_pri.input_per_1m, 0.0, tit_pri.cache_discount)
    t_h1 = fa.effective_input_price(tit_pri.input_per_1m, 1.0, tit_pri.cache_discount)

    for cohort_key, count, exp_c0, exp_c1, exp_t0, exp_t1 in expected_cohorts:
        cohort = fa.COHORT_BY_NAME[cohort_key]
        assert cohort.count == count
        assert cohort.delta_tokens == cohort.tokens_before - cohort.tokens_after
        assert cohort.mean_delta_tokens == pytest.approx(
            cohort.mean_tokens_before - cohort.mean_tokens_after, rel=1e-12
        )

        assert fa.cloud_savings_per_1m_calls(cohort.mean_delta_tokens, c_h0) == pytest.approx(
            exp_c0, abs=0.01
        )
        assert fa.cloud_savings_per_1m_calls(cohort.mean_delta_tokens, c_h1) == pytest.approx(
            exp_c1, abs=0.01
        )
        assert fa.cloud_savings_per_1m_calls(cohort.mean_delta_tokens, t_h0) == pytest.approx(
            exp_t0, abs=0.01
        )
        assert fa.cloud_savings_per_1m_calls(cohort.mean_delta_tokens, t_h1) == pytest.approx(
            exp_t1, abs=0.01
        )

    sched = fa.compute_attenuation_schedule(
        fa.COHORT_BY_NAME["clean_181_gemini_bpe"].mean_delta_tokens,
        carbon_std,
    )
    assert len(sched) == len(fa.DEFAULT_HIT_RATES)
    assert sched[0].usd_saved_per_1m_calls == pytest.approx(3669.55, abs=0.01)
    assert sched[-1].usd_saved_per_1m_calls == pytest.approx(183.48, abs=0.01)
    for row in sched:
        assert row.dc_kwh_per_1m_calls == 0.0
        assert row.usd_per_dc_kwh == 0.0
        assert row.kj_nvml_per_usd == 0.0


def test_dc_kwh_per_1m_calls_local_analogs_and_warm_cache_zero() -> None:
    """Verify dc_kwh_per_1m_calls (PUE=1.3) for 26B/31B cold/prefill_only and warm parity."""
    expected_kwh: tuple[tuple[str, float], ...] = (
        ("gemma4_26b_cold", 44.97),
        ("gemma4_26b_prefill_only", 63.37),
        ("gemma4_31b_cold", 306.11),
        ("gemma4_31b_prefill_only", 298.95),
        ("v4_ols_slope_per_1k", 38.99),
    )
    for analog_key, expected in expected_kwh:
        analog = fa.ANALOG_BY_NAME[analog_key]
        kwh = fa.dc_kwh_per_1m_calls(analog.delta_joules, pue=1.3, local_warm_hit_rate=0.0)
        assert kwh == pytest.approx(expected, abs=0.01)
        assert fa.dc_kwh_per_1m_calls(
            analog.delta_joules, pue=1.3, local_warm_hit_rate=1.0
        ) == 0.0

    with pytest.raises(ValueError):
        fa.dc_kwh_per_1m_calls(100.0, pue=0.0)
    with pytest.raises(ValueError):
        fa.dc_kwh_per_1m_calls(100.0, local_warm_hit_rate=-0.01)
    with pytest.raises(ValueError):
        fa.dc_kwh_per_1m_calls(100.0, local_warm_hit_rate=1.01)
    with pytest.raises(ValueError):
        fa.dc_kwh_per_1m_calls(float("nan"))


def test_compute_exchange_schedule_pue_identity_attenuation_and_zero_guard() -> None:
    """Verify PUE=1.3 exchange identity, 20x attenuation, and local_warm_hit_rate=1.0 guard."""
    carbon_std = fa.TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
    tit_pri = fa.TIER_BY_NAME["Gemini Titanium (Priority, Non-global)"]

    # Anchor spot checks from SPEC.md Section 5.2
    rows_26b_cold_c = fa.compute_exchange_schedule(
        fa.ANALOG_BY_NAME["gemma4_26b_cold"], carbon_std, hit_rates=(0.0, 0.50, 0.90, 1.0)
    )
    assert rows_26b_cold_c[0].usd_per_dc_kwh == pytest.approx(98.74, abs=0.01)
    assert rows_26b_cold_c[-1].usd_per_dc_kwh == pytest.approx(4.94, abs=0.01)

    rows_31b_cold_t = fa.compute_exchange_schedule(
        fa.ANALOG_BY_NAME["gemma4_31b_cold"], tit_pri, hit_rates=(0.0, 0.50, 0.90, 1.0)
    )
    assert rows_31b_cold_t[0].usd_per_dc_kwh == pytest.approx(84.00, abs=0.01)
    assert rows_31b_cold_t[-1].usd_per_dc_kwh == pytest.approx(4.20, abs=0.01)

    for analog in fa.LOCAL_ANALOG_SNAPSHOTS:
        expected_identity = 3600.0 / analog.pue
        for tier in fa.PRICING_TIERS:
            rows = fa.compute_exchange_schedule(analog, tier)
            assert len(rows) == len(fa.DEFAULT_HIT_RATES)
            for row in rows:
                assert row.usd_per_dc_kwh * row.kj_nvml_per_usd == pytest.approx(
                    expected_identity, rel=1e-9
                )

            usd_series = [r.usd_per_dc_kwh for r in rows]
            kj_series = [r.kj_nvml_per_usd for r in rows]
            assert all(
                a > b for a, b in zip(usd_series[:-1], usd_series[1:], strict=True)
            )
            assert all(
                a < b for a, b in zip(kj_series[:-1], kj_series[1:], strict=True)
            )

            if math.isclose(tier.cache_discount, 0.95, rel_tol=0.0, abs_tol=1e-12):
                assert rows[0].usd_per_dc_kwh / rows[-1].usd_per_dc_kwh == pytest.approx(
                    20.0, rel=1e-9
                )
                assert rows[-1].kj_nvml_per_usd / rows[0].kj_nvml_per_usd == pytest.approx(
                    20.0, rel=1e-9
                )

            warm_rows = fa.compute_exchange_schedule(
                analog, tier, local_warm_hit_rate=1.0
            )
            for wrow in warm_rows:
                assert wrow.dc_kwh_per_1m_calls == 0.0
                assert wrow.usd_per_dc_kwh == 0.0
                assert wrow.kj_nvml_per_usd == 0.0


def test_cli_json_offline_invocation(capsys: pytest.CaptureFixture[str]) -> None:
    """Verify --json and default CLI run 100% offline with exit code 0 and valid JSON.

    Args:
        capsys (pytest.CaptureFixture[str]): Pytest stdout/stderr capture fixture.
    """
    rc_main = fa.main(["--json"])
    assert rc_main == 0
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert len(payload["cohorts"]) == len(fa.COHORT_SNAPSHOTS)
    assert len(payload["pricing_tiers"]) == len(fa.PRICING_TIERS)
    assert len(payload["local_analogs"]) == len(fa.LOCAL_ANALOG_SNAPSHOTS)
    assert "Gemini 4 Carbon (Standard, Global)" in payload["clean_181_attenuation"]
    assert "gemma4_26b_cold" in payload["exchange_schedules"]
    assert "pg_cross_check" not in payload
    assert "vertex_probe" not in payload

    clean_env = {k: v for k, v in os.environ.items() if k != "GOOGLE_CLOUD_PROJECT"}
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--json"],
        capture_output=True,
        text=True,
        env=clean_env,
        check=False,
    )
    assert proc.returncode == 0
    sub_payload = json.loads(proc.stdout)
    assert sub_payload == payload

    assert fa.main([]) == 0
    ascii_out = capsys.readouterr().out
    assert "clean_181_gemini_bpe" in ascii_out
    assert "3669.55" in ascii_out

    assert fa.main(["--vertex-count-tokens"]) == 2
    err_out = capsys.readouterr().err
    assert "GOOGLE_CLOUD_PROJECT" in err_out
