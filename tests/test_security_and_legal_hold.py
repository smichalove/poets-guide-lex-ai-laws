"""Unit tests for metadata sanitization, legal-hold path guards, and storage immutability.

Verifies MetadataSanitizer detects private IP addresses, local user paths, email
identifiers, and custom blocked tokens; confirms assert_outside_legal_hold blocks
writes under protected roots; and tests JSONLStore and read-only SQLiteStore roundtrips.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from lex_bench.canonical import MetadataSanitizer, assert_outside_legal_hold
from lex_bench.storage.jsonl_store import JSONLStore
from lex_bench.storage.sqlite_store import SQLiteStore


def test_metadata_sanitizer_blocks_private_ip_path_and_email() -> None:
    """Verify MetadataSanitizer flags private IPs, OS user paths, emails, and custom tokens.

    Confirms clean payloads produce zero findings while payloads containing
    RFC1918 addresses, home-directory paths, email addresses, or operator-blocked
    hostnames raise ValueError fail-closed.
    """
    san = MetadataSanitizer(blocked_tokens=("secret-lab-host",))
    assert san.scan({"note": "clean benchmark summary"}) == ()
    with pytest.raises(ValueError, match="private_ip_detected"):
        san.assert_clean({"ip": "10.0.0.15"})
    with pytest.raises(ValueError, match="local_user_path_detected"):
        san.assert_clean("loaded from /Users/exampleuser/file.txt")
    with pytest.raises(ValueError, match="email_identifier_detected"):
        san.assert_clean("contact: person@example.org")
    with pytest.raises(ValueError, match="blocked_token_detected"):
        san.assert_clean("origin: secret-lab-host")


def test_legal_hold_blocks_writes_inside_protected_root(tmp_path: Path) -> None:
    """Verify assert_outside_legal_hold blocks paths inside protected directories and permits siblings.

    Args:
        tmp_path (Path): Pytest temporary directory hosting a mock protected archive root.
    """
    protected = tmp_path / "ro_archive"
    protected.mkdir()
    with pytest.raises(ValueError, match="Legal-hold"):
        assert_outside_legal_hold(protected / "out.json", protected_roots=(str(protected),))
    assert_outside_legal_hold(tmp_path / "safe" / "out.json", protected_roots=(str(protected),))


def test_jsonl_and_sqlite_stores_roundtrip_and_readonly(tmp_path: Path) -> None:
    """Verify JSONLStore and SQLiteStore persist records and enforce read-only SQLite immutability.

    Args:
        tmp_path (Path): Pytest temporary directory for creating isolated JSONL and SQLite stores.
    """
    js = JSONLStore(tmp_path / "jsonl")
    js.record_ledger({"ledger_id": "L1", "cso_id": "C1"})
    js.record_evaluation({"trial_evidence_sha256": "abc", "cso_id": "C1", "unit_id": "U1"})
    assert len(js.list_evaluations("C1")) == 1

    db_path = tmp_path / "custody.db"
    sq = SQLiteStore(db_path)
    sq.record_ledger(
        {
            "ledger_id": "L1",
            "scope_level": "PACK_ROOT",
            "cso_id": "C1",
            "pack_merkle_root_sha256": "root1",
            "record_count": 1,
            "created_at": "2026-12-20T00:00:00Z",
        }
    )
    sq.record_evaluation(
        {
            "trial_evidence_sha256": "aaa",
            "cso_id": "C1",
            "unit_id": "U1",
            "arm": "B",
            "repeat_idx": 0,
            "model_digest": "mock:v1",
            "prompt_sha256": "p1",
            "raw_output": "ok",
            "gate_results_json": "[]",
            "power_window_json": "{}",
            "valid_diagnosis": 1,
            "latency_s": 0.1,
        }
    )
    sq.close()

    ro = SQLiteStore.open_readonly_immutable(db_path)
    rows = ro.list_evaluations("C1")
    assert len(rows) == 1 and rows[0]["unit_id"] == "U1"
    with pytest.raises(PermissionError):
        ro.record_ledger({"ledger_id": "L2"})
    ro.close()
