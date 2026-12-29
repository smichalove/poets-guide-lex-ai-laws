#!/usr/bin/env python3
"""Formal N>=10 alternating ABABAB CUDA energy soaktest with Wilcoxon significance.

Runs paired alternating inference arms (Control vs. LEX vs. LEX+HoistedSig)
against any Ollama-compatible endpoint, samples live GPU power via NVML
(local or remote SSH) at 200 ms intervals, computes exact two-sided Wilcoxon
signed-rank statistics and PCG64(seed=42) bootstrap 95% CIs, and optionally
logs every iteration to a PostgreSQL telemetry database.

All hostnames, endpoints, and DSNs are supplied via CLI flags or environment
variables so this script stays 100% public-hygiene compliant.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import subprocess
import threading
import time
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class TrialMeasurement:
    """Single alternating arm execution measurement with integrated GPU energy.

    Attributes:
        pair_index (int): One-indexed alternating pair number (``0`` for warmup).
        arm (str): Experiment arm label (for example ``"Control_ABAB"`` or
            ``"LEX_ABAB"``).
        model (str): Ollama model tag evaluated in this trial.
        prompt_tokens (int): Input prompt token count reported by Ollama.
        eval_tokens (int): Generated decode token count reported by Ollama.
        wall_ms (float): End-to-end wall-clock execution latency in milliseconds.
        avg_watts (float | None): Mean NVML GPU power draw in watts, or ``None``
            when NVML sampling is unavailable or disabled.
        joules (float | None): Integrated energy (``avg_watts * elapsed_s``) in
            joules, or ``None`` when ``avg_watts`` is ``None``.
        tok_per_sec (float): Decode throughput in tokens per second.
        nvml_samples (int): Number of positive NVML power samples captured.
        passed (bool): Whether the response satisfied length and substring checks.
        prompt_eval_ms (float): Pure input prefill latency in milliseconds
            reported by Ollama ``prompt_eval_duration``.
        eval_ms (float): Pure decode latency in milliseconds reported by Ollama
            ``eval_duration``.
        prefill_joules (float | None): Estimated GPU energy attributed to
            prefill (``avg_watts * prompt_eval_s``), or ``None`` when non-NVML.
        decode_joules (float | None): Estimated GPU energy attributed to decode
            (``avg_watts * eval_s``), or ``None`` when non-NVML.
        j_per_out_tok (float | None): Total GPU joules normalized by generated
            decode tokens (``joules / eval_tokens``), or ``None`` when non-NVML
            or ``eval_tokens == 0``.
        cache_mode (str): Prefix-cache experiment mode (``"cold"``,
            ``"warm_prefix"``, or ``"prefill_only"``).
    """

    pair_index: int
    arm: str
    model: str
    prompt_tokens: int
    eval_tokens: int
    wall_ms: float
    avg_watts: float | None
    joules: float | None
    tok_per_sec: float
    nvml_samples: int
    passed: bool
    prompt_eval_ms: float = 0.0
    eval_ms: float = 0.0
    prefill_joules: float | None = None
    decode_joules: float | None = None
    j_per_out_tok: float | None = None
    cache_mode: str = "cold"


def build_nvml_command(
    ssh_target: str | None,
    *,
    gpu_index: int = 0,
    interval_ms: int = 200,
    nvml_mode: str = "auto",
) -> list[str] | None:
    """Build an ``nvidia-smi`` power-polling command for local or SSH NVML capture.

    Args:
        ssh_target (str | None): Optional SSH host alias used when ``nvml_mode``
            resolves to ``"ssh"``.
        gpu_index (int): Zero-based CUDA device index passed to ``nvidia-smi -i``.
        interval_ms (int): Polling interval in milliseconds (clamped to at least
            ``100`` ms).
        nvml_mode (str): Polling mode selector: ``"auto"``, ``"none"``,
            ``"local"``, or ``"ssh"``.

    Returns:
        list[str] | None: Command argument vector ready for ``subprocess.Popen``,
        or ``None`` when NVML telemetry is disabled or lacks an SSH target.

    Raises:
        ValueError: If ``nvml_mode`` is not one of the supported mode strings.
    """
    mode = nvml_mode.lower()
    if mode == "auto":
        mode = "ssh" if ssh_target else "none"
    if mode == "none":
        return None
    query_cmd = [
        "nvidia-smi",
        "-i",
        str(gpu_index),
        "--query-gpu=power.draw",
        "--format=csv,noheader,nounits",
        "-lms",
        str(max(100, interval_ms)),
    ]
    if mode == "ssh":
        if not ssh_target:
            return None
        return ["ssh", "-o", "ConnectTimeout=4", "-o", "BatchMode=yes", ssh_target, " ".join(query_cmd)]
    if mode == "local":
        return query_cmd
    raise ValueError(f"Unsupported nvml_mode: {nvml_mode!r}")


def sample_nvml_watts(
    ssh_target: str | None,
    stop_event: threading.Event,
    samples: list[float],
    interval_s: float = 0.2,
    gpu_index: int = 0,
    nvml_mode: str = "auto",
) -> None:
    """Stream GPU power draw in watts via a persistent ``nvidia-smi -lms`` process.

    Appends positive watt readings into ``samples`` until ``stop_event`` is set
    or the child stream closes, terminating the subprocess cleanly on exit.

    Args:
        ssh_target (str | None): Optional SSH alias for remote NVML polling.
        stop_event (threading.Event): Event signaling the poller thread to stop.
        samples (list[float]): Mutable list populated with positive power readings
            in watts.
        interval_s (float): Sampling period in seconds (default ``0.2``).
        gpu_index (int): CUDA GPU device index (default ``0``).
        nvml_mode (str): Polling mode passed to ``build_nvml_command``.

    Raises:
        ValueError: Propagated from ``build_nvml_command`` if ``nvml_mode`` is
            invalid.
    """
    cmd = build_nvml_command(
        ssh_target,
        gpu_index=gpu_index,
        interval_ms=max(100, int(interval_s * 1000)),
        nvml_mode=nvml_mode,
    )
    if cmd is None:
        return
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,
    )
    try:
        assert proc.stdout is not None
        while not stop_event.is_set():
            line = proc.stdout.readline()
            if not line:
                break
            token = line.strip().split(",")[0].strip()
            try:
                val = float(token)
                if val > 0.0:
                    samples.append(val)
            except ValueError:
                pass
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2.0)
        except subprocess.TimeoutExpired:
            proc.kill()


class PersistentNvmlMonitor:
    """Long-lived 100 ms ``nvidia-smi`` SSH/local watt stream shared across trials.

    Eliminates per-trial SSH handshake overhead (230-360 ms) and eliminates cold
    start blind spots on fast ``prefill_only`` bursts by keeping a single
    timestamped ring buffer hot for the lifetime of a worker or soak batch.
    """

    def __init__(
        self,
        ssh_target: str | None,
        *,
        gpu_index: int = 0,
        interval_ms: int = 100,
        nvml_mode: str = "auto",
        max_samples: int = 36000,
    ) -> None:
        """Configure a persistent NVML power stream.

        Args:
            ssh_target (str | None): Optional SSH alias for remote CUDA polling.
            gpu_index (int): Zero-based CUDA device index passed to ``nvidia-smi``.
            interval_ms (int): Sampling period in milliseconds (default ``100``).
            nvml_mode (str): Polling mode (``"auto"``, ``"none"``, ``"local"``,
                or ``"ssh"``).
            max_samples (int): Rolling cap on retained timestamped readings.
        """
        self._cmd = build_nvml_command(
            ssh_target,
            gpu_index=gpu_index,
            interval_ms=max(100, interval_ms),
            nvml_mode=nvml_mode,
        )
        self._max_samples = max(100, max_samples)
        self._lock = threading.Lock()
        self._samples: list[tuple[float, float]] = []
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._proc: subprocess.Popen[str] | None = None
        self._thread: threading.Thread | None = None

    @property
    def enabled(self) -> bool:
        """Return whether an NVML polling command is configured.

        Returns:
            bool: ``True`` if NVML sampling is active for this monitor.
        """
        return self._cmd is not None

    def _reader_loop(self) -> None:
        """Stream watt lines from the persistent ``nvidia-smi`` process."""
        if self._cmd is None:
            return
        proc = subprocess.Popen(
            self._cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self._proc = proc
        try:
            assert proc.stdout is not None
            while not self._stop.is_set():
                line = proc.stdout.readline()
                if not line:
                    break
                token = line.strip().split(",")[0].strip()
                try:
                    val = float(token)
                    if val > 0.0:
                        ts = time.perf_counter()
                        with self._lock:
                            self._samples.append((ts, val))
                            if len(self._samples) > self._max_samples:
                                del self._samples[: len(self._samples) - self._max_samples]
                        self._ready.set()
                except ValueError:
                    pass
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                proc.kill()

    def start(self, wait_ready_s: float = 4.0) -> bool:
        """Start the persistent stream and wait for the first live watt sample.

        Args:
            wait_ready_s (float): Seconds to wait for the initial NVML reading.

        Returns:
            bool: ``True`` if the stream started and yielded a live sample.
        """
        if self._cmd is None:
            return False
        if self._thread is not None and self._thread.is_alive():
            return self._ready.is_set()
        self._stop.clear()
        self._ready.clear()
        self._thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._thread.start()
        return self._ready.wait(timeout=wait_ready_s)

    def ensure_alive(self) -> None:
        """Restart the persistent NVML stream if its child process exited unexpectedly."""
        if self._cmd is None:
            return
        if self._thread is None or not self._thread.is_alive():
            self.start(wait_ready_s=3.0)

    def slice_watts(self, t_start: float, t_end: float) -> list[float]:
        """Extract all watt samples falling within ``[t_start, t_end]``.

        Falls back to the nearest sample within 250 ms of the window when an
        ultra-fast sub-100 ms prefill trial falls between consecutive polling
        ticks so fast NVML bursts never drop to zero samples.

        Args:
            t_start (float): ``time.perf_counter()`` start timestamp.
            t_end (float): ``time.perf_counter()`` end timestamp.

        Returns:
            list[float]: Watt readings captured during the trial window.
        """
        with self._lock:
            vals = [w for ts, w in self._samples if t_start <= ts <= t_end]
            if not vals and self._samples:
                near = [w for ts, w in self._samples if (t_start - 0.25) <= ts <= (t_end + 0.15)]
                if near:
                    vals = [near[-1]]
            return vals

    def close(self) -> None:
        """Stop the background poller thread and terminate ``nvidia-smi`` cleanly."""
        self._stop.set()
        if self._proc is not None:
            try:
                self._proc.terminate()
            except Exception:
                pass
        if self._thread is not None:
            self._thread.join(timeout=2.5)
            self._thread = None


def run_ollama_arm(
    ollama_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    ssh_target: str | None,
    pair_index: int,
    arm: str,
    timeout_s: float = 180.0,
    num_predict: int = 160,
    pass_substr: str = "def main",
    gpu_index: int = 0,
    nvml_mode: str = "auto",
    cache_mode: str = "cold",
    prior_turns: list[dict[str, str]] | None = None,
    nvml_monitor: PersistentNvmlMonitor | None = None,
) -> TrialMeasurement:
    """Execute one deterministic Ollama generation while integrating NVML watts.

    Dispatches a ``temperature=0, seed=42`` non-streaming ``/api/chat`` request
    while reading either a shared ``PersistentNvmlMonitor`` (zero per-trial SSH
    overhead) or an optional per-trial NVML poller thread, then computes wall
    latency, pure prefill TTFT (``prompt_eval_ms``), decode latency
    (``eval_ms``), mean watts, integrated joules, phase-attributed prefill and
    decode joules, joules per output token, and functional pass status.

    Args:
        ollama_url (str): Base HTTP URL for the Ollama endpoint.
        model (str): Target Ollama model tag.
        system_prompt (str): System message for the evaluated arm.
        user_prompt (str): User prompt message shared across all arms.
        ssh_target (str | None): Optional SSH host alias for remote NVML capture.
        pair_index (int): Alternating pair index (``0`` for warmup).
        arm (str): Arm name tag recorded in the measurement.
        timeout_s (float): HTTP request timeout in seconds (default ``180.0``).
        num_predict (int): Maximum decode token cap (default ``160``).
        pass_substr (str): Case-insensitive substring required for a passing
            response; empty string disables substring matching.
        gpu_index (int): CUDA GPU device index for NVML polling.
        nvml_mode (str): NVML polling mode (``"auto"``, ``"none"``, ``"local"``,
            or ``"ssh"``).
        cache_mode (str): Prefix-cache experiment mode (``"cold"``,
            ``"warm_prefix"``, or ``"prefill_only"``).
        prior_turns (list[dict[str, str]] | None): Optional prior assistant/user
            messages prepended before ``user_prompt`` for multi-turn
            ``warm_prefix`` evaluation.
        nvml_monitor (PersistentNvmlMonitor | None): Optional persistent NVML
            stream reused across trials with zero SSH reconnect latency.

    Returns:
        TrialMeasurement: Immutable v4 telemetry record for the completed trial.
    """
    effective_sys = system_prompt
    if cache_mode in ("cold", "prefill_only") and pair_index > 0:
        # Equal-length per-trial prefix nonce invalidates Ollama KV-cache deterministically
        tag = "A" if arm.startswith("Control") else ("B" if arm == "LEX_ABAB" else "C")
        effective_sys = f"[lex_cold_trial:p{pair_index:03d}_{tag}]\n{system_prompt}"
    messages: list[dict[str, str]] = [{"role": "system", "content": effective_sys}]
    if prior_turns:
        messages.extend(prior_turns)
    messages.append({"role": "user", "content": user_prompt})
    effective_num_predict = 1 if cache_mode == "prefill_only" else num_predict
    payload = json.dumps(
        {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {"temperature": 0, "seed": 42, "num_predict": effective_num_predict},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    samples: list[float] = []
    stop_evt = threading.Event()
    poller: threading.Thread | None = None
    use_persistent = nvml_monitor is not None and nvml_monitor.enabled
    if use_persistent:
        assert nvml_monitor is not None
        nvml_monitor.ensure_alive()
    else:
        use_nvml = build_nvml_command(ssh_target, gpu_index=gpu_index, nvml_mode=nvml_mode) is not None
        if use_nvml:
            poller = threading.Thread(
                target=sample_nvml_watts,
                args=(ssh_target, stop_evt, samples, 0.2, gpu_index, nvml_mode),
                daemon=True,
            )
            poller.start()
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    finally:
        t1 = time.perf_counter()
        elapsed_s = t1 - t0
        if use_persistent:
            assert nvml_monitor is not None
            samples = nvml_monitor.slice_watts(t0, t1)
        else:
            stop_evt.set()
            if poller is not None:
                poller.join(timeout=2.0)

    content = data.get("message", {}).get("content", "")
    ptok = int(data.get("prompt_eval_count", 0))
    etok = int(data.get("eval_count", 0))
    prompt_eval_ns = int(data.get("prompt_eval_duration", 0))
    eval_ns = int(data.get("eval_duration", 0))
    prompt_eval_ms = round(prompt_eval_ns / 1e6, 2) if prompt_eval_ns > 0 else 0.0
    eval_ms = round(eval_ns / 1e6, 2) if eval_ns > 0 else 0.0
    tps = (etok / (eval_ns / 1e9)) if eval_ns > 0 else 0.0
    avg_w = round(statistics.mean(samples), 2) if samples else None
    joules = round(avg_w * elapsed_s, 2) if avg_w is not None else None
    prefill_j = round(avg_w * (prompt_eval_ns / 1e9), 2) if (avg_w is not None and prompt_eval_ns > 0) else None
    decode_j = round(avg_w * (eval_ns / 1e9), 2) if (avg_w is not None and eval_ns > 0) else None
    j_per_out = round(joules / etok, 4) if (joules is not None and etok > 0) else None
    if cache_mode == "prefill_only":
        passed = etok >= 1
    else:
        passed = (len(content.strip()) > 10) and (not pass_substr or (pass_substr.lower() in content.lower()))
    return TrialMeasurement(
        pair_index=pair_index,
        arm=arm,
        model=model,
        prompt_tokens=ptok,
        eval_tokens=etok,
        wall_ms=round(elapsed_s * 1000.0, 1),
        avg_watts=avg_w,
        joules=joules,
        tok_per_sec=round(tps, 2),
        nvml_samples=len(samples),
        passed=passed,
        prompt_eval_ms=prompt_eval_ms,
        eval_ms=eval_ms,
        prefill_joules=prefill_j,
        decode_joules=decode_j,
        j_per_out_tok=j_per_out,
        cache_mode=cache_mode,
    )


def exact_wilcoxon_signed_rank_p(diffs: list[float]) -> float:
    """Compute the exact two-sided Wilcoxon signed-rank p-value for paired deltas.

    Uses exact enumeration over all ``2^n`` sign assignments when ``n <= 20``
    non-zero differences exist and falls back to the asymptotic normal
    approximation for larger samples.

    Args:
        diffs (list[float]): Paired Control-minus-Candidate difference values.

    Returns:
        float: Two-sided p-value in ``[0.0, 1.0]`` (``1.0`` when all differences
        are zero within ``1e-12``).
    """
    nz = [d for d in diffs if abs(d) > 1e-12]
    n = len(nz)
    if n == 0:
        return 1.0
    ranked = sorted(enumerate(nz), key=lambda x: abs(x[1]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(abs(ranked[j + 1][1]) - abs(ranked[i][1])) <= 1e-12:
            j += 1
        avg_rank = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[ranked[k][0]] = avg_rank
        i = j + 1
    w_plus = sum(r for r, d in zip(ranks, nz, strict=True) if d > 0)
    w_minus = sum(r for r, d in zip(ranks, nz, strict=True) if d < 0)
    w_obs = min(w_plus, w_minus)
    if n <= 20:
        total = 1 << n
        extreme = 0
        for mask in range(total):
            s = sum(ranks[b] for b in range(n) if (mask >> b) & 1)
            if s <= w_obs + 1e-12:
                extreme += 1
        return min(1.0, 2.0 * extreme / float(total))
    mean_w = n * (n + 1) / 4.0
    sd_w = math.sqrt(n * (n + 1) * (2 * n + 1) / 24.0)
    z = abs(w_obs - mean_w) / sd_w
    return math.erfc(z / math.sqrt(2.0))


def bootstrap_ci_95(values: list[float], seed: int = 42, resamples: int = 10000) -> tuple[float, float]:
    """Compute a deterministic PCG64 95% percentile bootstrap confidence interval.

    Args:
        values (list[float]): Observed sample values whose mean is bootstrapped.
        seed (int): Deterministic PCG64 PRNG seed (default ``42``).
        resamples (int): Number of bootstrap resamples to draw (default
            ``10000``).

    Returns:
        tuple[float, float]: Two-tuple ``(lower, upper)`` representing the 2.5th
        and 97.5th percentile bounds rounded to two decimal places, or
        ``(0.0, 0.0)`` when ``values`` is empty.
    """
    if not values:
        return (0.0, 0.0)
    rng = np.random.Generator(np.random.PCG64(seed))
    arr = np.asarray(values, dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(resamples, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (round(float(lo), 2), round(float(hi), 2))


def summarize_paired_comparison(
    ctrl: list[TrialMeasurement],
    cand: list[TrialMeasurement],
    metric: str,
) -> dict[str, Any]:
    """Summarize paired arm differences, exact Wilcoxon p-value, and 95% CI.

    Args:
        ctrl (list[TrialMeasurement]): Ordered Control arm trial measurements.
        cand (list[TrialMeasurement]): Ordered Candidate arm trial measurements
            of equal length to ``ctrl``.
        metric (str): ``TrialMeasurement`` numeric attribute name to compare
            (for example ``"joules"`` or ``"wall_ms"``).

    Returns:
        dict[str, Any]: Summary dictionary containing ``n_valid``, arm means,
        mean savings, percentage change, ``ci95_saved``, and ``wilcoxon_p`` (or
        ``{"n_valid": 0, "status": "not_tracked"}`` if no valid pairs exist).
    """
    pairs = [
        (getattr(a, metric), getattr(b, metric))
        for a, b in zip(ctrl, cand, strict=True)
        if getattr(a, metric) is not None and getattr(b, metric) is not None
    ]
    if not pairs:
        return {"n_valid": 0, "status": "not_tracked"}
    a_vals = [float(p[0]) for p in pairs]
    b_vals = [float(p[1]) for p in pairs]
    deltas = [a - b for a, b in pairs]
    pct_deltas = [((b - a) / a) * 100.0 for a, b in pairs if a > 0]
    return {
        "n_valid": len(pairs),
        "ctrl_mean": round(statistics.mean(a_vals), 2),
        "cand_mean": round(statistics.mean(b_vals), 2),
        "mean_saved": round(statistics.mean(deltas), 2),
        "mean_pct_change": round(statistics.mean(pct_deltas), 2) if pct_deltas else 0.0,
        "ci95_saved": bootstrap_ci_95(deltas),
        "wilcoxon_p": exact_wilcoxon_signed_rank_p(deltas),
    }


def log_to_postgres(
    dsn: str,
    defect_id: int,
    node_label: str,
    gpu_label: str,
    arch_class: str,
    trials: list[TrialMeasurement],
) -> int:
    """Persist individual alternating soak trials into PostgreSQL ``silicon_runs``.

    Args:
        dsn (str): PostgreSQL DSN for the ``lex_telemetry`` database.
        defect_id (int): Foreign-key ``defect_id`` from ``prompt_defects``.
        node_label (str): Compute node label recorded in ``silicon_runs``.
        gpu_label (str): Accelerator label recorded in ``silicon_runs``.
        arch_class (str): Model architecture class (for example ``"Dense"`` or
            ``"MoE"``).
        trials (list[TrialMeasurement]): Completed trial measurements to insert.

    Returns:
        int: Number of trial rows committed to ``silicon_runs``.
    """
    import psycopg2

    conn = psycopg2.connect(dsn)
    inserted = 0
    try:
        with conn.cursor() as cur:
            for t in trials:
                cur.execute(
                    """
                    INSERT INTO silicon_runs (
                        defect_id, node_name, gpu_name, arch_class, model_name,
                        arm, prompt_tokens, eval_tokens, prompt_eval_ms, eval_ms,
                        wall_ms, avg_watts, joules, prefill_joules, decode_joules,
                        j_per_out_tok, tok_per_sec, cache_mode, schema_version, passed
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                    )
                    """,
                    (
                        defect_id,
                        node_label,
                        gpu_label,
                        arch_class,
                        t.model,
                        t.arm,
                        t.prompt_tokens,
                        t.eval_tokens,
                        t.prompt_eval_ms,
                        t.eval_ms,
                        t.wall_ms,
                        t.avg_watts if t.avg_watts is not None else 0.0,
                        t.joules if t.joules is not None else 0.0,
                        t.prefill_joules,
                        t.decode_joules,
                        t.j_per_out_tok,
                        t.tok_per_sec,
                        t.cache_mode,
                        4,
                        t.passed,
                    ),
                )
                inserted += 1
        conn.commit()
    finally:
        conn.close()
    return inserted


def main(argv: list[str] | None = None) -> int:
    """Run an alternating ABABAB energy soaktest and persist JSON/DB summaries.

    Args:
        argv (list[str] | None): Optional CLI argument vector; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        int: Exit code ``0`` after writing the JSON summary and optional
        PostgreSQL telemetry rows.
    """
    parser = argparse.ArgumentParser(description="Formal N>=10 alternating ABABAB CUDA soaktest.")
    parser.add_argument("--ollama-url", required=True, help="Target Ollama HTTP URL.")
    parser.add_argument("--model", required=True, help="Ollama model tag to benchmark.")
    parser.add_argument("--ctrl-file", type=Path, required=True, help="Control prompt text file.")
    parser.add_argument("--lex-file", type=Path, required=True, help="LEX compacted prompt text file.")
    parser.add_argument("--sig-pointer", default="", help="Optional hoisted SHA3-512 pointer block.")
    parser.add_argument("--pairs", type=int, default=10, help="Number of alternating pairs (default: 10).")
    parser.add_argument("--ssh-nvml", default=None, help="Optional SSH host alias for remote NVML polling.")
    parser.add_argument("--gpu-index", type=int, default=0, help="CUDA GPU index for nvidia-smi -i (default: 0).")
    parser.add_argument(
        "--nvml-mode",
        choices=("auto", "none", "local", "ssh"),
        default="auto",
        help="NVML power polling mode (auto uses ssh when --ssh-nvml is set, else none).",
    )
    parser.add_argument("--out-json", type=Path, required=True, help="Output JSON summary path.")
    parser.add_argument("--pg-dsn", default=os.environ.get("LEX_TELEMETRY_DSN", ""), help="Optional Postgres DSN.")
    parser.add_argument("--defect-id", type=int, default=2, help="Defect ID in telemetry DB.")
    parser.add_argument("--node-label", default="cuda-node", help="Telemetry node label.")
    parser.add_argument("--gpu-label", default="CUDA-GPU", help="Telemetry GPU label.")
    parser.add_argument("--arch-class", default="Dense", help="Architecture class label.")
    parser.add_argument(
        "--user-task",
        default=(
            "INSTRUCTION: Write main(records: list[dict]) -> dict returning count and mean value.\n"
            "CODE_LANGUAGE: Python"
        ),
        help="User prompt message sent to every arm.",
    )
    parser.add_argument("--pass-substr", default="def main", help="Required substring for pass check.")
    parser.add_argument("--num-predict", type=int, default=160, help="Max decode tokens per arm.")
    parser.add_argument(
        "--cache-mode",
        choices=("cold", "warm_prefix", "prefill_only"),
        default="cold",
        help="Prefix-cache isolation mode: cold (default), warm_prefix (2nd-turn KV hit), or prefill_only (1-tok decode).",
    )
    parser.add_argument(
        "--skip-warmup",
        action="store_true",
        help="Skip initial unmeasured VRAM warmup call when model weights are already resident.",
    )
    args = parser.parse_args(argv)

    ctrl_text = args.ctrl_file.read_text(encoding="utf-8").strip()
    lex_text = args.lex_file.read_text(encoding="utf-8").strip()
    user_task = args.user_task
    arms: list[tuple[str, str]] = [
        ("Control_ABAB", ctrl_text),
        ("LEX_ABAB", lex_text),
    ]
    if args.sig_pointer:
        arms.append(("LEX+HoistedSig_ABAB", f"{args.sig_pointer.strip()}\n\n{lex_text}"))

    # Optional VRAM warmup call (excluded from statistics)
    if not args.skip_warmup:
        _ = run_ollama_arm(
            args.ollama_url,
            args.model,
            lex_text,
            user_task,
            None,
            0,
            "warmup",
            num_predict=args.num_predict,
            pass_substr=args.pass_substr,
            gpu_index=args.gpu_index,
            nvml_mode="none",
            cache_mode=args.cache_mode,
        )

    monitor = PersistentNvmlMonitor(
        args.ssh_nvml,
        gpu_index=args.gpu_index,
        interval_ms=100,
        nvml_mode=args.nvml_mode,
    )
    if monitor.enabled:
        monitor.start(wait_ready_s=4.0)

    all_trials: list[TrialMeasurement] = []
    by_arm: dict[str, list[TrialMeasurement]] = {name: [] for name, _ in arms}
    nvml_warned = False

    try:
        for idx in range(1, args.pairs + 1):
            ordered = arms if (idx % 2 == 1) else list(reversed(arms))
            for arm_name, sys_prompt in ordered:
                prior_turns: list[dict[str, str]] | None = None
                if args.cache_mode == "warm_prefix":
                    # Prime KV cache with exact system prompt (unmeasured) before timed Turn 2 hit
                    _ = run_ollama_arm(
                        args.ollama_url,
                        args.model,
                        sys_prompt,
                        f"Acknowledge readiness for session {idx} in one word.",
                        None,
                        0,
                        f"{arm_name}_prime",
                        num_predict=8,
                        pass_substr="",
                        gpu_index=args.gpu_index,
                        nvml_mode="none",
                        cache_mode="cold",
                    )
                    prior_turns = [
                        {"role": "user", "content": f"Acknowledge readiness for session {idx} in one word."},
                        {"role": "assistant", "content": "Ready."},
                    ]
                m = run_ollama_arm(
                    args.ollama_url,
                    args.model,
                    sys_prompt,
                    user_task,
                    args.ssh_nvml,
                    idx,
                    arm_name,
                    num_predict=args.num_predict,
                    pass_substr=args.pass_substr,
                    gpu_index=args.gpu_index,
                    nvml_mode=args.nvml_mode,
                    cache_mode=args.cache_mode,
                    prior_turns=prior_turns,
                    nvml_monitor=monitor,
                )
                if not nvml_warned and monitor.enabled and m.nvml_samples == 0:
                    print(
                        f"[WARN] NVML polling enabled (mode={args.nvml_mode}, gpu={args.gpu_index}) but 0 power samples captured.",
                        flush=True,
                    )
                    nvml_warned = True
                all_trials.append(m)
                by_arm[arm_name].append(m)
                print(
                    f"[pair {idx:02d}/{args.pairs}] {args.model} | {arm_name:20s} | mode={args.cache_mode} | "
                    f"PTok={m.prompt_tokens:4d} ETok={m.eval_tokens:3d} | TTFT={m.prompt_eval_ms:6.1f}ms Wall={m.wall_ms:7.1f}ms | "
                    f"{m.avg_watts if m.avg_watts is not None else 'N/A'} W | "
                    f"{m.joules if m.joules is not None else 'N/A'} J | pass={m.passed}",
                    flush=True,
                )
    finally:
        monitor.close()

    summary: dict[str, Any] = {
        "schema_version": 4,
        "cache_mode": args.cache_mode,
        "model": args.model,
        "node_label": args.node_label,
        "gpu_label": args.gpu_label,
        "pairs": args.pairs,
        "ctrl_sha3_512": hashlib.sha3_512(ctrl_text.encode("utf-8")).hexdigest()[:32],
        "lex_sha3_512": hashlib.sha3_512(lex_text.encode("utf-8")).hexdigest()[:32],
        "comparisons": {},
        "trials": [asdict(t) for t in all_trials],
    }
    ctrl_trials = by_arm["Control_ABAB"]
    for arm_name, _ in arms[1:]:
        summary["comparisons"][arm_name] = {
            "joules": summarize_paired_comparison(ctrl_trials, by_arm[arm_name], "joules"),
            "prefill_joules": summarize_paired_comparison(ctrl_trials, by_arm[arm_name], "prefill_joules"),
            "j_per_out_tok": summarize_paired_comparison(ctrl_trials, by_arm[arm_name], "j_per_out_tok"),
            "prompt_eval_ms": summarize_paired_comparison(ctrl_trials, by_arm[arm_name], "prompt_eval_ms"),
            "eval_tokens": summarize_paired_comparison(ctrl_trials, by_arm[arm_name], "eval_tokens"),
            "wall_ms": summarize_paired_comparison(ctrl_trials, by_arm[arm_name], "wall_ms"),
        }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if args.pg_dsn:
        n_ins = log_to_postgres(
            args.pg_dsn,
            args.defect_id,
            args.node_label,
            args.gpu_label,
            args.arch_class,
            all_trials,
        )
        print(f"DB_INSERTED: {n_ins} rows into silicon_runs", flush=True)

    print("SUMMARY_COMPARISONS:", json.dumps(summary["comparisons"], indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
