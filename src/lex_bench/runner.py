"""Crash-safe fsync JSONL checkpointing, torn-tail recovery, and benchmark runner.

Provides durable append-only JSONL checkpoint recovery and two-track benchmark DAG
execution producing cryptographically sealed ``ForensicEvidenceBundle`` outputs.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping

from lex_bench.adapters.base import ModelClient
from lex_bench.canonical import canonical_json, sha256_text
from lex_bench.custody import CustodySetObject, ForensicEvidenceBundle
from lex_bench.forensics import build_evidence_bundle, compute_trial_leaf
from lex_bench.gates import DomainEvaluator
from lex_bench.lexicon import ArmId, TrackMode
from lex_bench.telemetry.base import PowerMeter
from lex_bench.tracks import TrackPlanner

CheckpointKey = tuple[str, str, str, str, int]


def truncate_torn_tail(checkpoint_path: Path) -> bool:
    """Truncate an incomplete trailing JSONL record after a crash or power loss.

    Scans the checkpoint file line by line, retains every contiguous blank or valid
    UTF-8 JSON line from the start of the file, and truncates plus ``fsync``s the file
    at the byte offset preceding the first undecodable or malformed trailing line.

    Args:
        checkpoint_path (Path): Filesystem path to the append-only JSONL checkpoint file.

    Returns:
        bool: ``True`` if an incomplete or corrupted trailing fragment was removed and
        synced to disk; ``False`` if the file is missing, empty, or already intact.
    """
    if not checkpoint_path.is_file():
        return False
    raw = checkpoint_path.read_bytes()
    if not raw:
        return False
    lines = raw.splitlines(keepends=True)
    valid_end = 0
    trimmed = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            valid_end += len(line)
            continue
        try:
            json.loads(stripped.decode("utf-8"))
            valid_end += len(line)
        except (UnicodeDecodeError, json.JSONDecodeError):
            trimmed = True
            break
    if trimmed:
        with checkpoint_path.open("r+b") as fh:
            fh.truncate(valid_end)
            fh.flush()
            os.fsync(fh.fileno())
    return trimmed


def load_checkpoint_keys(checkpoint_path: Path) -> set[CheckpointKey]:
    """Load completed trial deduplication keys from a JSONL checkpoint file.

    Reads every non-empty JSON record in ``checkpoint_path`` and extracts its
    five-element composite resume key ``(pack, unit_id, model_digest, arm, repeat_idx)``.
    Callers should invoke :func:`truncate_torn_tail` first when recovering from crashes.

    Args:
        checkpoint_path (Path): Filesystem path to the JSONL checkpoint file.

    Returns:
        set[CheckpointKey]: Set of completed ``(pack, unit_id, model_digest, arm,
        repeat_idx)`` tuples, or an empty set if the checkpoint file does not exist.
    """
    keys: set[CheckpointKey] = set()
    if not checkpoint_path.is_file():
        return keys
    with checkpoint_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s:
                continue
            obj = json.loads(s)
            keys.add(
                (
                    str(obj["pack"]),
                    str(obj["unit_id"]),
                    str(obj["model_digest"]),
                    str(obj["arm"]),
                    int(obj["repeat_idx"]),
                )
            )
    return keys


class BenchmarkRunner:
    """Orchestrate deduplicated two-track benchmark DAGs with crash-safe JSONL resume.

    Coordinates model warmup, hardware power telemetry window integration, deterministic
    domain gate scoring, canonical fsync checkpointing, and Merkle evidence bundle
    sealing across repeats, custody units, and planned experimental arms.
    """

    def __init__(
        self,
        client: ModelClient,
        evaluator: DomainEvaluator,
        meter: PowerMeter,
    ) -> None:
        """Initialize the benchmark runner with inference, scoring, and power backends.

        Args:
            client (ModelClient): Pluggable inference adapter (live backend or offline
                mock replay client) used to generate trial outputs.
            evaluator (DomainEvaluator): Deterministic domain evaluator separating
                structural gates from semantic or arithmetic integrity gates.
            meter (PowerMeter): Hardware wattmeter or no-op telemetry meter integrated
                over each inference attempt's ``[t0_epoch_s, t1_epoch_s]`` bounds.
        """
        self.client = client
        self.evaluator = evaluator
        self.meter = meter

    def run(
        self,
        cso: CustodySetObject,
        system_prompts: Mapping[ArmId, str],
        *,
        track: TrackMode = TrackMode.BOTH,
        repeats: int = 1,
        num_ctx: int = 8192,
        max_tokens: int = 512,
        checkpoint_path: Path | None = None,
        disclaimer_present: bool = True,
    ) -> tuple[list[dict[str, Any]], ForensicEvidenceBundle]:
        """Run a two-track benchmark DAG and seal its forensic evidence bundle.

        Recovers any intact trials from ``checkpoint_path`` after trimming torn tails,
        warms up the model client outside the power window, executes every uncompleted
        ``(repeat_idx, unit, arm)`` trial deterministically (``temperature=0.0``,
        ``repeat_penalty=1.0``, ``think=False``), appends fsync-durable canonical JSONL
        records, and folds all trial leaf hashes into a sealed evidence bundle.

        Args:
            cso (CustodySetObject): Sealed input corpus manifest providing ordered
                custody units and the parent Merkle root anchor.
            system_prompts (Mapping[ArmId, str]): Mapping from each scheduled
                ``ArmId`` to its system prompt text.
            track (TrackMode): Execution track selection (``NON_COMPACTED``,
                ``COMPACTED``, or ``BOTH`` with shared Arm B deduplication).
            repeats (int): Number of full passes to execute over ``cso.units`` and the
                planned arms.
            num_ctx (int): Context window size in tokens passed to warmup and generation.
            max_tokens (int): Maximum completion tokens generated per trial.
            checkpoint_path (Path | None): Optional path to an append-only JSONL file
                for crash-safe resume; ``None`` disables disk checkpointing.
            disclaimer_present (bool): Whether the required research disclaimer flag is
                recorded in the report digest and evidence bundle.

        Returns:
            tuple[list[dict[str, Any]], ForensicEvidenceBundle]: Pair of all completed
            trial evidence dictionaries (including resumed records) and the sealed
            run-level ``ForensicEvidenceBundle``.

        Raises:
            KeyError: If ``system_prompts`` does not contain an entry for an ``ArmId``
                scheduled by ``track``.
        """
        if checkpoint_path is not None:
            checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            truncate_torn_tail(checkpoint_path)
            done_keys = load_checkpoint_keys(checkpoint_path)
        else:
            done_keys = set()

        model_digest = self.client.get_model_digest()
        arms = TrackPlanner.plan(track)
        trials: list[dict[str, Any]] = []

        if checkpoint_path is not None and checkpoint_path.is_file():
            with checkpoint_path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        trials.append(json.loads(line))

        self.client.warmup(num_ctx)
        self.meter.start()
        try:
            for repeat_idx in range(repeats):
                for unit in cso.units:
                    for arm in arms:
                        key = (cso.cso_id, unit.unit_id, model_digest, arm.value, repeat_idx)
                        if key in done_keys:
                            continue
                        sys_prompt = system_prompts[arm]
                        user_prompt = unit.baseline_text or json.dumps(unit.payload, sort_keys=True)
                        resp = self.client.generate(
                            sys_prompt,
                            user_prompt,
                            num_ctx=num_ctx,
                            max_tokens=max_tokens,
                            temperature=0.0,
                            repeat_penalty=1.0,
                            think=False,
                        )
                        pw = self.meter.integrate_window(resp.t0_epoch_s, resp.t1_epoch_s)
                        gates = self.evaluator.evaluate(unit, arm, resp.text, {})
                        record: dict[str, Any] = {
                            "pack": cso.cso_id,
                            "input_cso_merkle_root": cso.merkle_root_sha256,
                            "unit_id": unit.unit_id,
                            "unit_sha256": unit.unit_sha256,
                            "track_membership": [m.value for m in TrackPlanner.membership(arm)],
                            "arm": arm.value,
                            "repeat_idx": repeat_idx,
                            "prompt_sha256": sha256_text(sys_prompt + "\n---\n" + user_prompt),
                            "model_digest": model_digest,
                            "raw_output": resp.text,
                            "power_window": {
                                "t0_epoch_s": pw.t0_epoch_s,
                                "t1_epoch_s": pw.t1_epoch_s,
                                "mean_watts": pw.mean_watts,
                                "total_joules": pw.total_joules,
                                "samples_n": pw.samples_n,
                                "scope": pw.scope.value,
                                "is_smoothed": pw.is_smoothed,
                            },
                            "gate_results": [
                                {
                                    "gate_id": g.gate_id,
                                    "category": g.category,
                                    "passed": g.passed,
                                    "detail": g.detail,
                                    "measured_value": g.measured_value,
                                }
                                for g in gates
                            ],
                        }
                        record["trial_evidence_sha256"] = compute_trial_leaf(record)
                        trials.append(record)
                        if checkpoint_path is not None:
                            with checkpoint_path.open("ab") as fh:
                                fh.write(canonical_json(record) + b"\n")
                                fh.flush()
                                os.fsync(fh.fileno())
        finally:
            self.meter.stop()

        report_obj = {
            "cso_id": cso.cso_id,
            "track": track.value,
            "trial_count": len(trials),
            "model_digest": model_digest,
            "disclaimer_present": disclaimer_present,
        }
        bundle = build_evidence_bundle(
            cso,
            trials,
            report_obj,
            model_digests={"primary": model_digest},
            instrumentation=self.meter.instrumentation_notes,
            disclaimer_present=disclaimer_present,
        )
        return trials, bundle
