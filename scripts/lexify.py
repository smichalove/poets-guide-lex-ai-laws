#!/usr/bin/env python3
"""Run LEX prompt auditing and deterministic rewriting against any AI codebase.

Default mode is dry-run, emitting before/after LEX telemetry and unified diffs
without mutating files. Pass ``--apply`` to rewrite discovered prompts in place
after fail-closed ``ast.parse()`` syntax verification.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

_REPO_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_REPO_SRC) not in sys.path:
    sys.path.insert(0, str(_REPO_SRC))

from lex_bench.lexifier import (  # noqa: E402
    LexifyResult,
    apply_results_to_file,
    discover_prompts,
    lexify_candidate,
)


def _to_json_record(res: LexifyResult) -> dict[str, object]:
    """Serialize a LexifyResult into a JSON-compatible dictionary.

    Args:
        res (LexifyResult): Prompt audit and rewrite outcome produced by
            ``lexify_candidate``.

    Returns:
        dict[str, object]: Dictionary containing file location, audit metrics
            before and after rewriting, deltas, warnings, and prompt texts.
    """
    return {
        "path": str(res.candidate.path),
        "kind": res.candidate.kind,
        "symbol": res.candidate.symbol,
        "line_start": res.candidate.line_start,
        "line_end": res.candidate.line_end,
        "changed": res.changed,
        "word_delta_pct": res.word_delta_pct,
        "token_delta_pct": res.token_delta_pct,
        "before": asdict(res.before_audit),
        "after": asdict(res.after_audit),
        "warnings": list(res.warnings),
        "original": res.candidate.text,
        "lexified": res.lexified_text,
    }


def main(argv: Sequence[str] | None = None) -> int:
    """Run the repository-integrated LEX prompt auditor and rewriter CLI.

    Args:
        argv (Sequence[str] | None): Optional CLI argument vector. When
            ``None``, arguments are parsed from ``sys.argv[1:]``.

    Returns:
        int: Process exit code (``0`` on success, ``2`` when the target path
            does not exist).
    """
    parser = argparse.ArgumentParser(
        description="Audit and deterministically rewrite prompts in any AI codebase using LEX rules.",
    )
    parser.add_argument("target", type=Path, help="File or repository directory to scan")
    parser.add_argument("--apply", action="store_true", help="Rewrite modified prompts in place")
    parser.add_argument("--backup", action="store_true", help="Write .bak before modifying files")
    parser.add_argument("--ctx", type=int, default=8192, help="Context window for KV headroom check")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"), help="Ollama HTTP endpoint")
    parser.add_argument("--model", default="gemma4:12b", help="Ollama model for semantic LEX rewriting")
    parser.add_argument("--no-ollama", action="store_true", help="Disable Ollama and use deterministic fallback only")
    parser.add_argument("--include-tests", action="store_true", help="Also scan test files")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")
    args = parser.parse_args(argv)

    target = args.target.resolve()
    if not target.exists():
        print(f"ERROR: target not found: {target}", file=sys.stderr)
        return 2

    candidates = discover_prompts(target, include_tests=args.include_tests)
    results = [
        lexify_candidate(
            c,
            num_ctx=args.ctx,
            use_ollama=not args.no_ollama,
            ollama_url=args.ollama_url,
            ollama_model=args.model,
        )
        for c in candidates
    ]

    written_files: list[str] = []
    if args.apply:
        by_file: dict[Path, list[LexifyResult]] = defaultdict(list)
        for r in results:
            by_file[r.candidate.path].append(r)
        for path, file_results in sorted(by_file.items()):
            if apply_results_to_file(path, file_results, backup=args.backup):
                written_files.append(str(path))

    if args.json:
        payload = {
            "target": str(target),
            "mode": "apply" if args.apply else "dry-run",
            "total_prompts": len(results),
            "changed_prompts": sum(1 for r in results if r.changed),
            "written_files": written_files,
            "results": [_to_json_record(r) for r in results],
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"LEXIFIER ({'APPLY' if args.apply else 'DRY-RUN'}) target={target}")
    print(f"Discovered {len(results)} prompt(s); {sum(1 for r in results if r.changed)} need LEX fixes.\n")

    for r in results:
        c = r.candidate
        status = "MODIFIED" if r.changed else "PASS"
        print(
            f"[{status}] {c.path}:{c.line_start} ({c.symbol}) | "
            f"words {r.before_audit.word_count}->{r.after_audit.word_count} ({r.word_delta_pct:+.1f}%) | "
            f"tokens {r.before_audit.token_count}->{r.after_audit.token_count} ({r.token_delta_pct:+.1f}%) | "
            f"law_pass {r.before_audit.passes_single_tuple_law}->{r.after_audit.passes_single_tuple_law}"
        )
        if r.before_audit.banned_openers_found:
            print(f"  stripped_openers: {list(r.before_audit.banned_openers_found)}")
        for w in r.warnings:
            print(f"  WARNING: {w}")
        if r.changed:
            diff = r.unified_diff()
            if diff:
                print(diff)

    if args.apply:
        print(f"Applied updates to {len(written_files)} file(s).")
    elif any(r.changed for r in results):
        print("Dry-run only. Re-run with --apply to write changes.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
