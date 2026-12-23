"""CustodyStore ABC and identical 4-table DDL shared by JSONL, SQLite, and Postgres backends."""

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
        """Writes or updates a custody ledger entry."""

    @abstractmethod
    def record_units(self, cso_id: str, units: Sequence[Mapping[str, Any]]) -> None:
        """Persists immutable CSO unit rows."""

    @abstractmethod
    def record_evaluation(self, row: Mapping[str, Any]) -> None:
        """Persists one completed trial evaluation leaf."""

    @abstractmethod
    def record_power_telemetry(self, row: Mapping[str, Any]) -> None:
        """Persists one hardware power window record."""

    @abstractmethod
    def list_evaluations(self, cso_id: str) -> list[dict[str, Any]]:
        """Reads back evaluation rows ordered by trial_evidence_sha256."""
