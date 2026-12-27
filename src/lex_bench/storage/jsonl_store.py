"""Append-only canonical JSONL CustodyStore backend respecting legal-hold checks."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping, Sequence

from lex_bench.canonical import assert_outside_legal_hold, canonical_json
from lex_bench.storage.base import CustodyStore


class JSONLStore(CustodyStore):
    """Persists the 4 canonical custody tables as fsync'd UTF-8 JSONL files."""

    def __init__(self, root_dir: Path) -> None:
        """Initialize instance state."""
        assert_outside_legal_hold(root_dir)
        self.root_dir = root_dir
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _append(self, table: str, row: Mapping[str, Any]) -> None:
        """Internal helper: append."""
        path = self.root_dir / f"{table}.jsonl"
        assert_outside_legal_hold(path)
        with path.open("ab") as fh:
            fh.write(canonical_json(dict(row)) + b"\n")
            fh.flush()
            os.fsync(fh.fileno())

    def record_ledger(self, row: Mapping[str, Any]) -> None:
        """Execute record ledger."""
        self._append("cso_custody_ledger", row)

    def record_units(self, cso_id: str, units: Sequence[Mapping[str, Any]]) -> None:
        """Execute record units."""
        for u in units:
            payload = dict(u)
            payload.setdefault("cso_id", cso_id)
            self._append("cso_units", payload)

    def record_evaluation(self, row: Mapping[str, Any]) -> None:
        """Execute record evaluation."""
        self._append("cso_evaluations", row)

    def record_power_telemetry(self, row: Mapping[str, Any]) -> None:
        """Execute record power telemetry."""
        self._append("cso_power_telemetry", row)

    def list_evaluations(self, cso_id: str) -> list[dict[str, Any]]:
        """Execute list evaluations."""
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
