#!/usr/bin/env python3
"""Dynamic JSON-Config Fabric Load/Drain Controller for LEX v4 Benchmarks.

Orchestrates four hostile-referee-hardened v4 evaluation phases across a
heterogeneous compute fabric driven entirely by a hot-reloaded JSON config file
(zero daemon restarts required to add, load, pause, or gracefully drain nodes):

  1. ``task_eval``    : 12-case paired Control vs. LEX deterministic accuracy &
                        NISTAML.061-067 prompt-injection suite (``task_eval_runs``).
  2. ``prefill_only`` : 1-token-decode NVML prefill isolation (zero decode-length
                        confounder -> pure prefill TTFT & NVML Joules).
  3. ``cold``         : Full-decode alternating ABABAB with v4 telemetry
                        (``eval_tokens``, ``prompt_eval_ms``, ``eval_ms``,
                        ``prefill_joules``, ``decode_joules``, ``j_per_out_tok``).
  4. ``warm_prefix``  : 2-turn warm KV-cache prefix-hit NVML measurement.

Live Node Lifecycle States (hot-reloaded from ``--fabric-config`` every poll):
  - ``active``   : Auto-probes ``/api/tags`` and spawns a worker thread as soon
                   as the node comes online (supports hot-boot join).
  - ``draining`` : Immediately halts new batch dispatch, lets the active
                   in-flight NVML batch finish and commit cleanly to Postgres,
                   records ``drained`` in ``--state-file`` (safe to power off),
                   and exits the worker thread without disrupting peer nodes.
  - ``paused``   : Pauses between batches without releasing the worker slot.
  - ``disabled`` : Immediately drains and excludes the node from dispatch.

All hostnames, endpoints, and DSNs live solely in external runtime JSON configs
or environment variables so this script remains 100% public-hygiene compliant.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
import threading
import time
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from run_wilcoxon_abab_soak import PersistentNvmlMonitor

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from lex_bench.adapters.base import ModelPolicyGuard
from lex_bench.v4_accuracy_suite import (
    V4_ACCURACY_CASES,
    execute_task_eval_arm,
    log_task_evals_postgres,
    summarize_task_evals,
)

VALID_NODE_STATES = frozenset({"active", "draining", "paused", "disabled"})
VALID_GLOBAL_MODES = frozenset({"active", "drain", "pause", "stop"})
VALID_PHASES = ("task_eval", "prefill_only", "cold", "warm_prefix")


@dataclass(frozen=True, slots=True)
class DynamicNodeSpec:
    """Declarative per-node entry parsed from the hot-reloaded fabric JSON.

    Attributes:
        hostname (str): Unique lowercased node identifier.
        node_type (str): Role label (for example ``"gpu_server"``,
            ``"edge_node"``, or ``"mac_client"``).
        ollama_url (str): HTTP base URL for the node's Ollama API.
        gpu_label (str): Anonymized hardware descriptor stored in telemetry.
        vram_gb (float): Available VRAM or unified memory in gigabytes.
        nvml_mode (str): Power-polling mode (``"ssh"``, ``"local"``, or
            ``"none"``).
        ssh_nvml (str | None): Optional SSH host alias for remote NVML capture.
        gpu_index (int): CUDA GPU index passed to ``nvidia-smi -i``.
        models (tuple[str, ...]): Optional explicit model allowlist; empty
            tuple means use all policy-approved models from ``/api/tags``.
        state (str): Live lifecycle state (``"active"``, ``"draining"``,
            ``"paused"``, or ``"disabled"``).
    """

    hostname: str
    node_type: str
    ollama_url: str
    gpu_label: str
    vram_gb: float
    nvml_mode: str = "none"
    ssh_nvml: str | None = None
    gpu_index: int = 0
    models: tuple[str, ...] = ()
    state: str = "active"


@dataclass(frozen=True, slots=True)
class DynamicFabricConfig:
    """Parsed snapshot of the hot-reloaded v4 fabric control JSON file.

    Attributes:
        schema_version (int): Config schema version (``4``).
        study_id (str): Canonical v4 study identifier.
        global_mode (str): Cluster-wide mode (``"active"``, ``"drain"``,
            ``"pause"``, or ``"stop"``).
        target_v4_runs (int): Target total ``schema_version = 4`` rows in
            ``silicon_runs``.
        pairs_per_batch (int): Alternating ABABAB pairs per batch.
        poll_interval_sec (int): Controller config-reload period in seconds.
        min_word_retention (float): Lower clean-cohort retention bound
            (default ``0.14``).
        max_word_retention (float): Upper clean-cohort retention bound
            (default ``0.99``).
        enabled_phases (tuple[str, ...]): Ordered v4 execution phases.
        exclude_models (tuple[str, ...]): Lowercased model tags to skip globally.
        shard_nodes (bool): When ``True``, stagger each active node's starting
            offset across the clean deed corpus to maximize unique-repo breadth
            before cross-silicon replication.
        deed_refresh_sec (int): Seconds between live Postgres ``prompt_defects``
            corpus reloads (picks up newly ingested repos without restart).
        nodes (tuple[DynamicNodeSpec, ...]): Declarative compute node specs.
    """

    schema_version: int = 4
    study_id: str = "STUDY-20261229-SOAK4"
    global_mode: str = "active"
    target_v4_runs: int = 2400
    pairs_per_batch: int = 10
    poll_interval_sec: int = 5
    min_word_retention: float = 0.14
    max_word_retention: float = 0.99
    enabled_phases: tuple[str, ...] = VALID_PHASES
    exclude_models: tuple[str, ...] = ("gpt-oss:20b",)
    shard_nodes: bool = True
    deed_refresh_sec: int = 60
    nodes: tuple[DynamicNodeSpec, ...] = ()


@dataclass(frozen=True, slots=True)
class CleanCodeDeed:
    """Clean-cohort Code Deed passing v4 retention-floor quality gates.

    Attributes:
        defect_id (int): Primary key in ``prompt_defects``.
        repo_full_name (str): Repository slug (``owner/repo``).
        words_before (int): Baseline Control word count.
        words_after (int): LEX compacted word count.
        retention_ratio (float): Exact ``words_after / words_before`` ratio.
        ctrl_text (str): Baseline Control prompt text.
        lex_text (str): LEX compacted prompt text.
    """

    defect_id: int
    repo_full_name: str
    words_before: int
    words_after: int
    retention_ratio: float
    ctrl_text: str
    lex_text: str


@dataclass
class NodeRuntimeStatus:
    """Mutable live status tracked per worker for ``--state-file`` telemetry.

    Attributes:
        hostname (str): Lowercased node identifier.
        desired_state (str): Most recently loaded JSON desired state.
        runtime_state (str): Live worker state (``"waiting_online"``,
            ``"running"``, ``"draining"``, ``"drained"``, ``"paused"``,
            ``"offline_backoff"``, or ``"disabled"``).
        live_models (list[str]): Approved live Ollama models discovered.
        current_job (str): Description of the active in-flight batch, if any.
        batches_completed (int): Total completed v4 batches in this session.
        task_eval_completed (bool): Whether the 12-case accuracy suite finished.
        last_update (str): ISO-8601 timestamp of last state transition.
    """

    hostname: str
    desired_state: str
    runtime_state: str = "waiting_online"
    live_models: list[str] = field(default_factory=list)
    current_job: str = ""
    batches_completed: int = 0
    task_eval_completed: bool = False
    last_update: str = ""


def load_fabric_config(path: Path) -> DynamicFabricConfig:
    """Load and validate a v4 dynamic JSON fabric configuration file.

    Args:
        path (Path): Filesystem path to the JSON fabric control file.

    Returns:
        DynamicFabricConfig: Validated immutable configuration snapshot.

    Raises:
        ValueError: If ``global_mode``, a node ``state``, or a phase name is
            invalid.
    """
    raw = json.loads(path.read_text(encoding="utf-8"))
    global_mode = str(raw.get("global_mode", "active")).lower().strip()
    if global_mode not in VALID_GLOBAL_MODES:
        raise ValueError(f"Invalid global_mode {global_mode!r}; expected one of {sorted(VALID_GLOBAL_MODES)}")

    phases_raw = raw.get("enabled_phases", list(VALID_PHASES))
    phases = tuple(str(p).strip() for p in phases_raw)
    bad_phases = [p for p in phases if p not in VALID_PHASES]
    if bad_phases:
        raise ValueError(f"Invalid enabled_phases {bad_phases!r}; expected subset of {VALID_PHASES}")

    nodes: list[DynamicNodeSpec] = []
    seen_hosts: set[str] = set()
    for item in raw.get("nodes", []):
        host = str(item["hostname"]).lower().strip()
        if not host or host in seen_hosts:
            continue
        seen_hosts.add(host)
        nstate = str(item.get("state", "active")).lower().strip()
        if nstate not in VALID_NODE_STATES:
            raise ValueError(f"Invalid node state {nstate!r} for {host}; expected {sorted(VALID_NODE_STATES)}")
        nodes.append(
            DynamicNodeSpec(
                hostname=host,
                node_type=str(item.get("node_type", "gpu_server")),
                ollama_url=str(item["ollama_url"]).rstrip("/"),
                gpu_label=str(item.get("gpu_label", "Compute Accelerator")),
                vram_gb=float(item.get("vram_gb", 16.0)),
                nvml_mode=str(item.get("nvml_mode", "none")).lower(),
                ssh_nvml=item.get("ssh_nvml"),
                gpu_index=int(item.get("gpu_index", 0)),
                models=tuple(str(m).strip() for m in item.get("models", []) if str(m).strip()),
                state=nstate,
            )
        )

    return DynamicFabricConfig(
        schema_version=int(raw.get("schema_version", 4)),
        study_id=str(raw.get("study_id", "STUDY-20261229-SOAK4")),
        global_mode=global_mode,
        target_v4_runs=int(raw.get("target_v4_runs", 2400)),
        pairs_per_batch=max(1, int(raw.get("pairs_per_batch", 10))),
        poll_interval_sec=max(1, int(raw.get("poll_interval_sec", 5))),
        min_word_retention=float(raw.get("min_word_retention", 0.14)),
        max_word_retention=float(raw.get("max_word_retention", 0.99)),
        enabled_phases=phases,
        exclude_models=tuple(str(m).lower().strip() for m in raw.get("exclude_models", ["gpt-oss:20b"])),
        shard_nodes=bool(raw.get("shard_nodes", True)),
        deed_refresh_sec=max(10, int(raw.get("deed_refresh_sec", 60))),
        nodes=tuple(nodes),
    )


def mutate_fabric_config_atomic(
    path: Path,
    *,
    set_global: str | None = None,
    set_node: tuple[str, str] | None = None,
    upsert_node_json: str | None = None,
) -> dict[str, Any]:
    """Atomically update a live v4 JSON fabric config for zero-downtime load/drain.

    Writes changes to a sibling ``.tmp`` file and calls ``os.replace`` so the
    running controller never observes a truncated JSON payload.

    Args:
        path (Path): Path to the live JSON fabric config file.
        set_global (str | None): Optional new ``global_mode`` value.
        set_node (tuple[str, str] | None): Optional ``(hostname, new_state)``
            pair to transition a node between ``active``, ``draining``,
            ``paused``, and ``disabled``.
        upsert_node_json (str | None): Optional JSON object string describing a
            node to add or update dynamically at runtime.

    Returns:
        dict[str, Any]: Updated raw JSON configuration dictionary.

    Raises:
        ValueError: If a requested mode, state, or target hostname is invalid.
    """
    raw: dict[str, Any] = dict(json.loads(path.read_text(encoding="utf-8")))
    if set_global is not None:
        gm = set_global.lower().strip()
        if gm not in VALID_GLOBAL_MODES:
            raise ValueError(f"Invalid global_mode: {gm!r}")
        raw["global_mode"] = gm

    if upsert_node_json is not None:
        node_obj = json.loads(upsert_node_json)
        host = str(node_obj["hostname"]).lower().strip()
        node_obj["hostname"] = host
        nstate = str(node_obj.get("state", "active")).lower().strip()
        if nstate not in VALID_NODE_STATES:
            raise ValueError(f"Invalid node state: {nstate!r}")
        node_obj["state"] = nstate
        nodes_list: list[dict[str, Any]] = list(raw.get("nodes", []))
        replaced = False
        for i, existing in enumerate(nodes_list):
            if str(existing.get("hostname", "")).lower().strip() == host:
                nodes_list[i] = node_obj
                replaced = True
                break
        if not replaced:
            nodes_list.append(node_obj)
        raw["nodes"] = nodes_list

    if set_node is not None:
        target_host, new_state = set_node[0].lower().strip(), set_node[1].lower().strip()
        if new_state not in VALID_NODE_STATES:
            raise ValueError(f"Invalid node state: {new_state!r}")
        found = False
        for item in raw.get("nodes", []):
            if str(item.get("hostname", "")).lower().strip() == target_host:
                item["state"] = new_state
                found = True
                break
        if not found:
            raise ValueError(f"Node {target_host!r} not found in {path}")

    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    # Validate round-trip immediately
    _ = load_fabric_config(path)
    return raw


def check_native_telemetry_endpoint(ollama_url: str, timeout_s: float = 3.0) -> tuple[bool, str]:
    """Fail-closed check rejecting non-native Ollama proxies that drop v4 token/timing fields.

    Known lightweight proxy wrappers report version ``0.1.32`` and omit
    ``prompt_eval_count``, ``eval_count``, ``prompt_eval_duration``, and
    ``eval_duration`` while injecting prompt suffixes. Requiring native Ollama
    protects v4 empirical validity.

    Args:
        ollama_url (str): Base HTTP URL for the candidate Ollama service.
        timeout_s (float): HTTP socket timeout in seconds.

    Returns:
        tuple[bool, str]: Pair of ``(is_native, version_or_reason)``.
    """
    try:
        req = urllib.request.Request(f"{ollama_url.rstrip('/')}/api/version")
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        return False, f"version_unreachable:{type(exc).__name__}"
    ver = str(payload.get("version") or "").strip()
    if not ver or ver == "0.1.32":
        return False, f"non_native_proxy:{ver or 'empty'}"
    return True, ver


def probe_node_models(
    spec: DynamicNodeSpec,
    *,
    exclude_models: Sequence[str] = (),
    timeout_s: float = 3.0,
    require_native_telemetry: bool = True,
) -> tuple[str, ...]:
    """Probe an Ollama node's ``/api/tags`` endpoint and filter approved models.

    Enforces native Ollama telemetry verification (blocking known proxies that
    drop ``eval_count``/``prompt_eval_duration``), ``ModelPolicyGuard``, VRAM
    floor for 31B dense models (``>= 30 GB``), global ``exclude_models``, and
    any per-node ``spec.models`` allowlist.

    Args:
        spec (DynamicNodeSpec): Target compute node specification.
        exclude_models (Sequence[str]): Lowercased model tags excluded globally.
        timeout_s (float): HTTP probe timeout in seconds.
        require_native_telemetry (bool): When ``True`` (default), reject
            endpoints that fail ``check_native_telemetry_endpoint``.

    Returns:
        tuple[str, ...]: Reachable, policy-approved model tags on ``spec``, or
        an empty tuple when the node is offline, unreachable, or non-native.
    """
    if require_native_telemetry:
        ok_native, _ver = check_native_telemetry_endpoint(spec.ollama_url, timeout_s=timeout_s)
        if not ok_native:
            return ()
    try:
        req = urllib.request.Request(f"{spec.ollama_url}/api/tags")
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return ()

    excl = {m.lower() for m in exclude_models}
    allow = {m.lower() for m in spec.models} if spec.models else None
    approved: list[str] = []
    for item in payload.get("models", []):
        name = str(item.get("name") or "").strip()
        if not name or name.lower() in excl:
            continue
        if allow is not None and name.lower() not in allow:
            continue
        if "31b" in name.lower() and spec.vram_gb < 30.0:
            continue
        try:
            ModelPolicyGuard.assert_allowed(name)
        except ValueError:
            continue
        approved.append(name)

    # Preserve declared allowlist order if provided
    if spec.models:
        order = {m.lower(): i for i, m in enumerate(spec.models)}
        approved.sort(key=lambda m: order.get(m.lower(), 999))
    return tuple(approved)


def filter_clean_cohort_deeds(
    rows: Sequence[tuple[int, str, int, int, str, str]],
    *,
    min_retention: float = 0.14,
    max_retention: float = 0.99,
) -> list[CleanCodeDeed]:
    """Filter raw ``prompt_defects`` rows strictly to valid clean-cohort deeds.

    Eliminates overcompacted stubs (``ratio < min_retention``) and uncompacted
    or inflated drafts (``ratio > max_retention``) before v4 dispatch.

    Args:
        rows (Sequence[tuple[int, str, int, int, str, str]]): Sequence of
            ``(defect_id, repo_full_name, words_before, words_after, ctrl_text,
            lex_text)`` tuples.
        min_retention (float): Inclusive lower retention bound (default ``0.14``).
        max_retention (float): Inclusive upper retention bound (default ``0.99``).

    Returns:
        list[CleanCodeDeed]: Validated clean-cohort Code Deeds sorted by
        descending words saved.
    """
    clean: list[CleanCodeDeed] = []
    for did, repo, wb, wa, ctrl, lex in rows:
        if wb <= 20 or wa <= 5 or len(ctrl.strip()) <= 40 or len(lex.strip()) <= 20:
            continue
        ratio = wa / float(wb)
        if ratio < min_retention or ratio > max_retention:
            continue
        clean.append(
            CleanCodeDeed(
                defect_id=int(did),
                repo_full_name=str(repo),
                words_before=int(wb),
                words_after=int(wa),
                retention_ratio=round(ratio, 4),
                ctrl_text=str(ctrl),
                lex_text=str(lex),
            )
        )
    clean.sort(key=lambda d: (-(d.words_before - d.words_after), d.defect_id))
    return clean


def order_deeds_for_node(
    deeds: Sequence[CleanCodeDeed],
    hostname: str,
    active_hosts: Sequence[str],
    *,
    shard_nodes: bool = True,
) -> list[CleanCodeDeed]:
    """Rotate ``deeds`` to a deterministic staggered offset for ``hostname``.

    Spreads active fabric nodes across disjoint slices of the clean repository
    corpus on Pass 1 to maximize unique-repo statistical breadth before wrapping
    around for cross-silicon replication.

    Args:
        deeds (Sequence[CleanCodeDeed]): Sorted clean-cohort Code Deeds.
        hostname (str): Lowercased target node identifier.
        active_hosts (Sequence[str]): Ordered active hostnames sharing the pool.
        shard_nodes (bool): When ``False``, returns ``deeds`` unmodified.

    Returns:
        list[CleanCodeDeed]: Deterministically rotated deed list for ``hostname``.
    """
    ordered = list(deeds)
    if not shard_nodes or len(ordered) <= 1 or len(active_hosts) <= 1:
        return ordered
    hosts = sorted({h.lower().strip() for h in active_hosts})
    key = hostname.lower().strip()
    if key not in hosts:
        return ordered
    rank = hosts.index(key)
    offset = int((rank * len(ordered)) // len(hosts)) % len(ordered)
    return ordered[offset:] + ordered[:offset]


def load_clean_deeds_postgres(
    pg_dsn: str,
    *,
    min_retention: float = 0.14,
    max_retention: float = 0.99,
) -> list[CleanCodeDeed]:
    """Query ``prompt_defects`` from Postgres and apply clean-cohort bounds.

    Args:
        pg_dsn (str): PostgreSQL DSN for ``lex_telemetry``.
        min_retention (float): Minimum allowed ``words_after / words_before``.
        max_retention (float): Maximum allowed ``words_after / words_before``.

    Returns:
        list[CleanCodeDeed]: Clean-cohort Code Deeds ready for v4 execution.
    """
    import psycopg2

    conn = psycopg2.connect(pg_dsn)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT pd.defect_id, pd.repo_full_name, pd.words_before, pd.words_after,
                       coalesce(pd.non_dense_text, ''), coalesce(pd.compacted_text, '')
                FROM prompt_defects pd
                LEFT JOIN github_issues gi ON gi.defect_id = pd.defect_id
                WHERE coalesce(gi.status, 'drafted') NOT IN ('excluded_prc', 'excluded_ru')
                ORDER BY pd.defect_id ASC
                """
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    return filter_clean_cohort_deeds(rows, min_retention=min_retention, max_retention=max_retention)


def fetch_v4_progress(pg_dsn: str) -> tuple[int, dict[tuple[int, str, str, str], int], set[tuple[str, str]]]:
    """Fetch current v4 ``silicon_runs`` counts and completed ``task_eval_runs``.

    Args:
        pg_dsn (str): PostgreSQL DSN for ``lex_telemetry``.

    Returns:
        tuple[int, dict[tuple[int, str, str, str], int], set[tuple[str, str]]]:
        Three-tuple of ``(total_v4_silicon_rows, completed_batches,
        completed_task_evals)`` where ``completed_batches`` maps
        ``(defect_id, node_name, model_name, cache_mode) -> row_count`` and
        ``completed_task_evals`` contains ``(node_name, model_name)`` pairs with
        at least ``2 * len(V4_ACCURACY_CASES)`` rows logged.
    """
    import psycopg2

    conn = psycopg2.connect(pg_dsn)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM silicon_runs WHERE schema_version = 4")
            total_v4 = int(cur.fetchone()[0])
            cur.execute(
                """
                SELECT defect_id, lower(node_name), model_name, cache_mode, COUNT(*)
                FROM silicon_runs
                WHERE schema_version = 4 AND arm IN ('Control_ABAB', 'LEX_ABAB')
                GROUP BY defect_id, lower(node_name), model_name, cache_mode
                """
            )
            done_batches = {(int(d), str(n), str(m), str(c)): int(cnt) for d, n, m, c, cnt in cur.fetchall()}
            cur.execute(
                """
                SELECT lower(node_name), model_name, COUNT(*)
                FROM task_eval_runs
                GROUP BY lower(node_name), model_name
                """
            )
            min_eval_rows = 2 * len(V4_ACCURACY_CASES)
            done_evals = {(str(n), str(m)) for n, m, cnt in cur.fetchall() if int(cnt) >= min_eval_rows}
            return total_v4, done_batches, done_evals
    finally:
        conn.close()


def is_grid_failover(failover_state_file: Path | None) -> bool:
    """Check whether an external grid-power monitor signals failover or drain.

    Args:
        failover_state_file (Path | None): Optional path to grid monitor JSON.

    Returns:
        bool: ``True`` if failover/drain/low-power is active, else ``False``.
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


def _now_iso() -> str:
    """Return local ISO-8601 timestamp string rounded to whole seconds.

    Returns:
        str: Formatted timestamp string.
    """
    return datetime.datetime.now().replace(microsecond=0).isoformat()


class DynamicFabricController:
    """Hot-reloading multi-node v4 fabric load/drain orchestrator.

    Polls a dynamic JSON config file on a short timer so operators can add,
    boot-load, pause, or gracefully drain individual compute nodes (or the
    entire cluster) without restarting the daemon or aborting in-flight NVML
    measurements.
    """

    def __init__(
        self,
        *,
        fabric_config_path: Path,
        pg_dsn: str,
        out_dir: Path,
        stage_root: Path,
        state_file: Path,
        failover_state_file: Path | None = None,
        probe_fn: Callable[..., tuple[str, ...]] = probe_node_models,
        soak_script: Path | None = None,
    ) -> None:
        """Initialize the dynamic v4 fabric controller.

        Args:
            fabric_config_path (Path): Hot-reloaded JSON fabric control file.
            pg_dsn (str): PostgreSQL DSN for ``lex_telemetry``.
            out_dir (Path): Directory for v4 per-node JSON summaries.
            stage_root (Path): Volatile RAMDisk directory for temporary prompt files.
            state_file (Path): Atomic JSON heartbeat & node-drain status file.
            failover_state_file (Path | None): Optional grid failover JSON path.
            probe_fn (Callable[..., tuple[str, ...]]): Endpoint model probe function.
            soak_script (Path | None): Path to ``scripts/run_wilcoxon_abab_soak.py``.
        """
        self.fabric_config_path = fabric_config_path
        self.pg_dsn = pg_dsn
        self.out_dir = out_dir
        self.stage_root = stage_root
        self.state_file = state_file
        self.failover_state_file = failover_state_file
        self.probe_fn = probe_fn
        self.soak_script = soak_script or (ROOT / "scripts" / "run_wilcoxon_abab_soak.py")

        self._lock = threading.Lock()
        self._config: DynamicFabricConfig = load_fabric_config(fabric_config_path)
        self._workers: dict[str, threading.Thread] = {}
        self._status: dict[str, NodeRuntimeStatus] = {}
        self._deeds: list[CleanCodeDeed] = []
        self._last_deed_refresh: float = 0.0
        self._shutdown = threading.Event()

    def _effective_node_state(self, hostname: str) -> str:
        """Resolve effective desired state combining global mode, grid failover, and node state.

        Args:
            hostname (str): Lowercased node identifier.

        Returns:
            str: Effective desired state (``"active"``, ``"draining"``,
            ``"paused"``, or ``"disabled"``).
        """
        with self._lock:
            cfg = self._config
        if is_grid_failover(self.failover_state_file):
            return "draining"
        if cfg.global_mode == "stop":
            return "disabled"
        if cfg.global_mode == "drain":
            return "draining"
        if cfg.global_mode == "pause":
            return "paused"
        for n in cfg.nodes:
            if n.hostname == hostname:
                return n.state
        return "draining"

    def _get_node_spec(self, hostname: str) -> DynamicNodeSpec | None:
        """Look up the latest hot-reloaded ``DynamicNodeSpec`` for ``hostname``.

        Args:
            hostname (str): Lowercased node identifier.

        Returns:
            DynamicNodeSpec | None: Matching spec, or ``None`` if removed.
        """
        with self._lock:
            for n in self._config.nodes:
                if n.hostname == hostname:
                    return n
        return None

    def _set_runtime_status(self, hostname: str, **updates: object) -> None:
        """Thread-safely update runtime status fields for a compute node.

        Args:
            hostname (str): Lowercased node identifier.
            **updates (object): Attribute overrides on ``NodeRuntimeStatus``.
        """
        with self._lock:
            st = self._status.get(hostname)
            if st is None:
                st = NodeRuntimeStatus(hostname=hostname, desired_state="active")
                self._status[hostname] = st
            for k, v in updates.items():
                setattr(st, k, v)
            st.last_update = _now_iso()

    def _write_state_snapshot(self, total_v4: int, controller_state: str) -> None:
        """Atomically persist controller and per-node load/drain states to disk.

        Args:
            total_v4 (int): Current ``schema_version = 4`` row count.
            controller_state (str): Top-level lifecycle state label.
        """
        with self._lock:
            cfg = self._config
            nodes_dump = {h: asdict(st) for h, st in sorted(self._status.items())}
        payload = {
            "updated_at": _now_iso(),
            "schema_version": 4,
            "study_id": cfg.study_id,
            "controller_state": controller_state,
            "global_mode": cfg.global_mode,
            "grid_failover": is_grid_failover(self.failover_state_file),
            "total_v4_runs": total_v4,
            "target_v4_runs": cfg.target_v4_runs,
            "enabled_phases": list(cfg.enabled_phases),
            "nodes": nodes_dump,
        }
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, self.state_file)

    def _run_task_eval_phase(self, spec: DynamicNodeSpec, model: str, study_id: str) -> bool:
        """Execute the 12-case paired Control vs. LEX accuracy suite on one node/model.

        Args:
            spec (DynamicNodeSpec): Target compute node specification.
            model (str): Approved Ollama model tag.
            study_id (str): Canonical v4 study identifier.

        Returns:
            bool: ``True`` if all 24 paired arms completed and committed cleanly.
        """
        import run_wilcoxon_abab_soak as soak_mod

        arch = "Dense" if ("31b" in model or "12b" in model) else "MoE"
        nvml_fn: Callable[[threading.Event, list[float]], None] | None = None
        if soak_mod.build_nvml_command(spec.ssh_nvml, gpu_index=spec.gpu_index, nvml_mode=spec.nvml_mode) is not None:
            nvml_fn = lambda stop_e, samps: soak_mod.sample_nvml_watts(
                spec.ssh_nvml, stop_e, samps, 0.2, spec.gpu_index, spec.nvml_mode
            )

        measurements = []
        for idx, case in enumerate(V4_ACCURACY_CASES, start=1):
            if self._effective_node_state(spec.hostname) in ("draining", "disabled") or self._shutdown.is_set():
                print(f"[{spec.hostname}] DRAIN during task_eval before case {case.case_id}; stopping cleanly", flush=True)
                return False
            arms = ("Control", "LEX") if (idx % 2 == 1) else ("LEX", "Control")
            for arm in arms:
                m = execute_task_eval_arm(
                    ollama_url=spec.ollama_url,
                    model=model,
                    case=case,
                    arm=arm,
                    study_id=study_id,
                    nvml_sampler=nvml_fn,
                )
                measurements.append(m)

        n_ins = log_task_evals_postgres(
            self.pg_dsn,
            node_label=spec.hostname,
            gpu_label=spec.gpu_label,
            arch_class=arch,
            measurements=measurements,
        )
        summary = summarize_task_evals(measurements)
        out_path = self.out_dir / spec.hostname / f"v4_task_eval__{model.replace(':', '_')}.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        ov = summary["overall"]
        print(
            f"[{spec.hostname}] TASK_EVAL DONE model={model} | rows={n_ins} | "
            f"Ctrl={ov['Control']['accuracy_pct']}% LEX={ov['LEX']['accuracy_pct']}%",
            flush=True,
        )
        return True

    def _run_inprocess_batch(
        self,
        *,
        spec: DynamicNodeSpec,
        model: str,
        arch: str,
        deed: CleanCodeDeed,
        phase: str,
        pairs: int,
        monitor: PersistentNvmlMonitor | None,
        warmed_models: set[str],
    ) -> int:
        """Execute a paired v4 soak batch in-process reusing a persistent NVML stream.

        Eliminates per-batch Python subprocess startup, per-trial SSH handshakes,
        and redundant VRAM warmups while preserving identical v4 telemetry and
        PostgreSQL persistence.

        Args:
            spec (DynamicNodeSpec): Target compute node specification.
            model (str): Approved Ollama model tag.
            arch (str): Model architecture class (``"Dense"`` or ``"MoE"``).
            deed (CleanCodeDeed): Clean-cohort Code Deed to evaluate.
            phase (str): Cache-isolation phase (``"prefill_only"``, ``"cold"``,
                or ``"warm_prefix"``).
            pairs (int): Number of alternating Control/LEX pairs.
            monitor (PersistentNvmlMonitor | None): Persistent NVML stream bound
                to ``spec``.
            warmed_models (set[str]): Mutable set of models already warmed in VRAM.

        Returns:
            int: Count of trial rows committed to PostgreSQL ``silicon_runs``.
        """
        import hashlib
        import run_wilcoxon_abab_soak as soak_mod

        ctrl_text = deed.ctrl_text.strip()
        lex_text = deed.lex_text.strip()
        user_task = "Execute your core task concisely on a representative sample input."
        arms = [("Control_ABAB", ctrl_text), ("LEX_ABAB", lex_text)]

        if model not in warmed_models:
            _ = soak_mod.run_ollama_arm(
                spec.ollama_url,
                model,
                lex_text,
                user_task,
                None,
                0,
                "warmup",
                num_predict=16,
                pass_substr="",
                gpu_index=spec.gpu_index,
                nvml_mode="none",
                cache_mode="cold",
            )
            warmed_models.add(model)

        all_trials: list[Any] = []
        by_arm: dict[str, list[Any]] = {"Control_ABAB": [], "LEX_ABAB": []}
        for idx in range(1, pairs + 1):
            ordered = arms if (idx % 2 == 1) else list(reversed(arms))
            for arm_name, sys_prompt in ordered:
                prior_turns: list[dict[str, str]] | None = None
                if phase == "warm_prefix":
                    _ = soak_mod.run_ollama_arm(
                        spec.ollama_url,
                        model,
                        sys_prompt,
                        f"Acknowledge readiness for session {idx} in one word.",
                        None,
                        0,
                        f"{arm_name}_prime",
                        num_predict=8,
                        pass_substr="",
                        gpu_index=spec.gpu_index,
                        nvml_mode="none",
                        cache_mode="cold",
                    )
                    prior_turns = [
                        {"role": "user", "content": f"Acknowledge readiness for session {idx} in one word."},
                        {"role": "assistant", "content": "Ready."},
                    ]
                m = soak_mod.run_ollama_arm(
                    spec.ollama_url,
                    model,
                    sys_prompt,
                    user_task,
                    spec.ssh_nvml,
                    idx,
                    arm_name,
                    num_predict=120,
                    pass_substr="",
                    gpu_index=spec.gpu_index,
                    nvml_mode=spec.nvml_mode,
                    cache_mode=phase,
                    prior_turns=prior_turns,
                    nvml_monitor=monitor,
                )
                all_trials.append(m)
                by_arm[arm_name].append(m)

        safe_repo = deed.repo_full_name.replace("/", "__")
        out_json = (
            self.out_dir
            / spec.hostname
            / f"v4_{phase}_d{deed.defect_id}_{safe_repo}__{model.replace(':', '_')}.json"
        )
        out_json.parent.mkdir(parents=True, exist_ok=True)
        summary = {
            "schema_version": 4,
            "cache_mode": phase,
            "model": model,
            "node_label": spec.hostname,
            "gpu_label": spec.gpu_label,
            "pairs": pairs,
            "ctrl_sha3_512": hashlib.sha3_512(ctrl_text.encode("utf-8")).hexdigest()[:32],
            "lex_sha3_512": hashlib.sha3_512(lex_text.encode("utf-8")).hexdigest()[:32],
            "comparisons": {
                "LEX_ABAB": {
                    "joules": soak_mod.summarize_paired_comparison(by_arm["Control_ABAB"], by_arm["LEX_ABAB"], "joules"),
                    "prefill_joules": soak_mod.summarize_paired_comparison(by_arm["Control_ABAB"], by_arm["LEX_ABAB"], "prefill_joules"),
                    "j_per_out_tok": soak_mod.summarize_paired_comparison(by_arm["Control_ABAB"], by_arm["LEX_ABAB"], "j_per_out_tok"),
                    "prompt_eval_ms": soak_mod.summarize_paired_comparison(by_arm["Control_ABAB"], by_arm["LEX_ABAB"], "prompt_eval_ms"),
                    "eval_tokens": soak_mod.summarize_paired_comparison(by_arm["Control_ABAB"], by_arm["LEX_ABAB"], "eval_tokens"),
                    "wall_ms": soak_mod.summarize_paired_comparison(by_arm["Control_ABAB"], by_arm["LEX_ABAB"], "wall_ms"),
                }
            },
            "trials": [asdict(t) for t in all_trials],
        }
        out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return soak_mod.log_to_postgres(
            self.pg_dsn,
            deed.defect_id,
            spec.hostname,
            spec.gpu_label,
            arch,
            all_trials,
        )

    def _node_worker_loop(self, hostname: str) -> None:
        """Per-node dynamic worker honoring live hot-reloaded load/pause/drain transitions.

        Holds a single persistent 100 ms NVML stream per CUDA worker thread and
        dispatches v4 batches in-process to eliminate per-trial SSH and
        subprocess overhead.

        Args:
            hostname (str): Lowercased node identifier owned by this worker thread.
        """
        import run_wilcoxon_abab_soak as soak_mod

        consecutive_errors = 0
        warmed_models: set[str] = set()
        init_spec = self._get_node_spec(hostname)
        monitor = (
            soak_mod.PersistentNvmlMonitor(
                init_spec.ssh_nvml,
                gpu_index=init_spec.gpu_index,
                interval_ms=100,
                nvml_mode=init_spec.nvml_mode,
            )
            if init_spec is not None
            else None
        )
        if monitor is not None and monitor.enabled:
            ready = monitor.start(wait_ready_s=4.0)
            print(f"[{hostname}] PERSISTENT_NVML_STREAM started (100ms, ready={ready})", flush=True)

        try:
            while not self._shutdown.is_set():
                eff = self._effective_node_state(hostname)
                spec = self._get_node_spec(hostname)
                if spec is None or eff in ("draining", "disabled"):
                    self._set_runtime_status(
                        hostname,
                        desired_state=eff,
                        runtime_state="drained" if eff == "draining" else "disabled",
                        current_job="",
                    )
                    print(f"[{hostname}] WORKER EXITED CLEANLY ({eff} -> safe for poweroff)", flush=True)
                    return

                if eff == "paused":
                    self._set_runtime_status(hostname, desired_state="paused", runtime_state="paused", current_job="")
                    time.sleep(2.0)
                    continue

                with self._lock:
                    cfg = self._config
                    active_hosts = [n.hostname for n in cfg.nodes if n.state == "active"]
                    deeds = order_deeds_for_node(
                        self._deeds,
                        hostname,
                        active_hosts,
                        shard_nodes=cfg.shard_nodes,
                    )

                models = self.probe_fn(spec, exclude_models=cfg.exclude_models)
                if not models:
                    self._set_runtime_status(hostname, desired_state=eff, runtime_state="offline_backoff", live_models=[], current_job="")
                    print(f"[{hostname}] OFFLINE/NO_MODELS: yielding worker until next hot-load poll", flush=True)
                    return

                self._set_runtime_status(hostname, desired_state=eff, runtime_state="running", live_models=list(models))
                total_v4, done_batches, done_evals = fetch_v4_progress(self.pg_dsn)
                if total_v4 >= cfg.target_v4_runs:
                    self._set_runtime_status(hostname, runtime_state="drained", current_job="target_reached")
                    return

                did_work = False

                # Phase 1: Programmatic ground-truth accuracy suite (once per node+model)
                if "task_eval" in cfg.enabled_phases:
                    for model in models:
                        if self._effective_node_state(hostname) != "active" or self._shutdown.is_set():
                            break
                        if (hostname, model) in done_evals:
                            continue
                        self._set_runtime_status(hostname, current_job=f"task_eval:{model}")
                        try:
                            ok = self._run_task_eval_phase(spec, model, cfg.study_id)
                            if ok:
                                did_work = True
                                consecutive_errors = 0
                                self._set_runtime_status(hostname, task_eval_completed=True)
                        except Exception as exc:
                            consecutive_errors += 1
                            print(f"[{hostname}] WARN task_eval model={model}: {exc}", flush=True)
                            if consecutive_errors >= 3:
                                self._set_runtime_status(hostname, runtime_state="offline_backoff", current_job="")
                                return

                # Phases 2-4: matched (prefill_only, cold, warm_prefix) triples in-process
                soak_phases = [p for p in cfg.enabled_phases if p in ("prefill_only", "cold", "warm_prefix")]
                required_rows = 2 * cfg.pairs_per_batch
                for model in models:
                    arch = "Dense" if ("31b" in model or "12b" in model) else "MoE"
                    for deed in deeds:
                        for phase in soak_phases:
                            eff_now = self._effective_node_state(hostname)
                            while eff_now == "paused" and not self._shutdown.is_set():
                                self._set_runtime_status(hostname, desired_state="paused", runtime_state="paused", current_job="")
                                time.sleep(2.0)
                                eff_now = self._effective_node_state(hostname)
                            if eff_now != "active" or self._shutdown.is_set():
                                self._set_runtime_status(
                                    hostname,
                                    desired_state=eff_now,
                                    runtime_state="drained" if eff_now == "draining" else "disabled",
                                    current_job="",
                                )
                                print(f"[{hostname}] DRAINED CLEANLY between batches (safe for poweroff)", flush=True)
                                return

                            total_now, fresh_batches, _ = fetch_v4_progress(self.pg_dsn)
                            if total_now >= self._config.target_v4_runs:
                                self._set_runtime_status(hostname, runtime_state="drained", current_job="target_reached")
                                return
                            if fresh_batches.get((deed.defect_id, hostname, model, phase), 0) >= required_rows:
                                continue

                            job_tag = f"{phase}:d{deed.defect_id}:{model}"
                            self._set_runtime_status(hostname, current_job=job_tag)
                            try:
                                print(
                                    f"[{hostname}] START {job_tag} ({deed.repo_full_name}) | v4={total_now}/{self._config.target_v4_runs}",
                                    flush=True,
                                )
                                n_ins = self._run_inprocess_batch(
                                    spec=spec,
                                    model=model,
                                    arch=arch,
                                    deed=deed,
                                    phase=phase,
                                    pairs=self._config.pairs_per_batch,
                                    monitor=monitor,
                                    warmed_models=warmed_models,
                                )
                                did_work = True
                                consecutive_errors = 0
                                with self._lock:
                                    self._status[hostname].batches_completed += 1
                                print(f"[{hostname}] DONE {job_tag} (+{n_ins} rows)", flush=True)
                            except Exception as exc:
                                consecutive_errors += 1
                                print(f"[{hostname}] EXC {job_tag}: {exc}", flush=True)
                                if consecutive_errors >= 3:
                                    self._set_runtime_status(hostname, runtime_state="offline_backoff", current_job="")
                                    return

                if not did_work:
                    self._set_runtime_status(hostname, runtime_state="drained", current_job="queue_exhausted")
                    print(f"[{hostname}] QUEUE EXHAUSTED cleanly", flush=True)
                    return
        finally:
            if monitor is not None:
                monitor.close()

    def reconcile_once(self) -> tuple[int, int]:
        """Reload JSON fabric config once, spawn newly active nodes, and reap drained threads.

        Returns:
            tuple[int, int]: Pair of ``(total_v4_runs, active_worker_threads)``.
        """
        try:
            fresh_cfg = load_fabric_config(self.fabric_config_path)
            with self._lock:
                self._config = fresh_cfg
        except Exception as exc:
            print(f"[V4-CTRL] WARN invalid JSON during hot-reload (keeping previous config): {exc}", flush=True)
            fresh_cfg = self._config

        # Reap finished worker threads
        for host, thread in list(self._workers.items()):
            if not thread.is_alive():
                self._workers.pop(host, None)

        total_v4, _, _ = fetch_v4_progress(self.pg_dsn)
        now_mono = time.monotonic()
        if not self._deeds or (now_mono - self._last_deed_refresh) >= fresh_cfg.deed_refresh_sec:
            prev_n = len(self._deeds)
            self._deeds = load_clean_deeds_postgres(
                self.pg_dsn,
                min_retention=fresh_cfg.min_word_retention,
                max_retention=fresh_cfg.max_word_retention,
            )
            self._last_deed_refresh = now_mono
            if len(self._deeds) != prev_n:
                print(
                    f"[V4-CTRL] CORPUS REFRESHED: {prev_n} -> {len(self._deeds)} clean repos in queue",
                    flush=True,
                )

        for spec in fresh_cfg.nodes:
            eff = self._effective_node_state(spec.hostname)
            alive = spec.hostname in self._workers
            if eff == "active" and not alive and total_v4 < fresh_cfg.target_v4_runs:
                models = self.probe_fn(spec, exclude_models=fresh_cfg.exclude_models)
                if models:
                    self._set_runtime_status(
                        spec.hostname,
                        desired_state="active",
                        runtime_state="running",
                        live_models=list(models),
                    )
                    t = threading.Thread(
                        target=self._node_worker_loop,
                        args=(spec.hostname,),
                        name=f"v4-worker-{spec.hostname}",
                        daemon=True,
                    )
                    self._workers[spec.hostname] = t
                    t.start()
                    print(
                        f"[V4-CTRL] HOT-LOADED node={spec.hostname} ({spec.gpu_label}) | models={list(models)}",
                        flush=True,
                    )
                else:
                    self._set_runtime_status(
                        spec.hostname,
                        desired_state="active",
                        runtime_state="waiting_online",
                        live_models=[],
                    )
            elif not alive:
                st_label = "drained" if eff == "draining" else eff
                self._set_runtime_status(spec.hostname, desired_state=eff, runtime_state=st_label, current_job="")
            else:
                self._set_runtime_status(spec.hostname, desired_state=eff)

        return total_v4, len(self._workers)

    def run_forever(self) -> int:
        """Execute the hot-reloading fabric control loop until target completion or drain/stop.

        Returns:
            int: Exit code ``0`` once ``target_v4_runs`` is reached or all
            workers have cleanly drained under ``global_mode in ('drain','stop')``.
        """
        self.out_dir.mkdir(parents=True, exist_ok=True)
        while True:
            total_v4, active_cnt = self.reconcile_once()
            cfg = self._config
            if total_v4 >= cfg.target_v4_runs and active_cnt == 0:
                self._write_state_snapshot(total_v4, "COMPLETED")
                print(f"=== [V4-CTRL] TARGET COMPLETE: {total_v4} >= {cfg.target_v4_runs} v4 rows ===", flush=True)
                return 0
            if cfg.global_mode in ("drain", "stop") and active_cnt == 0:
                self._write_state_snapshot(total_v4, "DRAINED" if cfg.global_mode == "drain" else "STOPPED")
                print(f"=== [V4-CTRL] ALL NODES CLEANLY {cfg.global_mode.upper()}ED at {total_v4} v4 rows ===", flush=True)
                return 0
            self._write_state_snapshot(total_v4, "RUNNING" if active_cnt > 0 else "IDLE_WAITING")
            time.sleep(cfg.poll_interval_sec)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for running or mutating the v4 dynamic JSON fabric controller.

    Supports live atomic config toggles (``--set-node``, ``--set-global``,
    ``--upsert-node-json``) without stopping an active daemon, or launching the
    long-running hot-reloading controller loop.

    Args:
        argv (list[str] | None): Optional CLI argument vector.

    Returns:
        int: Exit code ``0`` on success or ``2`` on invalid arguments.
    """
    parser = argparse.ArgumentParser(description="Dynamic JSON-config load/drain LEX v4 fabric controller.")
    parser.add_argument("--fabric-config", type=Path, required=True, help="Hot-reloaded JSON fabric control file.")
    parser.add_argument("--set-global", choices=sorted(VALID_GLOBAL_MODES), default=None, help="Atomically change global_mode and exit.")
    parser.add_argument("--set-node", nargs=2, metavar=("HOST", "STATE"), default=None, help="Atomically set HOST state (active|draining|paused|disabled) and exit.")
    parser.add_argument("--upsert-node-json", default=None, help="Atomically add or replace a node JSON spec and exit.")
    parser.add_argument("--pg-dsn", default=os.environ.get("LEX_TELEMETRY_DSN", ""), help="Telemetry Postgres DSN.")
    parser.add_argument("--out-dir", type=Path, default=Path("/dev/shm/lex_v4_out"), help="Output directory for v4 JSON summaries.")
    parser.add_argument("--stage-root", type=Path, default=Path("/dev/shm"), help="Volatile RAMDisk root for prompt files.")
    parser.add_argument("--state-file", type=Path, default=Path("/dev/shm/lex_v4_fabric_state.json"), help="Atomic controller state JSON path.")
    parser.add_argument("--failover-state-file", type=Path, default=None, help="Optional Emporia failover state JSON.")
    args = parser.parse_args(argv)

    if args.set_global or args.set_node or args.upsert_node_json:
        updated = mutate_fabric_config_atomic(
            args.fabric_config,
            set_global=args.set_global,
            set_node=tuple(args.set_node) if args.set_node else None,
            upsert_node_json=args.upsert_node_json,
        )
        summary = {
            "global_mode": updated.get("global_mode"),
            "nodes": {n["hostname"]: n["state"] for n in updated.get("nodes", [])},
        }
        print(json.dumps(summary, indent=2))
        return 0

    if not args.pg_dsn:
        parser.error("Provide --pg-dsn or set $LEX_TELEMETRY_DSN to run the controller.")
        return 2

    ctrl = DynamicFabricController(
        fabric_config_path=args.fabric_config,
        pg_dsn=args.pg_dsn,
        out_dir=args.out_dir,
        stage_root=args.stage_root,
        state_file=args.state_file,
        failover_state_file=args.failover_state_file,
    )
    return ctrl.run_forever()


if __name__ == "__main__":
    raise SystemExit(main())
