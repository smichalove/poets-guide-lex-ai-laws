"""Canonical JSON serialization, SHA-256 helpers, legal-hold guard, and metadata sanitizer.

Provides deterministic UTF-8 JSON normalization across dataclasses, enums,
mappings, sets, sequences, and filesystem paths, alongside SHA-256 hashing,
read-only legal-hold boundary enforcement, and outbound metadata sanitization.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import dataclasses
import enum
import hashlib
import json
import os
import re
from collections.abc import Mapping, Sequence
from pathlib import Path

# Generic structural patterns only (never embed private lab hostnames or IPs in source).
_RFC1918_CGNAT_RE = re.compile(
    r"\b(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|"
    r"172\.(?:1[6-9]|2\d|3[0-1])(?:\.\d{1,3}){2}|"
    r"100\.(?:6[4-9]|[7-9]\d|1[0-1]\d|12[0-7])(?:\.\d{1,3}){2})\b"
)
_LOCAL_PATH_RE = re.compile(
    r"(?:(?<![A-Za-z0-9_])/(?:Users|home|srv/nas|Volumes)/[A-Za-z0-9._-]+|"
    r"\b[A-Za-z]:\\(?:Users|Backup|Archive)\\[A-Za-z0-9._-]+)",
    flags=re.IGNORECASE,
)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def _normalize(value: object) -> object:
    """Recursively normalize a Python object into canonically ordered JSON primitives.

    Args:
        value (object): Arbitrary Python object (dataclass instance, enum,
            mapping, set, sequence, ``Path``, or JSON scalar) to normalize.

    Returns:
        object: Deterministically ordered JSON-serializable structure with
        stringified sorted mapping keys, sorted set elements, enum values, and
        POSIX path strings.
    """
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {
            f.name: _normalize(getattr(value, f.name))
            for f in dataclasses.fields(value)
        }
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, Mapping):
        return {str(k): _normalize(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, (set, frozenset)):
        return sorted((_normalize(v) for v in value), key=lambda x: json.dumps(x, sort_keys=True))
    if isinstance(value, (list, tuple)):
        return [_normalize(v) for v in value]
    if isinstance(value, Path):
        return value.as_posix()
    return value


def canonical_json(obj: object) -> bytes:
    """Serialize an object deterministically as canonical UTF-8 JSON bytes.

    Args:
        obj (object): Python object to normalize and encode with sorted keys,
            compact separators, UTF-8 characters, and strict finite numbers.

    Returns:
        bytes: Canonical UTF-8 encoded JSON byte string.
    """
    normalized = _normalize(obj)
    return json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    """Compute the lowercase hexadecimal SHA-256 digest of raw bytes.

    Args:
        data (bytes): Raw byte sequence to hash.

    Returns:
        str: 64-character lowercase hexadecimal SHA-256 digest.
    """
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    """Compute the lowercase hexadecimal SHA-256 digest of UTF-8 text.

    Args:
        text (str): Unicode string encoded as UTF-8 prior to hashing.

    Returns:
        str: 64-character lowercase hexadecimal SHA-256 digest.
    """
    return sha256_bytes(text.encode("utf-8"))


def sha256_canonical(obj: object) -> str:
    """Compute the lowercase hexadecimal SHA-256 digest of canonical JSON output.

    Args:
        obj (object): Python object serialized via ``canonical_json`` before
            hashing.

    Returns:
        str: 64-character lowercase hexadecimal SHA-256 digest of the canonical
        JSON representation.
    """
    return sha256_bytes(canonical_json(obj))


def assert_outside_legal_hold(
    path: Path,
    protected_roots: Sequence[str] = (),
) -> None:
    """Assert that a target path lies outside all declared read-only legal-hold roots.

    Additional roots can be supplied via the ``LEX_LEGAL_HOLD_ROOTS``
    environment variable (path-separator delimited) without hardcoding personal
    drive paths in source.

    Args:
        path (Path): Filesystem path intended for write or mutation operations.
        protected_roots (Sequence[str]): Explicit read-only root directories
            that must never be modified.

    Raises:
        ValueError: If ``path`` (either verbatim or resolved) matches or falls
            under any protected legal-hold root.
    """
    env_roots = [
        item.strip()
        for item in os.environ.get("LEX_LEGAL_HOLD_ROOTS", "").split(os.pathsep)
        if item.strip()
    ]
    roots = list(protected_roots) + env_roots
    target_norm = path.expanduser().as_posix().lower().rstrip("/")
    target_resolved = path.expanduser().resolve(strict=False).as_posix().lower().rstrip("/")
    for root in roots:
        root_norm = Path(root).expanduser().as_posix().lower().rstrip("/")
        if not root_norm:
            continue
        if (
            target_norm == root_norm
            or target_norm.startswith(root_norm + "/")
            or target_resolved == root_norm
            or target_resolved.startswith(root_norm + "/")
        ):
            raise ValueError(f"Legal-hold write blocked under protected root: {root}")


class MetadataSanitizer:
    """Scanner rejecting private network addresses, local user paths, emails, and blocked tokens."""

    def __init__(self, blocked_tokens: Sequence[str] = ()) -> None:
        """Initialize the sanitizer with optional case-insensitive blocked tokens.

        Args:
            blocked_tokens (Sequence[str]): Additional sensitive substrings
                (blank entries ignored) to flag during sanitization scans.
        """
        self._blocked_tokens = tuple(t.lower() for t in blocked_tokens if t.strip())

    def scan(self, obj: object) -> tuple[str, ...]:
        """Scan a string or object for private network, path, email, or blocked-token leaks.

        Args:
            obj (object): Raw string or arbitrary object serialized via
                ``canonical_json`` before inspection.

        Returns:
            tuple[str, ...]: Ordered tuple of violation identifiers detected in
            ``obj``; empty tuple indicates a clean payload.
        """
        text = obj if isinstance(obj, str) else canonical_json(obj).decode("utf-8")
        violations: list[str] = []
        if _RFC1918_CGNAT_RE.search(text):
            violations.append("private_ip_detected")
        if _LOCAL_PATH_RE.search(text):
            violations.append("local_user_path_detected")
        if _EMAIL_RE.search(text):
            violations.append("email_identifier_detected")
        lowered = text.lower()
        for tok in self._blocked_tokens:
            if tok in lowered:
                violations.append(f"blocked_token_detected:{tok}")
        return tuple(violations)

    def assert_clean(self, obj: object) -> None:
        """Assert that a payload passes all metadata sanitization checks.

        Args:
            obj (object): Raw string or structured object to inspect via
                ``scan``.

        Raises:
            ValueError: If one or more sanitization violations are detected.
        """
        violations = self.scan(obj)
        if violations:
            raise ValueError(f"MetadataSanitizer rejected payload: {', '.join(violations)}")
