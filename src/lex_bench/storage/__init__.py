"""Custody storage backends sharing four canonical DDL tables.

Re-exports the canonical four-table custody schema (`CANONICAL_DDL`) and the unified
`CustodyStore` persistence interface implemented by JSONL and SQLite backends.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from lex_bench.storage.base import CANONICAL_DDL, CustodyStore

__all__ = ["CANONICAL_DDL", "CustodyStore"]
