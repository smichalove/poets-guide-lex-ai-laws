"""SQLite CustodyStore backend supporting read-only immutable legal-hold inspection.

Manages the four canonical custody tables in a local SQLite database file, enforcing
legal-hold path guards on writable opens and supporting ``?mode=ro&immutable=1`` URI
connections for tamper-safe forensic inspection.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Mapping, Sequence
from urllib.parse import quote

from lex_bench.canonical import assert_outside_legal_hold
from lex_bench.storage.base import CANONICAL_DDL, CustodyStore


class SQLiteStore(CustodyStore):
    """Store canonical custody tables in SQLite with read-only immutable URI support."""

    def __init__(self, db_path: Path, *, read_only: bool = False) -> None:
        """Open a SQLite custody store in writable or immutable read-only mode.

        When ``read_only`` is ``True``, connects via ``file:<path>?mode=ro&immutable=1``
        without creating directories or executing DDL. When ``read_only`` is ``False``,
        enforces legal-hold path protection, creates parent directories, initializes all
        four ``CANONICAL_DDL`` tables, and commits the schema.

        Args:
            db_path (Path): Filesystem path to the SQLite database file.
            read_only (bool): When ``True``, opens the database in strict read-only
                immutable mode suitable for legal-hold archives.

        Raises:
            ValueError: If ``read_only`` is ``False`` and ``db_path`` resides under a
                protected legal-hold root.
        """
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
        """Open an existing SQLite custody database in read-only immutable mode.

        Uses SQLite's ``?mode=ro&immutable=1`` URI parameters so legal-hold evidence
        databases can be inspected offline without creating journal or WAL sidecar files.

        Args:
            db_path (Path): Path to the existing SQLite database file.

        Returns:
            SQLiteStore: Read-only store instance that rejects all write operations.
        """
        return cls(db_path, read_only=True)

    def _require_writable(self) -> None:
        """Guard mutating methods against writes on a read-only immutable store.

        Raises:
            PermissionError: If this store instance was opened with ``read_only=True``.
        """
        if self.read_only:
            raise PermissionError("SQLiteStore opened in read-only immutable legal-hold mode")

    def record_ledger(self, row: Mapping[str, Any]) -> None:
        """Insert or replace a custody ledger row and commit the transaction.

        Args:
            row (Mapping[str, Any]): Mapping containing ``ledger_id``, ``scope_level``,
                ``cso_id``, ``pack_merkle_root_sha256``, ``record_count``,
                ``created_at``, and optional run/report Merkle digests.

        Raises:
            PermissionError: If the store was opened in read-only immutable mode.
        """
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
        """Insert or replace CSO unit rows in a single committed transaction.

        Serializes ``payload`` and ``expected_events`` to deterministic JSON strings
        whenever pre-encoded ``payload_json`` or ``expected_events_json`` keys are not
        supplied.

        Args:
            cso_id (str): Parent ``CustodySetObject`` identifier for all unit rows.
            units (Sequence[Mapping[str, Any]]): Sequence of unit records containing
                ``unit_id``, ``window_id``, ``unit_sha256``, and payload metadata.

        Raises:
            PermissionError: If the store was opened in read-only immutable mode.
        """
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
        """Insert or replace one trial evaluation row in ``cso_evaluations``.

        Args:
            row (Mapping[str, Any]): Trial evaluation mapping keyed by
                ``trial_evidence_sha256`` with gate, power, diagnosis, and latency fields.

        Raises:
            PermissionError: If the store was opened in read-only immutable mode.
        """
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
        """Insert or replace one hardware power window row in ``cso_power_telemetry``.

        Args:
            row (Mapping[str, Any]): Power telemetry mapping keyed by ``sample_id``
                with trial leaf foreign key, scope, smoothing flag, timestamps, wattage,
                energy, and sample count fields.

        Raises:
            PermissionError: If the store was opened in read-only immutable mode.
        """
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
        """Query all stored trial evaluations for a CSO ordered by leaf digest.

        Args:
            cso_id (str): Custody set identifier used to filter ``cso_evaluations``.

        Returns:
            list[dict[str, Any]]: Evaluation rows converted to plain dictionaries and
            ordered ascending by ``trial_evidence_sha256``.
        """
        cur = self._conn.execute(
            "SELECT * FROM cso_evaluations WHERE cso_id = ? ORDER BY trial_evidence_sha256 ASC",
            (cso_id,),
        )
        return [dict(r) for r in cur.fetchall()]

    def close(self) -> None:
        """Close the underlying SQLite database connection."""
        self._conn.close()
