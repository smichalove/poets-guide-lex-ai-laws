#!/usr/bin/env python3
"""CLI utility to create and verify the LEX Pub/Sub telemetry database.

Supports PostgreSQL (``--dsn`` or ``$LEX_TELEMETRY_DSN``) and zero-dependency
local SQLite (``--sqlite /path/to/lex_telemetry.db``) with idempotent schema
creation and verification reporting.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from lex_bench.storage.telemetry_db import DEFAULT_SCHEMA_PATH, TelemetryDatabase


def main(argv: list[str] | None = None) -> int:
    """Create and verify the ``lex_telemetry`` PostgreSQL or SQLite database.

    Args:
        argv (list[str] | None): Optional CLI argument vector; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        int: Exit code ``0`` when schema bootstrap and verification succeed, or
        ``2`` if neither a PostgreSQL DSN nor a SQLite path is supplied.
    """
    parser = argparse.ArgumentParser(description="Bootstrap LEX Pub/Sub telemetry database.")
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument(
        "--dsn",
        default=os.environ.get("LEX_TELEMETRY_DSN", ""),
        help="PostgreSQL DSN (e.g. postgresql://127.0.0.1:5432/lex_telemetry).",
    )
    group.add_argument(
        "--sqlite",
        type=Path,
        default=None,
        help="Path to a local SQLite database file to create/verify.",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=DEFAULT_SCHEMA_PATH,
        help="Optional custom SQL schema path for PostgreSQL.",
    )
    args = parser.parse_args(argv)

    if args.sqlite is not None:
        report = TelemetryDatabase.bootstrap_sqlite(args.sqlite)
    elif args.dsn:
        report = TelemetryDatabase.bootstrap_postgres(args.dsn, schema_path=args.schema)
    else:
        parser.error("Provide --dsn (or set LEX_TELEMETRY_DSN) or --sqlite <path>.")
        return 2

    print(json.dumps(asdict(report), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
