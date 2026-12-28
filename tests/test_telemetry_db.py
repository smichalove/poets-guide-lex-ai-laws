"""Unit tests for TelemetryDatabase provisioning and SHA3-512 ordinal root helpers."""

from __future__ import annotations

from pathlib import Path

import pytest

from lex_bench.storage.telemetry_db import (
    DEFAULT_SCHEMA_PATH,
    EXPECTED_TABLES,
    TelemetryDatabase,
    _split_admin_dsn,
    compute_ordinal_root,
)


def test_bootstrap_sqlite_creates_all_five_tables(tmp_path: Path) -> None:
    """Verify SQLite bootstrap creates all expected telemetry tables idempotently."""
    db_file = tmp_path / "lex_telemetry.db"
    first = TelemetryDatabase.bootstrap_sqlite(db_file)
    assert first.backend == "sqlite"
    assert first.database_created is True
    assert set(EXPECTED_TABLES).issubset(set(first.tables_verified))
    assert len(first.schema_sha3_512) == 128

    second = TelemetryDatabase.bootstrap_sqlite(db_file)
    assert second.database_created is False
    assert second.tables_verified == first.tables_verified


def test_split_admin_dsn_validates_database_identifier() -> None:
    """Verify PostgreSQL DSN splitting strips target DB safely and rejects SQL injection."""
    admin, db = _split_admin_dsn("postgresql://127.0.0.1:5432/lex_telemetry")
    assert admin == "postgresql://127.0.0.1:5432/postgres"
    assert db == "lex_telemetry"

    with pytest.raises(ValueError):
        _split_admin_dsn("postgresql://127.0.0.1:5432/bad;DROP TABLE x")


def test_default_postgres_schema_file_and_ordinal_root() -> None:
    """Verify canonical SQL schema exists and SHA3-512 ordinal root is order-sensitive."""
    ddl = DEFAULT_SCHEMA_PATH.read_text(encoding="utf-8")
    for tbl in EXPECTED_TABLES:
        assert tbl in ddl
    r1 = compute_ordinal_root(["aaa", "bbb"])
    r2 = compute_ordinal_root(["bbb", "aaa"])
    assert len(r1) == 128
    assert r1 != r2
