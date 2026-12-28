"""CustodyStore ABC and identical four-table DDL shared across storage backends.

Defines the canonical relational table schema (``cso_custody_ledger``, ``cso_units``,
``cso_evaluations``, and ``cso_power_telemetry``) and the abstract persistence contract
used by JSONL, SQLite, and PostgreSQL stores.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Mapping, Sequence

CANONICAL_DDL: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS cso_custody_ledger (
        ledger_id TEXT PRIMARY KEY,
        scope_level TEXT NOT NULL,
        cso_id TEXT NOT NULL,
        pack_merkle_root_sha256 TEXT NOT NULL,
        run_evidence_merkle_root_sha256 TEXT,
        report_digest_sha256 TEXT,
        record_count INTEGER NOT NULL,
        created_at TEXT NOT NULL
    )
    """.strip(),
    """
    CREATE TABLE IF NOT EXISTS cso_units (
        cso_id TEXT NOT NULL,
        unit_id TEXT NOT NULL,
        window_id TEXT NOT NULL,
        payload_json TEXT NOT NULL,
        baseline_text TEXT NOT NULL,
        expected_events_json TEXT NOT NULL,
        unit_sha256 TEXT NOT NULL,
        PRIMARY KEY (cso_id, unit_id)
    )
    """.strip(),
    """
    CREATE TABLE IF NOT EXISTS cso_evaluations (
        trial_evidence_sha256 TEXT PRIMARY KEY,
        cso_id TEXT NOT NULL,
        unit_id TEXT NOT NULL,
        arm TEXT NOT NULL,
        repeat_idx INTEGER NOT NULL,
        model_digest TEXT NOT NULL,
        prompt_sha256 TEXT NOT NULL,
        raw_output TEXT NOT NULL,
        gate_results_json TEXT NOT NULL,
        power_window_json TEXT NOT NULL,
        valid_diagnosis INTEGER NOT NULL,
        latency_s REAL NOT NULL
    )
    """.strip(),
    """
    CREATE TABLE IF NOT EXISTS cso_power_telemetry (
        sample_id TEXT PRIMARY KEY,
        trial_evidence_sha256 TEXT NOT NULL,
        scope TEXT NOT NULL,
        is_smoothed INTEGER NOT NULL,
        t0_epoch_s REAL NOT NULL,
        t1_epoch_s REAL NOT NULL,
        mean_watts REAL,
        total_joules REAL,
        samples_n INTEGER NOT NULL
    )
    """.strip(),
)


class CustodyStore(ABC):
    """Unified persistence contract for sealed CSO manifests, trials, and power telemetry."""

    @abstractmethod
    def record_ledger(self, row: Mapping[str, Any]) -> None:
        """Write or update a custody ledger entry.

        Args:
            row (Mapping[str, Any]): Ledger record conforming to the
                ``cso_custody_ledger`` schema (ledger ID, scope, CSO ID, Merkle roots,
                record count, and creation timestamp).
        """

    @abstractmethod
    def record_units(self, cso_id: str, units: Sequence[Mapping[str, Any]]) -> None:
        """Persist immutable CSO unit rows for a custody set.

        Args:
            cso_id (str): Identifier of the parent ``CustodySetObject``.
            units (Sequence[Mapping[str, Any]]): Sequence of unit payload mappings
                conforming to the ``cso_units`` schema.
        """

    @abstractmethod
    def record_evaluation(self, row: Mapping[str, Any]) -> None:
        """Persist one completed trial evaluation leaf.

        Args:
            row (Mapping[str, Any]): Evaluation record keyed by
                ``trial_evidence_sha256`` and conforming to ``cso_evaluations``.
        """

    @abstractmethod
    def record_power_telemetry(self, row: Mapping[str, Any]) -> None:
        """Persist one hardware power window record.

        Args:
            row (Mapping[str, Any]): Power telemetry sample keyed by ``sample_id`` and
                conforming to ``cso_power_telemetry``.
        """

    @abstractmethod
    def list_evaluations(self, cso_id: str) -> list[dict[str, Any]]:
        """Read back evaluation rows ordered by ``trial_evidence_sha256``.

        Args:
            cso_id (str): Custody set identifier used to filter stored evaluations.

        Returns:
            list[dict[str, Any]]: Matching evaluation records sorted in ascending
            lexicographic order by ``trial_evidence_sha256``.
        """
