#!/usr/bin/env python3
"""Restartable V3-compatible dynamic-fabric LEX Code-Deed soak daemon.

Dynamically discovers active compute nodes from a PostgreSQL fabric registry
(public.compute_nodes), probes live /api/tags endpoints for approved Western/US
open-weight models (enforced via ModelPolicyGuard), routes work via V3
CapacityRouter (V2_STEERED vs V3_DENSE_ESCALATION), backfills SHA3-512
Cadastral BOMs on prompt_defects, and executes idempotent N=10 alternating
ABABAB bare-metal soaks in parallel across all reachable fabric nodes until
target_runs is reached.

Crash- and storm-resumable:
  - Skips any (defect_id, node_name, model_name) tuple already completed in
    silicon_runs (>= 2 * pairs rows).
  - Pauses gracefully whenever an external grid failover state file reports
    state == 'FAILOVER', resuming automatically upon recovery.
  - Re-scans compute_nodes between cycles so newly online nodes join and
    offline/storm-dropped nodes back off without crashing the daemon.

All hostnames, endpoints, and DSNs are supplied via CLI flags or environment
variables so this module stays 100% public-hygiene compliant.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Sequence
import concurrent.futures
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from lex_bench.adapters.base import ModelPolicyGuard
from lex_bench.cadastral_bom import backfill_cadastral_bom_postgres
from lex_bench.lexicon import RenderTier, RoutingRequest
from lex_bench.router import CapacityRouter

_IPV4_RE = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")
_PREFERRED_MODEL_ORDER = ("gemma4:26b", "gemma4:31b", "gpt-oss:20b", "gemma4:12b")
_P0_HINTS = ("anthropics/", "ukraine", "-ua", "_ua", "kyiv", "medlocalgpt", "llm-master-ua")
_CVE_P1_HINTS = ("langflow", "litellm", "langchain", "llama_index", "crewai", "autogen", "open-webui")


def classify_repo_priority(repo_full_name: str) -> int:
    """Assign execution priority tier for a GitHub repository slug.

    Args:
        repo_full_name (str): Repository identifier in ``owner/repo`` form.

    Returns:
        int: Priority tier where ``0`` marks P0 Anthropic or Ukrainian T0
        repositories, ``1`` marks high-criticality CVE REPL ecosystems, and
        ``2`` marks standard repositories.
    """
    repo_l = repo_full_name.lower()
    if any(h in repo_l for h in _P0_HINTS):
        return 0
    if any(h in repo_l for h in _CVE_P1_HINTS):
        return 1
    return 2


@dataclass(frozen=True, slots=True)
class FabricNode:
    """Live discovered compute fabric node ready for V3 soak dispatch.

    Attributes:
        hostname (str): Lowercased compute node hostname.
        node_type (str): Registry role (for example ``gpu_server`` or
            ``mac_client``).
        ollama_url (str): Reachable HTTP base URL for the node's Ollama API.
        gpu_label (str): Sanitized accelerator hardware descriptor.
        vram_gb (float): Estimated accelerator VRAM or unified memory in GB.
        live_models (tuple[str, ...]): Policy-approved model tags currently
            served by the node.
        nvml_mode (str): Power-polling mode forwarded to the soak script
            (``"ssh"`` or ``"none"``).
        ssh_nvml (str | None): Optional SSH host alias for remote NVML polling.
        gpu_index (int): CUDA device index passed to ``nvidia-smi -i``.
    """

    hostname: str
    node_type: str
    ollama_url: str
    gpu_label: str
    vram_gb: float
    live_models: tuple[str, ...]
    nvml_mode: str
    ssh_nvml: str | None
    gpu_index: int


@dataclass(frozen=True, slots=True)
class CodeDeedTask:
    """Single adjudicated Code Deed loaded from PostgreSQL ``prompt_defects``.

    Attributes:
        defect_id (int): Primary key of the defect row.
        repo_full_name (str): Target repository slug (``owner/repo``).
        status (str): Draft or review lifecycle state from ``github_issues``.
        words_before (int): Baseline uncompacted prompt word count.
        words_after (int): LEX-compacted prompt word count.
        ctrl_text (str): Verbatim uncompacted upstream Control prompt.
        lex_text (str): LEX-compacted candidate prompt.
        priority_tier (int): Dispatch tier (``0`` = P0/T0, ``1`` = CVE REPL,
            ``2`` = standard).
        lexentr_before (float): Baseline CVSS-scaled ``LEXentr`` entropy score.
    """

    defect_id: int
    repo_full_name: str
    status: str
    words_before: int
    words_after: int
    ctrl_text: str
    lex_text: str
    priority_tier: int  # 0 = Ukrainian T0, 1 = other non-excluded
    lexentr_before: float = 0.0


def parse_vram_gb(description: str) -> float:
    """Estimate accelerator VRAM or unified memory capacity in gigabytes.

    Args:
        description (str): Free-text hardware description from
            ``compute_nodes.description``.

    Returns:
        float: Parsed capacity in GB, defaulting to ``16.0`` if no ``GB`` token
        is present.
    """
    m = re.search(r"(\d+(?:\.\d+)?)\s*GB", description or "", re.IGNORECASE)
    return float(m.group(1)) if m else 16.0


def parse_gpu_label(description: str, node_type: str) -> str:
    """Extract a sanitized hardware descriptor from ``compute_nodes.description``.

    Strips inline IPv4 suffixes and truncates to 72 characters so telemetry
    labels remain concise and public-hygiene compliant.

    Args:
        description (str): Raw ``compute_nodes.description`` text.
        node_type (str): Node classification such as ``gpu_server`` or
            ``mac_client``.

    Returns:
        str: Clean accelerator label suitable for telemetry persistence.
    """
    desc = (description or "").strip()
    if not desc:
        return "Apple Silicon Unified" if node_type == "mac_client" else "CUDA Accelerator"
    cleaned = re.sub(r"\s*@\s*\d{1,3}(?:\.\d{1,3}){3}", "", desc)
    cleaned = re.sub(r"\s*@\s*\.\d{1,3}", "", cleaned)
    return cleaned[:72].strip(" -|()") or "Compute Accelerator"


def probe_ollama_models(ollama_url: str, timeout_s: float = 3.0) -> tuple[str, ...]:
    """Query an Ollama ``/api/tags`` endpoint and filter by model policy.

    Args:
        ollama_url (str): Base HTTP URL for the target Ollama service.
        timeout_s (float): HTTP socket timeout in seconds (default ``3.0``).

    Returns:
        tuple[str, ...]: Approved Western/US open-weight model tags accepted by
        ``ModelPolicyGuard``, or an empty tuple if the endpoint is unreachable.
    """
    try:
        req = urllib.request.Request(f"{ollama_url.rstrip('/')}/api/tags")
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return ()

    approved: list[str] = []
    for item in payload.get("models", []):
        name = str(item.get("name") or "").strip()
        if not name:
            continue
        try:
            ModelPolicyGuard.assert_allowed(name)
        except ValueError:
            continue
        approved.append(name)
    return tuple(approved)


def _load_ssh_hostname_map(ssh_config_path: Path | None = None) -> dict[str, str]:
    """Parse ``Host`` to ``HostName`` mappings from an SSH configuration file.

    Args:
        ssh_config_path (Path | None): Optional path to an SSH config file;
            defaults to ``~/.ssh/config`` when ``None``.

    Returns:
        dict[str, str]: Mapping from lowercased non-wildcard SSH host aliases
        to resolved target hostnames or IP strings.
    """
    cfg = ssh_config_path or (Path.home() / ".ssh" / "config")
    mapping: dict[str, str] = {}
    if not cfg.exists():
        return mapping
    current_aliases: list[str] = []
    for raw in cfg.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        key = parts[0].lower()
        if key == "host":
            current_aliases = [a.lower() for a in parts[1:] if "*" not in a]
        elif key == "hostname" and current_aliases:
            target = parts[1].strip()
            for alias in current_aliases:
                mapping[alias] = target
    return mapping


def parse_compute_node_rows(
    rows: Sequence[tuple[str, str, object, str]],
    *,
    exclude_hosts: set[str],
    gpu_index_map: dict[str, int],
    probe_fn: Callable[[str], Sequence[str]] = probe_ollama_models,
    ssh_hostname_map: dict[str, str] | None = None,
) -> list[FabricNode]:
    """Deduplicate active ``compute_nodes`` rows by endpoint and probe live models.

    Args:
        rows (Sequence[tuple[str, str, object, str]]): Sequence of
            ``(hostname, node_type, services, description)`` tuples queried
            from ``public.compute_nodes``.
        exclude_hosts (set[str]): Lowercased hostnames to exclude from dispatch.
        gpu_index_map (dict[str, int]): Per-hostname override mapping to CUDA
            GPU device indices.
        probe_fn (Callable[[str], Sequence[str]]): Callable taking an Ollama
            base URL and returning policy-approved live model tags.
        ssh_hostname_map (dict[str, str] | None): Optional preloaded SSH alias
            to hostname lookup table; loaded from ``~/.ssh/config`` when
            ``None``.

    Returns:
        list[FabricNode]: Reachable, deduplicated compute nodes hosting at
        least one policy-approved Ollama model.
    """
    nodes: list[FabricNode] = []
    seen_endpoints: set[str] = set()
    ssh_map = ssh_hostname_map if ssh_hostname_map is not None else _load_ssh_hostname_map()

    for hostname, node_type, services, desc in rows:
        host_key = str(hostname).strip()
        if host_key.lower() in exclude_hosts:
            continue
        svc_list = services if isinstance(services, list) else []
        for svc in svc_list:
            if not isinstance(svc, dict) or svc.get("name") != "ollama":
                continue
            port = int(svc.get("port", 11434))
            endpoint_host = str(svc.get("host") or "").strip()
            if not endpoint_host:
                m = _IPV4_RE.search(desc or "")
                if m:
                    endpoint_host = m.group(1)
            if not endpoint_host:
                endpoint_host = ssh_map.get(host_key.lower(), host_key)
            url = f"http://{endpoint_host}:{port}"
            if url in seen_endpoints:
                continue
            seen_endpoints.add(url)

            live = probe_fn(url)
            if not live:
                continue
            is_cuda = node_type == "gpu_server" or (
                node_type == "workstation" and ("nvidia" in (desc or "").lower() or "rtx" in (desc or "").lower() or "tesla" in (desc or "").lower())
            )
            gpu_idx = int(gpu_index_map.get(host_key, gpu_index_map.get(host_key.lower(), 0)))
            nvml_mode = "ssh" if is_cuda else "none"
            ssh_alias = host_key.lower() if is_cuda else None
            nodes.append(
                FabricNode(
                    hostname=host_key.lower(),
                    node_type=str(node_type),
                    ollama_url=url,
                    gpu_label=parse_gpu_label(desc, str(node_type)),
                    vram_gb=parse_vram_gb(desc),
                    live_models=tuple(live),
                    nvml_mode=nvml_mode,
                    ssh_nvml=ssh_alias,
                    gpu_index=gpu_idx,
                )
            )
    return nodes


def discover_live_fabric(
    fabric_dsn: str,
    *,
    exclude_hosts: set[str],
    gpu_index_map: dict[str, int],
) -> list[FabricNode]:
    """Query ``public.compute_nodes`` and return live policy-approved workers.

    Args:
        fabric_dsn (str): PostgreSQL DSN hosting the ``public.compute_nodes``
            fabric registry table.
        exclude_hosts (set[str]): Lowercased hostnames to skip during discovery.
        gpu_index_map (dict[str, int]): Mapping from hostname to CUDA GPU index.

    Returns:
        list[FabricNode]: Active fabric nodes that responded with at least one
        policy-approved Ollama model.
    """
    import psycopg2

    conn = psycopg2.connect(fabric_dsn)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT hostname, node_type, services, coalesce(description, '')
                FROM public.compute_nodes
                WHERE is_active = true
                ORDER BY id ASC
                """
            )
            rows: list[tuple[str, str, object, str]] = [
                (str(h), str(t), s, str(d)) for h, t, s, d in cur.fetchall()
            ]
    finally:
        conn.close()
    return parse_compute_node_rows(rows, exclude_hosts=exclude_hosts, gpu_index_map=gpu_index_map)


def select_models_for_node(
    node: FabricNode,
    deed: CodeDeedTask,
    *,
    allowed_models: tuple[str, ...] = _PREFERRED_MODEL_ORDER,
) -> list[str]:
    """Use V3 ``CapacityRouter`` to order valid soak models for a node and deed.

    Restricts 31B dense models to nodes with at least 30 GB of VRAM/UMA to
    avoid catastrophic host-memory spill.

    Args:
        node (FabricNode): Candidate compute fabric node.
        deed (CodeDeedTask): Code Deed whose length and routing needs determine
            dense escalation eligibility.
        allowed_models (tuple[str, ...]): Ordered tuple of preferred model tags.

    Returns:
        list[str]: Ordered list of live model tags eligible to benchmark
        ``deed`` on ``node``.
    """
    req = RoutingRequest(
        task_id=f"deed-{deed.defect_id}",
        word_count=deed.words_before,
        ocr_char_count=None,
        requires_zero_slip_orthography=(deed.words_before > 1800),
        requires_open_world_recall=False,
        context_tokens=max(1024, deed.words_before * 2),
        vram_gb_budget=node.vram_gb,
    )
    decision = CapacityRouter.route(req)
    live_set = set(node.live_models)
    ordered: list[str] = []

    if decision.selected_tier == RenderTier.V3_DENSE_ESCALATION and node.vram_gb >= 30.0:
        if "gemma4:31b" in live_set:
            ordered.append("gemma4:31b")
    for m in allowed_models:
        if m in live_set and m not in ordered:
            # Skip 31B Dense on <30 GB VRAM nodes to avoid catastrophic DDR spill
            if "31b" in m and node.vram_gb < 30.0:
                continue
            ordered.append(m)
    return ordered


def is_grid_in_failover(failover_state_file: Path | None) -> bool:
    """Return whether the external power-grid state file signals failover or drain.

    In-flight soak calls finish cleanly and commit to Postgres before the worker
    pauses new dispatch (graceful drain without killing active runs).

    Args:
        failover_state_file (Path | None): Optional path to the JSON power-state
            telemetry file produced by an external grid monitor.

    Returns:
        bool: ``True`` when ``state`` or ``power_mode`` reports ``FAILOVER``,
        ``DRAIN``, or ``LOW_POWER``; ``False`` otherwise or when unreadable.
    """
    if failover_state_file is None or not failover_state_file.exists():
        return False
    try:
        data = json.loads(failover_state_file.read_text(encoding="utf-8"))
        st = str(data.get("state", "NORMAL")).upper()
        pm = str(data.get("power_mode", "NORMAL")).upper()
        return st in ("FAILOVER", "DRAIN", "LOW_POWER") or pm in ("DRAIN", "LOW_POWER")
    except Exception:
        return False


def load_code_deeds(pg_dsn: str) -> list[CodeDeedTask]:
    """Load non-excluded Code Deeds with complete Control and LEX prompt texts.

    Orders deeds by repository priority tier (P0/T0 first), descending baseline
    ``LEXentr`` score, and ascending ``defect_id``.

    Args:
        pg_dsn (str): PostgreSQL DSN for the ``lex_telemetry`` database.

    Returns:
        list[CodeDeedTask]: Prioritized list of soak-ready Code Deed tasks.
    """
    import psycopg2

    conn = psycopg2.connect(pg_dsn)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT pd.defect_id, pd.repo_full_name, coalesce(gi.status, 'drafted'),
                       pd.words_before, pd.words_after,
                       coalesce(pd.non_dense_text, ''), coalesce(pd.compacted_text, ''),
                       coalesce((pd.data_struct_json->'cadastral_bom'->'boundary_survey'->>'entropy_before')::double precision, 0.0)
                FROM prompt_defects pd
                LEFT JOIN github_issues gi ON gi.defect_id = pd.defect_id
                WHERE coalesce(gi.status, 'drafted') NOT IN ('excluded_prc', 'excluded_ru')
                  AND length(coalesce(pd.non_dense_text, '')) > 40
                  AND length(coalesce(pd.compacted_text, '')) > 20
                ORDER BY pd.defect_id ASC
                """
            )
            deeds: list[CodeDeedTask] = []
            for did, repo, status, wb, wa, ctrl, lex, ent_before in cur.fetchall():
                prio = classify_repo_priority(str(repo))
                deeds.append(
                    CodeDeedTask(
                        defect_id=int(did),
                        repo_full_name=str(repo),
                        status=str(status),
                        words_before=int(wb),
                        words_after=int(wa),
                        ctrl_text=str(ctrl),
                        lex_text=str(lex),
                        priority_tier=prio,
                        lexentr_before=float(ent_before or 0.0),
                    )
                )
            # Highest CRITICAL LEXentr score first within each tier (T0 Ukrainian prioritized)
            deeds.sort(key=lambda d: (d.priority_tier, -d.lexentr_before, d.defect_id))
            return deeds
    finally:
        conn.close()


def fetch_progress_snapshot(pg_dsn: str) -> tuple[int, dict[tuple[int, str, str], int]]:
    """Query global soak run count and per-tuple completion counts from Postgres.

    Args:
        pg_dsn (str): PostgreSQL DSN for the ``lex_telemetry`` database.

    Returns:
        tuple[int, dict[tuple[int, str, str], int]]: Two-tuple containing the
        total row count in ``silicon_runs`` and a dictionary mapping
        ``(defect_id, lower_node_name, model_name)`` to completed ABABAB row
        counts.
    """
    import psycopg2

    conn = psycopg2.connect(pg_dsn)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM silicon_runs")
            total = int(cur.fetchone()[0])
            cur.execute(
                """
                SELECT defect_id, lower(node_name), model_name, COUNT(*)
                FROM silicon_runs
                WHERE arm IN ('Control_ABAB', 'LEX_ABAB')
                GROUP BY defect_id, lower(node_name), model_name
                """
            )
            completed = {(int(d), str(n), str(m)): int(c) for d, n, m, c in cur.fetchall()}
            return total, completed
    finally:
        conn.close()


def write_daemon_state(state_file: Path, payload: dict[str, object]) -> None:
    """Atomically write daemon heartbeat metadata as indented JSON.

    Args:
        state_file (Path): Destination heartbeat JSON path.
        payload (dict[str, object]): Serializable status dictionary describing
            daemon progress, cycle count, and live fabric nodes.
    """
    state_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = state_file.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tmp.replace(state_file)


def plan_model_grouped_jobs(
    node: FabricNode,
    deeds: list[CodeDeedTask],
    *,
    allowed_models: tuple[str, ...] = _PREFERRED_MODEL_ORDER,
) -> list[tuple[str, CodeDeedTask]]:
    """Order ``(model, deed)`` jobs grouped by model to avoid VRAM thrashing.

    Args:
        node (FabricNode): Compute node for which the job queue is planned.
        deeds (list[CodeDeedTask]): Prioritized Code Deeds eligible for soaking.
        allowed_models (tuple[str, ...]): Ordered preference tuple of allowed
            model tags.

    Returns:
        list[tuple[str, CodeDeedTask]]: Sequence of ``(model_tag, deed)`` pairs
        grouped by pinned model tag so weights stay resident across deeds.
    """
    live_set = set(node.live_models)
    candidate_models: list[str] = []
    # Prefer 31B Dense first on >=30 GB nodes when any deed triggers V3 escalation, else 26B MoE first
    any_v3_dense = node.vram_gb >= 30.0 and "gemma4:31b" in live_set and any(d.words_before > 1800 for d in deeds)
    if any_v3_dense:
        candidate_models.append("gemma4:31b")
    for m in allowed_models:
        if m in live_set and m not in candidate_models:
            if "31b" in m and node.vram_gb < 30.0:
                continue
            candidate_models.append(m)

    jobs: list[tuple[str, CodeDeedTask]] = []
    for model in candidate_models:
        for deed in deeds:
            if model in select_models_for_node(node, deed, allowed_models=allowed_models):
                jobs.append((model, deed))
    return jobs


def run_node_worker(
    node: FabricNode,
    deeds: list[CodeDeedTask],
    *,
    pg_dsn: str,
    pairs: int,
    target_runs: int,
    out_dir: Path,
    stage_root: Path,
    failover_state_file: Path | None,
    stop_event: threading.Event,
    completed_lock: threading.Lock,
    completed_map: dict[tuple[int, str, str], int],
    soak_script: Path,
) -> int:
    """Execute model-grouped ABABAB soak batches on a single live fabric node.

    Skips already-completed ``(defect_id, hostname, model)`` combinations,
    honors grid-failover pause signals, stops cleanly once ``target_runs`` is
    reached globally, and backs off after three consecutive batch failures.

    Args:
        node (FabricNode): Target compute fabric worker node.
        deeds (list[CodeDeedTask]): Prioritized Code Deeds to benchmark.
        pg_dsn (str): PostgreSQL DSN for telemetry reads and writes.
        pairs (int): Number of alternating ABABAB pairs per soak batch.
        target_runs (int): Global ``silicon_runs`` row target at which all
            workers stop cleanly.
        out_dir (Path): Root directory for per-node JSON soak summaries.
        stage_root (Path): Volatile staging directory for temporary prompt files.
        failover_state_file (Path | None): Optional path to grid failover state
            JSON checked before dispatching each batch.
        stop_event (threading.Event): Shared event signaling global shutdown.
        completed_lock (threading.Lock): Lock guarding ``completed_map``.
        completed_map (dict[tuple[int, str, str], int]): Shared completion
            counts keyed by ``(defect_id, hostname, model)``.
        soak_script (Path): Path to ``scripts/run_wilcoxon_abab_soak.py``.

    Returns:
        int: Count of soak batches that completed with exit code ``0`` on this
        worker during the current cycle.
    """
    executed_batches = 0
    consecutive_errors = 0
    required_rows = 2 * pairs

    for model, deed in plan_model_grouped_jobs(node, deeds):
        if stop_event.is_set():
            break

        while is_grid_in_failover(failover_state_file) and not stop_event.is_set():
            print(f"[{node.hostname}] PAUSED: grid failover active; sleeping 15s", flush=True)
            time.sleep(15)

        total_now, fresh_completed = fetch_progress_snapshot(pg_dsn)
        with completed_lock:
            completed_map.update(fresh_completed)
            already = completed_map.get((deed.defect_id, node.hostname, model), 0)
        if total_now >= target_runs:
            print(f"[{node.hostname}] TARGET REACHED ({total_now} >= {target_runs}); stopping cleanly", flush=True)
            stop_event.set()
            return executed_batches
        if already >= required_rows:
            continue

        arch = "Dense" if ("31b" in model or "12b" in model) else "MoE"
        safe_repo = deed.repo_full_name.replace("/", "__")
        out_json = out_dir / node.hostname / f"d{deed.defect_id}_{safe_repo}__{model.replace(':', '_')}.json"
        tmp_dir = Path(tempfile.mkdtemp(prefix=f"lex_v3_{node.hostname}_d{deed.defect_id}_", dir=str(stage_root)))
        try:
            ctrl_file = tmp_dir / "ctrl.txt"
            lex_file = tmp_dir / "lex.txt"
            ctrl_file.write_text(deed.ctrl_text, encoding="utf-8")
            lex_file.write_text(deed.lex_text, encoding="utf-8")
            cmd = [
                sys.executable,
                str(soak_script),
                "--ollama-url", node.ollama_url,
                "--model", model,
                "--ctrl-file", str(ctrl_file),
                "--lex-file", str(lex_file),
                "--pairs", str(pairs),
                "--out-json", str(out_json),
                "--pg-dsn", pg_dsn,
                "--defect-id", str(deed.defect_id),
                "--node-label", node.hostname,
                "--gpu-label", node.gpu_label,
                "--arch-class", arch,
                "--gpu-index", str(node.gpu_index),
                "--nvml-mode", node.nvml_mode,
                "--user-task", "Execute your core task concisely on a representative sample input.",
                "--pass-substr", "",
                "--num-predict", "120",
            ]
            if node.ssh_nvml:
                cmd.extend(["--ssh-nvml", node.ssh_nvml])
            print(
                f"[{node.hostname}] START defect={deed.defect_id} ({deed.repo_full_name}) | "
                f"model={model} ({arch}) | total={total_now}/{target_runs}",
                flush=True,
            )
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            if res.returncode == 0:
                executed_batches += 1
                consecutive_errors = 0
                with completed_lock:
                    completed_map[(deed.defect_id, node.hostname, model)] = required_rows
                print(
                    f"[{node.hostname}] DONE defect={deed.defect_id} ({deed.repo_full_name}) | model={model}",
                    flush=True,
                )
            else:
                consecutive_errors += 1
                err_tail = (res.stderr or res.stdout or "").strip().splitlines()[-1:] or ["unknown error"]
                print(
                    f"[{node.hostname}] WARN defect={deed.defect_id} model={model} rc={res.returncode}: {err_tail[0][:180]}",
                    flush=True,
                )
                if consecutive_errors >= 3:
                    print(f"[{node.hostname}] BACKOFF: 3 consecutive failures; yielding node for next fabric scan", flush=True)
                    return executed_batches
        except Exception as exc:
            consecutive_errors += 1
            print(f"[{node.hostname}] EXC defect={deed.defect_id} model={model}: {exc}", flush=True)
            if consecutive_errors >= 3:
                return executed_batches
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
    return executed_batches


def main(argv: list[str] | None = None) -> int:
    """Run the restartable dynamic V3 fabric soak daemon until target completion.

    Args:
        argv (list[str] | None): Optional CLI argument vector; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        int: Exit code ``0`` when ``target_runs`` is reached or the unique work
        queue is exhausted, or ``2`` when required DSN flags are missing.
    """
    parser = argparse.ArgumentParser(description="Restartable dynamic V3 fabric LEX soak daemon.")
    parser.add_argument("--pg-dsn", default=os.environ.get("LEX_TELEMETRY_DSN", ""), help="Telemetry Postgres DSN.")
    parser.add_argument("--fabric-pg-dsn", default=os.environ.get("FABRIC_PG_DSN", ""), help="Fabric compute_nodes DSN.")
    parser.add_argument("--study-id", default="STUDY-20261227-SOAK2", help="Canonical study ID.")
    parser.add_argument("--target-runs", type=int, default=2050, help="Target total silicon_runs count.")
    parser.add_argument("--pairs", type=int, default=10, help="Alternating ABABAB pairs per soak.")
    parser.add_argument("--exclude-hosts", nargs="*", default=[], help="Hostnames to skip (case-insensitive).")
    parser.add_argument("--exclude-models", nargs="*", default=[], help="Model tags to skip (case-insensitive).")
    parser.add_argument("--gpu-index-map", default="{}", help="JSON map of hostname->CUDA GPU index.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for JSON soak outputs.")
    parser.add_argument("--stage-root", type=Path, default=Path("/dev/shm"), help="Volatile RAMDisk root.")
    parser.add_argument("--state-file", type=Path, required=True, help="Atomic daemon state JSON path.")
    parser.add_argument("--failover-state-file", type=Path, default=None, help="Optional Emporia failover state JSON.")
    parser.add_argument("--rescan-sec", type=int, default=30, help="Seconds between dynamic fabric rescans.")
    args = parser.parse_args(argv)

    if not args.pg_dsn or not args.fabric_pg_dsn:
        parser.error("Provide --pg-dsn (or $LEX_TELEMETRY_DSN) and --fabric-pg-dsn (or $FABRIC_PG_DSN).")
        return 2

    args.out_dir.mkdir(parents=True, exist_ok=True)
    exclude_hosts = {h.lower() for h in args.exclude_hosts}
    exclude_models = {m.lower() for m in args.exclude_models}
    gpu_index_map = {str(k): int(v) for k, v in json.loads(args.gpu_index_map).items()}
    soak_script = ROOT / "scripts" / "run_wilcoxon_abab_soak.py"

    # 1. Idempotently seal full typed UserStory + DataStruct + Cadastral BOM onto all existing prompt_defects
    n_bom, bom_root = backfill_cadastral_bom_postgres(args.pg_dsn, study_id=args.study_id)
    print(f"[CADASTRAL-BOM] Sealed {n_bom} Code Deeds | ledger_sha3_512={bom_root[:24]}...", flush=True)

    cycle = 0
    while True:
        cycle += 1
        total_now, completed_map = fetch_progress_snapshot(args.pg_dsn)
        if total_now >= args.target_runs:
            write_daemon_state(
                args.state_file,
                {
                    "updated_at": datetime.datetime.now().isoformat(),
                    "state": "COMPLETED",
                    "total_runs": total_now,
                    "target_runs": args.target_runs,
                    "cadastral_bom_count": n_bom,
                    "cadastral_bom_root_sha3_512": bom_root,
                },
            )
            print(f"=== [V3-FABRIC] TARGET COMPLETE: {total_now} >= {args.target_runs} silicon_runs ===", flush=True)
            return 0

        if is_grid_in_failover(args.failover_state_file):
            write_daemon_state(
                args.state_file,
                {
                    "updated_at": datetime.datetime.now().isoformat(),
                    "state": "PAUSED_FAILOVER",
                    "total_runs": total_now,
                    "target_runs": args.target_runs,
                },
            )
            print(f"[V3-FABRIC] Cycle {cycle}: grid FAILOVER active; sleeping {args.rescan_sec}s", flush=True)
            time.sleep(args.rescan_sec)
            continue

        nodes = discover_live_fabric(
            args.fabric_pg_dsn,
            exclude_hosts=exclude_hosts,
            gpu_index_map=gpu_index_map,
        )
        if exclude_models:
            filtered_nodes: list[FabricNode] = []
            for n in nodes:
                kept = tuple(m for m in n.live_models if m.lower() not in exclude_models)
                if kept:
                    filtered_nodes.append(
                        FabricNode(
                            hostname=n.hostname,
                            node_type=n.node_type,
                            ollama_url=n.ollama_url,
                            gpu_label=n.gpu_label,
                            vram_gb=n.vram_gb,
                            live_models=kept,
                            nvml_mode=n.nvml_mode,
                            ssh_nvml=n.ssh_nvml,
                            gpu_index=n.gpu_index,
                        )
                    )
            nodes = filtered_nodes
        deeds = load_code_deeds(args.pg_dsn)
        print(
            f"\n=== [V3-FABRIC] Cycle {cycle} | runs={total_now}/{args.target_runs} | "
            f"live_nodes={len(nodes)} ({', '.join(n.hostname for n in nodes)}) | deeds={len(deeds)} ===",
            flush=True,
        )
        write_daemon_state(
            args.state_file,
            {
                "updated_at": datetime.datetime.now().isoformat(),
                "state": "RUNNING",
                "cycle": cycle,
                "total_runs": total_now,
                "target_runs": args.target_runs,
                "cadastral_bom_count": n_bom,
                "cadastral_bom_root_sha3_512": bom_root,
                "live_nodes": [asdict(n) for n in nodes],
            },
        )
        if not nodes or not deeds:
            time.sleep(args.rescan_sec)
            continue

        stop_event = threading.Event()
        completed_lock = threading.Lock()
        batches_done = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(nodes)) as pool:
            futs = [
                pool.submit(
                    run_node_worker,
                    node,
                    deeds,
                    pg_dsn=args.pg_dsn,
                    pairs=args.pairs,
                    target_runs=args.target_runs,
                    out_dir=args.out_dir,
                    stage_root=args.stage_root,
                    failover_state_file=args.failover_state_file,
                    stop_event=stop_event,
                    completed_lock=completed_lock,
                    completed_map=completed_map,
                    soak_script=soak_script,
                )
                for node in nodes
            ]
            for fut in concurrent.futures.as_completed(futs):
                try:
                    batches_done += int(fut.result())
                except Exception as exc:
                    print(f"[V3-FABRIC] Worker exception: {exc}", flush=True)

        total_after, _ = fetch_progress_snapshot(args.pg_dsn)
        if total_after >= args.target_runs:
            continue
        if batches_done == 0:
            print(f"[V3-FABRIC] Exhausted all unique (defect, node, model) combinations at {total_after} runs.", flush=True)
            write_daemon_state(
                args.state_file,
                {
                    "updated_at": datetime.datetime.now().isoformat(),
                    "state": "EXHAUSTED_QUEUE",
                    "total_runs": total_after,
                    "target_runs": args.target_runs,
                    "cadastral_bom_count": n_bom,
                    "cadastral_bom_root_sha3_512": bom_root,
                },
            )
            return 0
        time.sleep(args.rescan_sec)


if __name__ == "__main__":
    raise SystemExit(main())
