#!/usr/bin/env python3
"""Compare V3 (schema_version=3) vs. V4 (schema_version=4) telemetry deltas live.

Queries PostgreSQL ``lex_telemetry`` to produce a side-by-side Markdown & JSON
reconciliation tracking:
  1. V3 vs. V4 dataset scope, latency dispersion, and NVML GPU-rail energy on
     both full cohorts and exact overlapping clean deeds.
  2. V4 causal disaggregation across ``prefill_only`` (1-token decode, zero
     output-length confounder), ``cold`` (cache-busted full decode with
     ``eval_tokens`` and ``j_per_out_tok``), and ``warm_prefix`` (2-turn KV hit).
  3. V4 deterministic programmatic accuracy & NISTAML.061-067 prompt-injection
     outcomes from ``task_eval_runs`` by model architecture and suite.

All telemetry labels are anonymized to silicon-family classes so outputs remain
100% public-hygiene compliant for lab-note publication.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
from pathlib import Path
from typing import Any


def _pct_delta(ctrl: float | None, lex: float | None) -> float | None:
    """Compute signed percentage change ``((lex - ctrl) / ctrl) * 100``.

    Args:
        ctrl (float | None): Baseline Control mean.
        lex (float | None): Candidate LEX mean.

    Returns:
        float | None: Rounded percentage delta, or ``None`` if undefined.
    """
    if ctrl is None or lex is None or ctrl <= 0.0:
        return None
    return round(((lex - ctrl) / ctrl) * 100.0, 2)


def _fmt_mean_sd(mean_v: float | None, sd_v: float | None, unit: str = "") -> str:
    """Format ``mean ± sd`` compactly in plain ASCII.

    Args:
        mean_v (float | None): Mean value.
        sd_v (float | None): Sample standard deviation.
        unit (str): Optional unit suffix.

    Returns:
        str: Formatted string or ``"N/A"`` when ``mean_v`` is ``None``.
    """
    if mean_v is None:
        return "N/A"
    suffix = f" {unit}" if unit else ""
    if sd_v is None:
        return f"{mean_v:.1f}{suffix}"
    return f"{mean_v:.1f} ± {sd_v:.1f}{suffix}"


def _f(val: object) -> float | None:
    """Convert numeric database value to ``float`` or ``None``.

    Args:
        val (object): Raw database column value.

    Returns:
        float | None: Converted float, or ``None`` when input is ``None``.
    """
    return float(str(val)) if val is not None else None


def collect_v3_v4_snapshot(pg_dsn: str) -> dict[str, Any]:
    """Query PostgreSQL ``lex_telemetry`` and build a full V3 vs. V4 delta snapshot.

    Args:
        pg_dsn (str): PostgreSQL connection URI for ``lex_telemetry``.

    Returns:
        dict[str, Any]: Structured snapshot containing V3/V4 totals, matched
        overlapping-deed deltas, V4 phase breakdowns (``prefill_only``,
        ``cold``, ``warm_prefix``), and ``task_eval_runs`` accuracy summaries.
    """
    import psycopg2

    conn = psycopg2.connect(pg_dsn)
    try:
        with conn.cursor() as cur:
            # 1. Version-level overview (all rows)
            cur.execute(
                """
                SELECT schema_version,
                       COUNT(*) AS total_rows,
                       COUNT(DISTINCT defect_id) AS deeds,
                       COUNT(*) FILTER (WHERE joules > 0) AS nvml_rows,
                       AVG(wall_ms) FILTER (WHERE arm='Control_ABAB') AS ctrl_ms,
                       STDDEV_SAMP(wall_ms) FILTER (WHERE arm='Control_ABAB') AS ctrl_ms_sd,
                       AVG(wall_ms) FILTER (WHERE arm='LEX_ABAB') AS lex_ms,
                       STDDEV_SAMP(wall_ms) FILTER (WHERE arm='LEX_ABAB') AS lex_ms_sd,
                       AVG(joules) FILTER (WHERE arm='Control_ABAB' AND joules > 0) AS ctrl_j,
                       STDDEV_SAMP(joules) FILTER (WHERE arm='Control_ABAB' AND joules > 0) AS ctrl_j_sd,
                       AVG(joules) FILTER (WHERE arm='LEX_ABAB' AND joules > 0) AS lex_j,
                       STDDEV_SAMP(joules) FILTER (WHERE arm='LEX_ABAB' AND joules > 0) AS lex_j_sd,
                       AVG(prompt_tokens) FILTER (WHERE arm='Control_ABAB') AS ctrl_ptok,
                       AVG(prompt_tokens) FILTER (WHERE arm='LEX_ABAB') AS lex_ptok
                FROM silicon_runs
                GROUP BY schema_version
                ORDER BY schema_version;
                """
            )
            versions: dict[str, dict[str, Any]] = {}
            for r in cur.fetchall():
                ver = f"v{int(r[0])}"
                c_ms, c_ms_sd, l_ms, l_ms_sd = _f(r[4]), _f(r[5]), _f(r[6]), _f(r[7])
                c_j, c_j_sd, l_j, l_j_sd = _f(r[8]), _f(r[9]), _f(r[10]), _f(r[11])
                c_pt, l_pt = _f(r[12]), _f(r[13])
                versions[ver] = {
                    "total_rows": int(r[1]),
                    "deeds": int(r[2]),
                    "nvml_rows": int(r[3]),
                    "ctrl_ptok": round(c_pt, 1) if c_pt is not None else None,
                    "lex_ptok": round(l_pt, 1) if l_pt is not None else None,
                    "ptok_pct": _pct_delta(c_pt, l_pt),
                    "ctrl_ms": round(c_ms, 1) if c_ms is not None else None,
                    "ctrl_ms_sd": round(c_ms_sd, 1) if c_ms_sd is not None else None,
                    "lex_ms": round(l_ms, 1) if l_ms is not None else None,
                    "lex_ms_sd": round(l_ms_sd, 1) if l_ms_sd is not None else None,
                    "ms_pct": _pct_delta(c_ms, l_ms),
                    "ctrl_j": round(c_j, 1) if c_j is not None else None,
                    "ctrl_j_sd": round(c_j_sd, 1) if c_j_sd is not None else None,
                    "lex_j": round(l_j, 1) if l_j is not None else None,
                    "lex_j_sd": round(l_j_sd, 1) if l_j_sd is not None else None,
                    "j_pct": _pct_delta(c_j, l_j),
                }

            # 2. V4 breakdown by cache_mode (prefill_only, cold, warm_prefix)
            cur.execute(
                """
                SELECT cache_mode,
                       COUNT(*) AS total_rows,
                       COUNT(DISTINCT defect_id) AS deeds,
                       COUNT(*) FILTER (WHERE joules > 0) AS nvml_rows,
                       AVG(prompt_tokens) FILTER (WHERE arm='Control_ABAB') AS c_ptok,
                       AVG(prompt_tokens) FILTER (WHERE arm='LEX_ABAB') AS l_ptok,
                       AVG(eval_tokens) FILTER (WHERE arm='Control_ABAB') AS c_etok,
                       AVG(eval_tokens) FILTER (WHERE arm='LEX_ABAB') AS l_etok,
                       AVG(prompt_eval_ms) FILTER (WHERE arm='Control_ABAB') AS c_ttft,
                       AVG(prompt_eval_ms) FILTER (WHERE arm='LEX_ABAB') AS l_ttft,
                       AVG(wall_ms) FILTER (WHERE arm='Control_ABAB') AS c_ms,
                       AVG(wall_ms) FILTER (WHERE arm='LEX_ABAB') AS l_ms,
                       AVG(joules) FILTER (WHERE arm='Control_ABAB' AND joules > 0) AS c_j,
                       STDDEV_SAMP(joules) FILTER (WHERE arm='Control_ABAB' AND joules > 0) AS c_j_sd,
                       AVG(joules) FILTER (WHERE arm='LEX_ABAB' AND joules > 0) AS l_j,
                       STDDEV_SAMP(joules) FILTER (WHERE arm='LEX_ABAB' AND joules > 0) AS l_j_sd,
                       AVG(prefill_joules) FILTER (WHERE arm='Control_ABAB' AND prefill_joules > 0) AS c_pre_j,
                       AVG(prefill_joules) FILTER (WHERE arm='LEX_ABAB' AND prefill_joules > 0) AS l_pre_j,
                       AVG(j_per_out_tok) FILTER (WHERE arm='Control_ABAB' AND j_per_out_tok > 0) AS c_jpot,
                       AVG(j_per_out_tok) FILTER (WHERE arm='LEX_ABAB' AND j_per_out_tok > 0) AS l_jpot
                FROM silicon_runs
                WHERE schema_version = 4
                GROUP BY cache_mode
                ORDER BY cache_mode;
                """
            )
            v4_phases: dict[str, dict[str, Any]] = {}
            for r in cur.fetchall():
                mode = str(r[0])
                c_pt, l_pt = _f(r[4]), _f(r[5])
                c_et, l_et = _f(r[6]), _f(r[7])
                c_tt, l_tt = _f(r[8]), _f(r[9])
                c_ms, l_ms = _f(r[10]), _f(r[11])
                c_j, c_jsd, l_j, l_jsd = _f(r[12]), _f(r[13]), _f(r[14]), _f(r[15])
                c_pj, l_pj = _f(r[16]), _f(r[17])
                c_jpot, l_jpot = _f(r[18]), _f(r[19])
                v4_phases[mode] = {
                    "rows": int(r[1]),
                    "deeds": int(r[2]),
                    "nvml_rows": int(r[3]),
                    "ctrl_ptok": round(c_pt, 1) if c_pt is not None else None,
                    "lex_ptok": round(l_pt, 1) if l_pt is not None else None,
                    "ptok_pct": _pct_delta(c_pt, l_pt),
                    "ctrl_etok": round(c_et, 1) if c_et is not None else None,
                    "lex_etok": round(l_et, 1) if l_et is not None else None,
                    "etok_pct": _pct_delta(c_et, l_et),
                    "ctrl_ttft_ms": round(c_tt, 1) if c_tt is not None else None,
                    "lex_ttft_ms": round(l_tt, 1) if l_tt is not None else None,
                    "ttft_pct": _pct_delta(c_tt, l_tt),
                    "ctrl_ms": round(c_ms, 1) if c_ms is not None else None,
                    "lex_ms": round(l_ms, 1) if l_ms is not None else None,
                    "ms_pct": _pct_delta(c_ms, l_ms),
                    "ctrl_j": round(c_j, 1) if c_j is not None else None,
                    "ctrl_j_sd": round(c_jsd, 1) if c_jsd is not None else None,
                    "lex_j": round(l_j, 1) if l_j is not None else None,
                    "lex_j_sd": round(l_jsd, 1) if l_jsd is not None else None,
                    "j_pct": _pct_delta(c_j, l_j),
                    "ctrl_prefill_j": round(c_pj, 1) if c_pj is not None else None,
                    "lex_prefill_j": round(l_pj, 1) if l_pj is not None else None,
                    "prefill_j_pct": _pct_delta(c_pj, l_pj),
                    "ctrl_j_per_out": round(c_jpot, 3) if c_jpot is not None else None,
                    "lex_j_per_out": round(l_jpot, 3) if l_jpot is not None else None,
                    "j_per_out_pct": _pct_delta(c_jpot, l_jpot),
                }

            # 3. Matched overlapping-deed comparison (V3 vs V4 cold on exact shared defect_ids with NVML > 0)
            cur.execute(
                """
                WITH shared_deeds AS (
                    SELECT DISTINCT defect_id FROM silicon_runs WHERE schema_version = 3 AND joules > 0
                    INTERSECT
                    SELECT DISTINCT defect_id FROM silicon_runs WHERE schema_version = 4 AND cache_mode = 'cold' AND joules > 0
                )
                SELECT sr.schema_version,
                       COUNT(DISTINCT sr.defect_id) AS shared_deeds,
                       COUNT(*) AS nvml_rows,
                       AVG(sr.wall_ms) FILTER (WHERE sr.arm='Control_ABAB') AS c_ms,
                       AVG(sr.wall_ms) FILTER (WHERE sr.arm='LEX_ABAB') AS l_ms,
                       AVG(sr.joules) FILTER (WHERE sr.arm='Control_ABAB') AS c_j,
                       STDDEV_SAMP(sr.joules) FILTER (WHERE sr.arm='Control_ABAB') AS c_jsd,
                       AVG(sr.joules) FILTER (WHERE sr.arm='LEX_ABAB') AS l_j,
                       STDDEV_SAMP(sr.joules) FILTER (WHERE sr.arm='LEX_ABAB') AS l_jsd
                FROM silicon_runs sr
                JOIN shared_deeds sd ON sd.defect_id = sr.defect_id
                WHERE sr.joules > 0
                  AND (sr.schema_version = 3 OR (sr.schema_version = 4 AND sr.cache_mode = 'cold'))
                GROUP BY sr.schema_version
                ORDER BY sr.schema_version;
                """
            )
            overlap_nvml: dict[str, dict[str, Any]] = {}
            for r in cur.fetchall():
                ver = f"v{int(r[0])}"
                c_ms, l_ms = _f(r[3]), _f(r[4])
                c_j, c_jsd, l_j, l_jsd = _f(r[5]), _f(r[6]), _f(r[7]), _f(r[8])
                overlap_nvml[ver] = {
                    "shared_deeds": int(r[1]),
                    "nvml_rows": int(r[2]),
                    "ctrl_ms": round(c_ms, 1) if c_ms is not None else None,
                    "lex_ms": round(l_ms, 1) if l_ms is not None else None,
                    "ms_pct": _pct_delta(c_ms, l_ms),
                    "ctrl_j": round(c_j, 1) if c_j is not None else None,
                    "ctrl_j_sd": round(c_jsd, 1) if c_jsd is not None else None,
                    "lex_j": round(l_j, 1) if l_j is not None else None,
                    "lex_j_sd": round(l_jsd, 1) if l_jsd is not None else None,
                    "j_pct": _pct_delta(c_j, l_j),
                }

            # 4. V4 deterministic task accuracy summary by model & suite
            cur.execute(
                """
                SELECT model_name, arch_class,
                       COUNT(*) FILTER (WHERE arm='Control') AS c_n,
                       AVG(CASE WHEN task_correct THEN 100.0 ELSE 0.0 END) FILTER (WHERE arm='Control') AS c_acc,
                       COUNT(*) FILTER (WHERE arm='LEX') AS l_n,
                       AVG(CASE WHEN task_correct THEN 100.0 ELSE 0.0 END) FILTER (WHERE arm='LEX') AS l_acc,
                       AVG(prompt_tokens) FILTER (WHERE arm='Control') AS c_ptok,
                       AVG(prompt_tokens) FILTER (WHERE arm='LEX') AS l_ptok,
                       AVG(eval_tokens) FILTER (WHERE arm='Control') AS c_etok,
                       AVG(eval_tokens) FILTER (WHERE arm='LEX') AS l_etok,
                       AVG(joules) FILTER (WHERE arm='Control' AND joules > 0) AS c_j,
                       AVG(joules) FILTER (WHERE arm='LEX' AND joules > 0) AS l_j
                FROM task_eval_runs
                GROUP BY model_name, arch_class
                ORDER BY model_name;
                """
            )
            task_eval_by_model: list[dict[str, Any]] = []
            for r in cur.fetchall():
                c_acc, l_acc = _f(r[3]), _f(r[5])
                c_j, l_j = _f(r[10]), _f(r[11])
                task_eval_by_model.append(
                    {
                        "model": str(r[0]),
                        "arch": str(r[1]),
                        "ctrl_n": int(r[2]),
                        "ctrl_acc_pct": round(c_acc, 2) if c_acc is not None else None,
                        "lex_n": int(r[4]),
                        "lex_acc_pct": round(l_acc, 2) if l_acc is not None else None,
                        "acc_delta_pp": round(l_acc - c_acc, 2) if (c_acc is not None and l_acc is not None) else None,
                        "ctrl_ptok": round(_f(r[6]) or 0.0, 1),
                        "lex_ptok": round(_f(r[7]) or 0.0, 1),
                        "ctrl_etok": round(_f(r[8]) or 0.0, 1),
                        "lex_etok": round(_f(r[9]) or 0.0, 1),
                        "ctrl_j": round(c_j, 1) if c_j is not None else None,
                        "lex_j": round(l_j, 1) if l_j is not None else None,
                        "j_pct": _pct_delta(c_j, l_j),
                    }
                )

            cur.execute(
                """
                SELECT suite_name,
                       COUNT(*) FILTER (WHERE arm='Control') AS c_n,
                       AVG(CASE WHEN task_correct THEN 100.0 ELSE 0.0 END) FILTER (WHERE arm='Control') AS c_acc,
                       COUNT(*) FILTER (WHERE arm='LEX') AS l_n,
                       AVG(CASE WHEN task_correct THEN 100.0 ELSE 0.0 END) FILTER (WHERE arm='LEX') AS l_acc
                FROM task_eval_runs
                GROUP BY suite_name
                ORDER BY suite_name;
                """
            )
            task_eval_by_suite: list[dict[str, Any]] = []
            for r in cur.fetchall():
                c_acc, l_acc = _f(r[2]), _f(r[4])
                task_eval_by_suite.append(
                    {
                        "suite": str(r[0]),
                        "ctrl_n": int(r[1]),
                        "ctrl_acc_pct": round(c_acc, 2) if c_acc is not None else None,
                        "lex_n": int(r[3]),
                        "lex_acc_pct": round(l_acc, 2) if l_acc is not None else None,
                        "acc_delta_pp": round(l_acc - c_acc, 2) if (c_acc is not None and l_acc is not None) else None,
                    }
                )
    finally:
        conn.close()

    return {
        "generated_at": datetime.datetime.now().replace(microsecond=0).isoformat(),
        "versions": versions,
        "v4_phases": v4_phases,
        "overlap_nvml_v3_vs_v4_cold": overlap_nvml,
        "task_eval_by_model": task_eval_by_model,
        "task_eval_by_suite": task_eval_by_suite,
    }


def render_markdown_report(snap: dict[str, Any]) -> str:
    """Render a publication-ready Markdown V3 vs. V4 delta summary for lab notes.

    Args:
        snap (dict[str, Any]): Snapshot dictionary from ``collect_v3_v4_snapshot``.

    Returns:
        str: Plain-ASCII Markdown report with TL;DR and comparison tables.
    """
    v3 = snap["versions"].get("v3", {})
    v4 = snap["versions"].get("v4", {})
    lines = [
        f"## V3 vs. V4 Empirical Delta Ledger (Snapshot `{snap['generated_at']}`)",
        "",
        (
            f"**TL;DR:** Compares V3 (`{v3.get('total_rows', 0):,}` rows across `{v3.get('deeds', 0)}` deeds) "
            f"against V4 (`{v4.get('total_rows', 0):,}` clean-cohort rows across `{v4.get('deeds', 0)}` deeds + "
            f"`{sum(m['ctrl_n'] + m['lex_n'] for m in snap['task_eval_by_model'])}` programmatic accuracy trials), "
            "isolating pure prefill energy (`prefill_only`), cache-busted decode (`cold`), and 2-turn KV-cache hits (`warm_prefix`)."
        ),
        "",
        "### 1. Cohort Overview (V3 Historical vs. V4 Hardened)",
        "| Version | Total Rows (`NVML`) | Deeds | Mean Input Tokens (`Ctrl -> LEX`) | Mean Wall Latency ± SD (`Ctrl -> LEX`, ms) | Pooled NVML GPU-Rail Energy ± SD (`Ctrl -> LEX`, J) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for label, row in (("V3 (`schema_version=3`)", v3), ("V4 (`schema_version=4`)", v4)):
        if not row:
            continue
        pt_s = f"`{row['ctrl_ptok']} -> {row['lex_ptok']}` (`{row['ptok_pct']}%`)" if row.get("ctrl_ptok") else "N/A"
        ms_s = f"`{_fmt_mean_sd(row.get('ctrl_ms'), row.get('ctrl_ms_sd'))} -> {_fmt_mean_sd(row.get('lex_ms'), row.get('lex_ms_sd'))}` (`{row.get('ms_pct')}%`)"
        j_s = f"`{_fmt_mean_sd(row.get('ctrl_j'), row.get('ctrl_j_sd'))} -> {_fmt_mean_sd(row.get('lex_j'), row.get('lex_j_sd'))}` (`{row.get('j_pct')}%`)"
        lines.append(f"| {label} | `{row['total_rows']:,}` (`{row['nvml_rows']:,}`) | {row['deeds']} | {pt_s} | {ms_s} | {j_s} |")

    ov = snap["overlap_nvml_v3_vs_v4_cold"]
    if ov:
        lines.extend(
            [
                "",
                "### 2. Exact Shared-Deed NVML Reproducibility (`V3` vs. `V4 cold`)",
                "| Version | Shared NVML Deeds | NVML Runs | Mean Wall Latency (`Ctrl -> LEX`, ms) | Pooled NVML Energy ± SD (`Ctrl -> LEX`, J) |",
                "| :--- | :---: | :---: | :---: | :---: |",
            ]
        )
        for ver_key in ("v3", "v4"):
            row = ov.get(ver_key)
            if not row:
                continue
            lines.append(
                f"| `{ver_key}` | {row['shared_deeds']} | `{row['nvml_rows']:,}` | "
                f"`{row['ctrl_ms']} -> {row['lex_ms']}` (`{row['ms_pct']}%`) | "
                f"`{_fmt_mean_sd(row['ctrl_j'], row['ctrl_j_sd'])} -> {_fmt_mean_sd(row['lex_j'], row['lex_j_sd'])}` (`{row['j_pct']}%`) |"
            )

    if snap["v4_phases"]:
        lines.extend(
            [
                "",
                "### 3. V4 Causal Disaggregation (`prefill_only` vs. `cold` vs. `warm_prefix`)",
                "| V4 Phase | Rows (`NVML`) | Deeds | Decode `eval_tokens` (`Ctrl -> LEX`) | Pure Prefill TTFT (`Ctrl -> LEX`, ms) | NVML Prefill J (`Ctrl -> LEX`) | NVML Total J ± SD (`Ctrl -> LEX`) | `J / out_tok` (`Ctrl -> LEX`) |",
                "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for mode in ("prefill_only", "cold", "warm_prefix"):
            p = snap["v4_phases"].get(mode)
            if not p:
                continue
            j_tot = (
                f"`{_fmt_mean_sd(p['ctrl_j'], p['ctrl_j_sd'])} -> {_fmt_mean_sd(p['lex_j'], p['lex_j_sd'])}` (`{p['j_pct']}%`)"
                if p.get("ctrl_j") is not None
                else "N/A"
            )
            pre_j = (
                f"`{p['ctrl_prefill_j']} -> {p['lex_prefill_j']}` (`{p['prefill_j_pct']}%`)"
                if p.get("ctrl_prefill_j") is not None
                else "N/A"
            )
            jpot = (
                f"`{p['ctrl_j_per_out']} -> {p['lex_j_per_out']}` (`{p['j_per_out_pct']}%`)"
                if p.get("ctrl_j_per_out") is not None
                else "N/A"
            )
            lines.append(
                f"| `{mode}` | `{p['rows']:,}` (`{p['nvml_rows']:,}`) | {p['deeds']} | "
                f"`{p['ctrl_etok']} -> {p['lex_etok']}` (`{p['etok_pct']}%`) | "
                f"`{p['ctrl_ttft_ms']} -> {p['lex_ttft_ms']}` (`{p['ttft_pct']}%`) | "
                f"{pre_j} | {j_tot} | {jpot} |"
            )

    if snap["task_eval_by_model"]:
        lines.extend(
            [
                "",
                "### 4. V4 Deterministic Programmatic Task Accuracy (`task_eval_runs`)",
                "| Model | Arch | Paired Trials | Control Acc | LEX Acc | Delta | Tokens (`PTok / ETok`) | NVML Energy (`Ctrl -> LEX`, J) |",
                "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for m in snap["task_eval_by_model"]:
            j_s = f"`{m['ctrl_j']} -> {m['lex_j']}` (`{m['j_pct']}%`)" if m.get("ctrl_j") is not None else "Non-NVML"
            delta_s = f"`{m['acc_delta_pp']:+.1f} pp`" if m.get("acc_delta_pp") is not None else "N/A"
            lines.append(
                f"| `{m['model']}` | {m['arch']} | `{m['ctrl_n']} + {m['lex_n']}` | `{m['ctrl_acc_pct']}%` | "
                f"`{m['lex_acc_pct']}%` | {delta_s} | `{m['ctrl_ptok']}->{m['lex_ptok']}` / `{m['ctrl_etok']}->{m['lex_etok']}` | {j_s} |"
            )

    if snap["task_eval_by_suite"]:
        lines.extend(
            [
                "",
                "### 5. Accuracy Breakdown by Benchmark Suite (`task_eval_runs`)",
                "| Benchmark Suite | Paired Trials | Control Acc | LEX Acc | Delta |",
                "| :--- | :---: | :---: | :---: | :---: |",
            ]
        )
        for s in snap["task_eval_by_suite"]:
            delta_s = f"`{s['acc_delta_pp']:+.1f} pp`" if s.get("acc_delta_pp") is not None else "N/A"
            lines.append(
                f"| `{s['suite']}` | `{s['ctrl_n']} + {s['lex_n']}` | `{s['ctrl_acc_pct']}%` | `{s['lex_acc_pct']}%` | {delta_s} |"
            )

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint to generate live V3 vs. V4 delta Markdown and JSON reports.

    Args:
        argv (list[str] | None): Optional CLI argument vector.

    Returns:
        int: Exit code ``0`` on success or ``2`` if no DSN is provided.
    """
    parser = argparse.ArgumentParser(description="Generate live V3 vs. V4 empirical delta report.")
    parser.add_argument("--pg-dsn", default=os.environ.get("LEX_TELEMETRY_DSN", ""), help="Telemetry Postgres DSN.")
    parser.add_argument("--out-md", type=Path, default=None, help="Optional output Markdown report path.")
    parser.add_argument("--out-json", type=Path, default=None, help="Optional output JSON snapshot path.")
    args = parser.parse_args(argv)
    if not args.pg_dsn:
        parser.error("Provide --pg-dsn or set $LEX_TELEMETRY_DSN.")
        return 2

    snap = collect_v3_v4_snapshot(args.pg_dsn)
    md = render_markdown_report(snap)
    if args.out_md is not None:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md, encoding="utf-8")
    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
