"""Idempotent database provisioning and SHA3-512 ordinal ledger helpers for lex_telemetry.

Supports both production PostgreSQL clusters (via psycopg2) and zero-dependency
local SQLite mirrors so downstream researchers and CI suites can bootstrap the
full canonical_studies -> wild_repos -> prompt_defects -> silicon_runs ->
github_issues schema with a single Python call.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import hashlib
import re
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse, urlunparse

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parent / "lex_telemetry_schema.sql"
DEFAULT_SQLITE_SCHEMA_PATH = Path(__file__).resolve().parent / "lex_telemetry_sqlite_schema.sql"
EXPECTED_TABLES: tuple[str, ...] = (
    "canonical_studies",
    "wild_repos",
    "prompt_defects",
    "silicon_runs",
    "task_eval_runs",
    "github_issues",
)


@dataclass(frozen=True, slots=True)
class BootstrapReport:
    """Verification report returned after initializing a telemetry database.

    Attributes:
        backend (str): Provisioned database backend identifier (``"postgresql"`` or
            ``"sqlite"``).
        target (str): Target PostgreSQL database name or local SQLite file path.
        database_created (bool): ``True`` if the database did not previously exist and
            was newly created during bootstrap.
        tables_verified (tuple[str, ...]): Sorted tuple of table names confirmed present
            in the target schema after applying DDL.
        schema_sha3_512 (str): Hexadecimal SHA3-512 digest of the applied DDL script.
    """

    backend: str
    target: str
    database_created: bool
    tables_verified: tuple[str, ...]
    schema_sha3_512: str


def compute_ordinal_root(digests: Sequence[str]) -> str:
    """Compute a NIST FIPS 202 SHA3-512 ordinal root over an ordered digest sequence.

    Streams each UTF-8 digest followed by a newline delimiter into a SHA3-512 hasher
    so the resulting root is strictly sensitive to both content and element order.

    Args:
        digests (Sequence[str]): Ordered sequence of hexadecimal digest strings to bind.

    Returns:
        str: Lowercase 128-character hexadecimal SHA3-512 digest.
    """
    hasher = hashlib.sha3_512()
    for digest in digests:
        hasher.update(digest.encode("utf-8"))
        hasher.update(b"\n")
    return hasher.hexdigest()


def _split_admin_dsn(dsn: str) -> tuple[str, str]:
    """Derive a maintenance ``postgres`` DSN and validated target database identifier.

    Parses ``dsn``, extracts the path database name, rejects names failing the strict
    PostgreSQL identifier regex ``[A-Za-z_][A-Za-z0-9_]*`` to prevent SQL injection,
    and rewrites the URI path to ``/postgres``.

    Args:
        dsn (str): PostgreSQL connection URI targeting the desired telemetry database.

    Returns:
        tuple[str, str]: Pair of ``(admin_dsn, db_name)`` where ``admin_dsn`` connects
        to the maintenance ``postgres`` database and ``db_name`` is the validated target.

    Raises:
        ValueError: If the target database name in ``dsn`` is empty or invalid.
    """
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
        """Create the target PostgreSQL database if it does not already exist.

        Connects to the maintenance ``postgres`` database with autocommit enabled,
        checks ``pg_database`` for the validated target identifier, and executes a
        quoted ``CREATE DATABASE`` statement only when absent.

        Args:
            dsn (str): PostgreSQL connection URI specifying the target database name.

        Returns:
            bool: ``True`` if a new database was created; ``False`` if it already existed.

        Raises:
            ValueError: If ``dsn`` specifies an invalid target PostgreSQL database name.
        """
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
        """Apply the PostgreSQL telemetry schema idempotently and verify all tables.

        Reads the UTF-8 SQL schema from ``schema_path``, hashes its contents with
        SHA3-512, executes the DDL against ``dsn``, queries ``information_schema.tables``
        in schema ``public``, and verifies every table in ``EXPECTED_TABLES`` exists.

        Args:
            dsn (str): PostgreSQL connection URI for the target telemetry database.
            schema_path (Path): Path to the SQL DDL file (defaults to
                ``DEFAULT_SCHEMA_PATH``).

        Returns:
            tuple[tuple[str, ...], str]: Pair of sorted verified public table names and
            the lowercase SHA3-512 hexadecimal digest of the applied schema text.

        Raises:
            RuntimeError: If any table listed in ``EXPECTED_TABLES`` is missing after
                executing the DDL script.
        """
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
        """Create the PostgreSQL database if absent, apply DDL, and verify all five tables.

        Args:
            dsn (str): PostgreSQL connection URI for the target telemetry database.
            schema_path (Path): Path to the canonical SQL DDL file to apply.

        Returns:
            BootstrapReport: Provisioning summary containing backend name, target DB,
            creation flag, verified tables, and schema SHA3-512 digest.

        Raises:
            ValueError: If ``dsn`` contains an invalid PostgreSQL database identifier.
            RuntimeError: If post-migration schema verification detects missing tables.
        """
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
    def bootstrap_sqlite(
        db_path: Path,
        schema_path: Path = DEFAULT_SQLITE_SCHEMA_PATH,
    ) -> BootstrapReport:
        """Create and initialize a zero-dependency local SQLite telemetry database.

        Enables SQLite foreign-key enforcement, loads and applies the external five-table
        DDL script from ``schema_path`` idempotently, and verifies that every table in
        ``EXPECTED_TABLES`` is present in ``sqlite_master``.

        Args:
            db_path (Path): Filesystem path for the local SQLite database file; parent
                directories are created automatically if missing.
            schema_path (Path): Path to the external SQLite DDL file (defaults to
                ``DEFAULT_SQLITE_SCHEMA_PATH``).

        Returns:
            BootstrapReport: Provisioning summary containing backend ``"sqlite"``,
            target path, creation flag, verified table names, and DDL SHA3-512 digest.

        Raises:
            FileNotFoundError: If ``schema_path`` does not exist.
            RuntimeError: If schema verification detects any missing expected tables.
        """
        if not schema_path.is_file():
            raise FileNotFoundError(f"Missing SQLite telemetry schema file: {schema_path}")
        sqlite_ddl = schema_path.read_text(encoding="utf-8")
        existed = db_path.exists()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.executescript(sqlite_ddl)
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
            schema_sha3_512=hashlib.sha3_512(sqlite_ddl.encode("utf-8")).hexdigest(),
        )
