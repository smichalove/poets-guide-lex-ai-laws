"""SQLite CustodyStore backend supporting read-only immutable legal-hold inspection."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Mapping, Sequence
from urllib.parse import quote

from lex_bench.canonical import assert_outside_legal_hold
from lex_bench.storage.base import CANONICAL_DDL, CustodyStore


class SQLiteStore(CustodyStore):
    """Stores canonical custody tables in SQLite with ?mode=ro&immutable=1 reader support."""

    def __init__(self, db_path: Path, *, read_only: bool = False) -> None:
        """Initialize instance state."""
        self.db_path = db_path
        self.read_only = read_only
        if read_only:
            uri = f"file:{quote(db_path.resolve().as_posix())}?mode=ro&immutable=1"
            self._conn = sqlite3.connect(uri, uri=True)
        else:
            assert_outside_legal_hold(db_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(db_path))
            for ddl in CANONICAL_DDL:
                self._conn.execute(ddl)
            self._conn.commit()
        self._conn.row_factory = sqlite3.Row

    @classmethod
    def open_readonly_immutable(cls, db_path: Path) -> SQLiteStore:
        """Execute open readonly immutable."""
        return cls(db_path, read_only=True)

    def _require_writable(self) -> None:
        """Internal helper: require writable."""
        if self.read_only:
            raise PermissionError("SQLiteStore opened in read-only immutable legal-hold mode")

    def record_ledger(self, row: Mapping[str, Any]) -> None:
        """Execute record ledger."""
        self._require_writable()
        self._conn.execute(
            """
            INSERT OR REPLACE INTO cso_custody_ledger
            (ledger_id, scope_level, cso_id, pack_merkle_root_sha256,
             run_evidence_merkle_root_sha256, report_digest_sha256, record_count, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["ledger_id"],
                row["scope_level"],
                row["cso_id"],
                row["pack_merkle_root_sha256"],
                row.get("run_evidence_merkle_root_sha256"),
                row.get("report_digest_sha256"),
                int(row["record_count"]),
                row["created_at"],
            ),
        )
        self._conn.commit()

    def record_units(self, cso_id: str, units: Sequence[Mapping[str, Any]]) -> None:
        """Execute record units."""
        self._require_writable()
        for u in units:
            self._conn.execute(
                """
                INSERT OR REPLACE INTO cso_units
                (cso_id, unit_id, window_id, payload_json, baseline_text, expected_events_json, unit_sha256)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cso_id,
                    u["unit_id"],
                    u["window_id"],
                    u.get("payload_json") or json.dumps(u.get("payload", {}), sort_keys=True),
                    u.get("baseline_text", ""),
                    u.get("expected_events_json") or json.dumps(list(u.get("expected_events", ()))),
                    u["unit_sha256"],
                ),
            )
        self._conn.commit()

    def record_evaluation(self, row: Mapping[str, Any]) -> None:
        """Execute record evaluation."""
        self._require_writable()
        self._conn.execute(
            """
            INSERT OR REPLACE INTO cso_evaluations
            (trial_evidence_sha256, cso_id, unit_id, arm, repeat_idx, model_digest,
             prompt_sha256, raw_output, gate_results_json, power_window_json, valid_diagnosis, latency_s)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["trial_evidence_sha256"],
                row["cso_id"],
                row["unit_id"],
                row["arm"],
                int(row["repeat_idx"]),
                row["model_digest"],
                row["prompt_sha256"],
                row["raw_output"],
                row["gate_results_json"],
                row["power_window_json"],
                int(row["valid_diagnosis"]),
                float(row["latency_s"]),
            ),
        )
        self._conn.commit()

    def record_power_telemetry(self, row: Mapping[str, Any]) -> None:
        """Execute record power telemetry."""
        self._require_writable()
        self._conn.execute(
            """
            INSERT OR REPLACE INTO cso_power_telemetry
            (sample_id, trial_evidence_sha256, scope, is_smoothed,
             t0_epoch_s, t1_epoch_s, mean_watts, total_joules, samples_n)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["sample_id"],
                row["trial_evidence_sha256"],
                row["scope"],
                int(row["is_smoothed"]),
                float(row["t0_epoch_s"]),
                float(row["t1_epoch_s"]),
                row.get("mean_watts"),
                row.get("total_joules"),
                int(row["samples_n"]),
            ),
        )
        self._conn.commit()

    def list_evaluations(self, cso_id: str) -> list[dict[str, Any]]:
        """Execute list evaluations."""
        cur = self._conn.execute(
            "SELECT * FROM cso_evaluations WHERE cso_id = ? ORDER BY trial_evidence_sha256 ASC",
            (cso_id,),
        )
        return [dict(r) for r in cur.fetchall()]

    def close(self) -> None:
        """Execute close."""
        self._conn.close()
