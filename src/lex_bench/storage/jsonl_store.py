"""Append-only canonical JSONL CustodyStore backend respecting legal-hold checks.

Persists each of the four canonical custody tables into separate UTF-8 JSONL files
with deterministic canonical JSON encoding, ``os.fsync`` durability, and legal-hold
write protection.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping, Sequence

from lex_bench.canonical import assert_outside_legal_hold, canonical_json
from lex_bench.storage.base import CustodyStore


class JSONLStore(CustodyStore):
    """Persist the four canonical custody tables as fsync-durable UTF-8 JSONL files."""

    def __init__(self, root_dir: Path) -> None:
        """Initialize a JSONL custody store under a writable directory outside legal hold.

        Args:
            root_dir (Path): Directory where per-table ``*.jsonl`` files will be stored;
                created automatically if it does not already exist.

        Raises:
            ValueError: If ``root_dir`` falls inside a protected legal-hold root.
        """
        assert_outside_legal_hold(root_dir)
        self.root_dir = root_dir
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _append(self, table: str, row: Mapping[str, Any]) -> None:
        """Append one canonical JSON line to a table file and fsync it to disk.

        Args:
            table (str): Canonical table stem name (used as ``<table_name>.jsonl``).
            row (Mapping[str, Any]): Record mapping serialized via ``canonical_json``.

        Raises:
            ValueError: If the resolved table file lies inside a legal-hold root.
        """
        path = self.root_dir / f"{table}.jsonl"
        assert_outside_legal_hold(path)
        with path.open("ab") as fh:
            fh.write(canonical_json(dict(row)) + b"\n")
            fh.flush()
            os.fsync(fh.fileno())

    def record_ledger(self, row: Mapping[str, Any]) -> None:
        """Append a custody ledger entry to ``cso_custody_ledger.jsonl``.

        Args:
            row (Mapping[str, Any]): Custody ledger record to serialize and fsync.

        Raises:
            ValueError: If the target file path violates a legal-hold root boundary.
        """
        self._append("cso_custody_ledger", row)

    def record_units(self, cso_id: str, units: Sequence[Mapping[str, Any]]) -> None:
        """Append immutable CSO unit records to ``cso_units.jsonl``.

        Copies each unit mapping and injects ``cso_id`` when absent before appending
        with fsync durability.

        Args:
            cso_id (str): Parent ``CustodySetObject`` identifier attached to each unit.
            units (Sequence[Mapping[str, Any]]): Sequence of unit records to persist.

        Raises:
            ValueError: If the target file path violates a legal-hold root boundary.
        """
        for u in units:
            payload = dict(u)
            payload.setdefault("cso_id", cso_id)
            self._append("cso_units", payload)

    def record_evaluation(self, row: Mapping[str, Any]) -> None:
        """Append a completed trial evaluation record to ``cso_evaluations.jsonl``.

        Args:
            row (Mapping[str, Any]): Trial evaluation record to serialize and fsync.

        Raises:
            ValueError: If the target file path violates a legal-hold root boundary.
        """
        self._append("cso_evaluations", row)

    def record_power_telemetry(self, row: Mapping[str, Any]) -> None:
        """Append a hardware power window record to ``cso_power_telemetry.jsonl``.

        Args:
            row (Mapping[str, Any]): Power telemetry record to serialize and fsync.

        Raises:
            ValueError: If the target file path violates a legal-hold root boundary.
        """
        self._append("cso_power_telemetry", row)

    def list_evaluations(self, cso_id: str) -> list[dict[str, Any]]:
        """Read and deterministically sort evaluation rows for a given custody set.

        Scans ``cso_evaluations.jsonl``, filters entries whose ``cso_id`` matches the
        requested identifier, and sorts them ascending by ``trial_evidence_sha256``.

        Args:
            cso_id (str): Custody set identifier used to filter stored evaluations.

        Returns:
            list[dict[str, Any]]: Matching evaluation dictionaries ordered by
            ``trial_evidence_sha256``, or an empty list if no evaluation file exists.
        """
        path = self.root_dir / "cso_evaluations.jsonl"
        if not path.is_file():
            return []
        rows: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s:
                    continue
                obj = json.loads(s)
                if obj.get("cso_id") == cso_id:
                    rows.append(obj)
        rows.sort(key=lambda r: str(r.get("trial_evidence_sha256", "")))
        return rows
