"""Idempotent database provisioning and SHA3-512 ordinal ledger helpers for lex_telemetry.

Supports both production PostgreSQL clusters (via psycopg2) and zero-dependency
local SQLite mirrors so downstream researchers and CI suites can bootstrap the
full canonical_studies -> wild_repos -> prompt_defects -> silicon_runs ->
github_issues schema with a single Python call.
"""

from __future__ import annotations

import hashlib
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence
from urllib.parse import urlparse, urlunparse

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parent / "lex_telemetry_schema.sql"
EXPECTED_TABLES: tuple[str, ...] = (
    "canonical_studies",
    "wild_repos",
    "prompt_defects",
    "silicon_runs",
    "github_issues",
)

_SQLITE_DDL = """
CREATE TABLE IF NOT EXISTS canonical_studies (
    study_id TEXT PRIMARY KEY,
    ordinal_index INTEGER NOT NULL UNIQUE,
    study_name TEXT NOT NULL,
    cso_id TEXT NOT NULL,
    repo_count INTEGER NOT NULL DEFAULT 0,
    prompt_count INTEGER NOT NULL DEFAULT 0,
    ordinal_root TEXT NOT NULL,
    parent_ordinal_root TEXT,
    hash_alg TEXT NOT NULL DEFAULT 'SHA3-512',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wild_repos (
    repo_full_name TEXT PRIMARY KEY,
    study_id TEXT NOT NULL REFERENCES canonical_studies(study_id) ON DELETE CASCADE,
    stars INTEGER NOT NULL DEFAULT 0,
    pushed_at TEXT,
    open_issues_count INTEGER NOT NULL DEFAULT 0,
    prompts_total INTEGER NOT NULL DEFAULT 0,
    prompts_changed INTEGER NOT NULL DEFAULT 0,
    law_pass_before INTEGER NOT NULL DEFAULT 0,
    law_pass_after INTEGER NOT NULL DEFAULT 0,
    adj_pass_before INTEGER NOT NULL DEFAULT 0,
    adj_pass_after INTEGER NOT NULL DEFAULT 0,
    banned_before INTEGER NOT NULL DEFAULT 0,
    banned_after INTEGER NOT NULL DEFAULT 0,
    over_400w_count INTEGER NOT NULL DEFAULT 0,
    roi_score REAL NOT NULL DEFAULT 0.0,
    scanned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS prompt_defects (
    defect_id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_full_name TEXT NOT NULL REFERENCES wild_repos(repo_full_name) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    line_start INTEGER NOT NULL,
    symbol TEXT NOT NULL,
    words_before INTEGER NOT NULL,
    words_after INTEGER NOT NULL,
    tokens_before INTEGER NOT NULL,
    tokens_after INTEGER NOT NULL,
    banned_openers TEXT NOT NULL DEFAULT '[]',
    adj_before INTEGER NOT NULL,
    adj_after INTEGER NOT NULL,
    law_before INTEGER NOT NULL,
    law_after INTEGER NOT NULL,
    original_digest TEXT NOT NULL,
    hash_alg TEXT NOT NULL DEFAULT 'SHA3-512',
    user_story_json TEXT NOT NULL,
    data_struct_json TEXT NOT NULL,
    compacted_text TEXT NOT NULL,
    non_dense_text TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(repo_full_name, file_path, line_start, symbol)
);

CREATE TABLE IF NOT EXISTS silicon_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE SET NULL,
    node_name TEXT NOT NULL,
    gpu_name TEXT NOT NULL,
    arch_class TEXT NOT NULL,
    model_name TEXT NOT NULL,
    arm TEXT NOT NULL,
    prompt_tokens INTEGER NOT NULL,
    wall_ms REAL NOT NULL,
    avg_watts REAL,
    joules REAL,
    tok_per_sec REAL,
    passed INTEGER NOT NULL,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS github_issues (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_full_name TEXT NOT NULL REFERENCES wild_repos(repo_full_name) ON DELETE CASCADE,
    defect_id INTEGER REFERENCES prompt_defects(defect_id) ON DELETE SET NULL,
    status TEXT NOT NULL DEFAULT 'drafted',
    issue_title TEXT NOT NULL,
    issue_url TEXT,
    agents_md_included INTEGER NOT NULL DEFAULT 1,
    filed_at TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


@dataclass(frozen=True, slots=True)
class BootstrapReport:
    """Verification report returned after initializing a telemetry database."""

    backend: str
    target: str
    database_created: bool
    tables_verified: tuple[str, ...]
    schema_sha3_512: str


def compute_ordinal_root(digests: Sequence[str]) -> str:
    """Compute NIST FIPS 202 SHA3-512 ordinal root over an ordered sequence of digests."""
    hasher = hashlib.sha3_512()
    for digest in digests:
        hasher.update(digest.encode("utf-8"))
        hasher.update(b"\n")
    return hasher.hexdigest()


def _split_admin_dsn(dsn: str) -> tuple[str, str]:
    """Derive maintenance 'postgres' DSN and target database name from a PostgreSQL URI."""
    parsed = urlparse(dsn)
    db_name = parsed.path.lstrip("/")
    if not db_name or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", db_name):
        raise ValueError(f"Invalid target PostgreSQL database name in DSN: {db_name!r}")
    admin_dsn = urlunparse(parsed._replace(path="/postgres"))
    return admin_dsn, db_name


class TelemetryDatabase:
    """Idempotent creator and schema manager for the LEX Pub/Sub telemetry database."""

    @staticmethod
    def create_database_if_missing(dsn: str) -> bool:
        """Create the target PostgreSQL database if it does not yet exist."""
        import psycopg2
        from psycopg2 import sql

        admin_dsn, db_name = _split_admin_dsn(dsn)
        conn = psycopg2.connect(admin_dsn)
        conn.autocommit = True
        created = False
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
                if cur.fetchone() is None:
                    cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
                    created = True
        finally:
            conn.close()
        return created

    @staticmethod
    def apply_postgres_schema(
        dsn: str,
        schema_path: Path = DEFAULT_SCHEMA_PATH,
    ) -> tuple[tuple[str, ...], str]:
        """Apply lex_telemetry_schema.sql idempotently and return verified table names."""
        import psycopg2

        ddl = schema_path.read_text(encoding="utf-8")
        schema_hash = hashlib.sha3_512(ddl.encode("utf-8")).hexdigest()
        conn = psycopg2.connect(dsn)
        try:
            with conn.cursor() as cur:
                cur.execute(ddl)
                cur.execute(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name"
                )
                present = tuple(row[0] for row in cur.fetchall())
            conn.commit()
        finally:
            conn.close()
        missing = [t for t in EXPECTED_TABLES if t not in present]
        if missing:
            raise RuntimeError(f"Schema verification failed; missing tables: {missing}")
        return present, schema_hash

    @classmethod
    def bootstrap_postgres(
        cls,
        dsn: str,
        schema_path: Path = DEFAULT_SCHEMA_PATH,
    ) -> BootstrapReport:
        """Create PostgreSQL database (if absent), apply DDL, and verify all 5 tables."""
        created = cls.create_database_if_missing(dsn)
        tables, schema_hash = cls.apply_postgres_schema(dsn, schema_path=schema_path)
        _, db_name = _split_admin_dsn(dsn)
        return BootstrapReport(
            backend="postgresql",
            target=db_name,
            database_created=created,
            tables_verified=tables,
            schema_sha3_512=schema_hash,
        )

    @staticmethod
    def bootstrap_sqlite(db_path: Path) -> BootstrapReport:
        """Create and initialize a zero-dependency local SQLite telemetry database."""
        existed = db_path.exists()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.executescript(_SQLITE_DDL)
            cur = conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
            present = tuple(row[0] for row in cur.fetchall())
            conn.commit()
        finally:
            conn.close()
        missing = [t for t in EXPECTED_TABLES if t not in present]
        if missing:
            raise RuntimeError(f"SQLite schema verification failed; missing tables: {missing}")
        return BootstrapReport(
            backend="sqlite",
            target=str(db_path),
            database_created=not existed,
            tables_verified=present,
            schema_sha3_512=hashlib.sha3_512(_SQLITE_DDL.encode("utf-8")).hexdigest(),
        )
