#!/usr/bin/env python3
"""Fail-closed public-hygiene gate for poets-guide-lex-ai-laws.

Walks the repository tree and fails non-zero whenever forbidden directories,
disallowed binary or database artifacts, or regex matches for corporate emails,
internal links, credentialed DSNs, private IPv4 ranges, or personal OS paths
are detected.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_DIRS = {"research"}
FORBIDDEN_EXTENSIONS = {".pdf", ".db", ".sqlite", ".pem", ".key", ".enc", ".pickle"}
ALLOWED_PDF_PREFIXES = ("docs/labnotes/", "docs/papers/", "docs/textbook/")

# Keep regexes generic and self-safe (no personal identifiers embedded in this public script)
CHECKS: list[tuple[str, re.Pattern[str]]] = [
    ("corporate_email", re.compile(r"\b[A-Za-z0-9._%+-]+@google\.com\b", re.I)),
    ("internal_go_link", re.compile(r"\bgo/[a-z0-9_-]{3,}\b", re.I)),
    ("db_dsn_with_creds", re.compile(r"postgres(?:ql)?://[^/\s]+:[^@\s]+@", re.I)),
    (
        "private_ip",
        re.compile(
            r"\b(?:192\.168\.\d{1,3}\.\d{1,3}|"
            r"100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3})\b"
        ),
    ),
    (
        "personal_os_path",
        re.compile(
            r"(?:/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|/srv/nas/|"
            r"[A-Za-z]:\\Users\\)",
            re.I,
        ),
    ),
    (
        "hardware_sku",
        re.compile(
            r"\b(?:RTX\s*[345]\d{3}|Tesla\s*[PVT]\d{2,3}|Mac-M[1-4](?:Pro|Max|Ultra)|"
            r"M[1-4]\s+(?:Pro|Max|Ultra))\b",
            re.I,
        ),
    ),
]

BINARY_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".otf", ".ttf", ".woff2", ".mp4", ".pyc"}
SELF_REL = "scripts/audit_public_hygiene.py"
TEST_ALLOWLIST = {"tests/test_security_and_legal_hold.py"}


def main() -> int:
    """Scan the repository tree for public-hygiene policy violations.

    Walks all non-ignored directories under ``ROOT``, checks forbidden top-level
    directories and file extensions, and scans text files against ``CHECKS``
    while skipping binary assets, self, and allowlisted security test fixtures.

    Returns:
        int: Exit code ``0`` when zero violations are detected, or ``1`` if any
        forbidden directory, disallowed extension, or regex hit is reported.
    """
    hits: list[str] = []

    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in (".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv")
        ]
        rel_dir = Path(dirpath).relative_to(ROOT)
        if rel_dir.parts and rel_dir.parts[0] in FORBIDDEN_DIRS:
            hits.append(f"FORBIDDEN_DIR: {rel_dir}")
            dirnames[:] = []
            continue

        for fn in filenames:
            p = Path(dirpath) / fn
            rel = str(p.relative_to(ROOT))
            if p.suffix.lower() in FORBIDDEN_EXTENSIONS:
                if p.suffix.lower() == ".pdf" and rel.startswith(ALLOWED_PDF_PREFIXES):
                    continue
                hits.append(f"FORBIDDEN_EXT: {rel}")
                continue
            if p.suffix.lower() in BINARY_EXTS or rel in (SELF_REL,) or rel in TEST_ALLOWLIST:
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for name, rx in CHECKS:
                for m in rx.finditer(txt):
                    hits.append(f"{name}: {rel} -> {m.group(0)!r}")

    if hits:
        print(f"AUDIT_FAILED ({len(hits)} violation(s)):", file=sys.stderr)
        for h in hits[:40]:
            print(f"  - {h}", file=sys.stderr)
        return 1

    print("PUBLIC_HYGIENE_AUDIT_PASS (0 violations)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
