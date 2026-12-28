#!/usr/bin/env python3
"""Autonomous multi-repo wild GitHub LEX compaction and N=10 ABABAB CUDA soak runner.

Clones specified public GitHub repositories into volatile RAMDisk, extracts the
highest-ROI failing prompt per repository via Python AST, runs sentinel-masked
LEX compaction with post-LLM P_30 enforcement, logs defects and drafted issues
(status='drafted', Law 80.81 locked) into PostgreSQL lex_telemetry, and executes
formal N=10 alternating ABABAB bare-metal CUDA soaktests with live NVML wattage.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from lex_bench.cadastral_bom import build_code_deed_bom
from lex_bench.lexicon import AnchorAuditReport
from lex_bench.lexifier import PromptCandidate, discover_prompts, lexify_candidate


def select_top_offender(repo_dir: Path) -> tuple[str, int, str, str] | None:
    """Select the highest-impact failing prompt candidate in a cloned repository.

    Discovers non-test prompts between 90 and 2,200 words, audits each with
    deterministic zero-LLM LEX rules, filters to prompts failing the Single-Tuple
    Law, and ranks candidates by word count plus a 200-point penalty per banned
    conversational opener.

    Args:
        repo_dir (Path): Root directory of the shallow-cloned repository.

    Returns:
        tuple[str, int, str, str] | None: Tuple of
        ``(rel_path, line_start, symbol, text)`` for the top-scoring failing
        prompt, or ``None`` if no qualifying failing prompt exists.
    """
    cands = discover_prompts(repo_dir, include_tests=False)
    scored: list[tuple[int, str, int, str, str]] = []
    for c in cands:
        words = len(c.text.split())
        if words < 90 or words > 2200:
            continue
        res_det = lexify_candidate(c, num_ctx=8192, use_ollama=False)
        if res_det.before_audit.passes_single_tuple_law:
            continue
        score = words + 200 * len(res_det.before_audit.banned_openers_found)
        rel = str(c.path.relative_to(repo_dir))
        scored.append((score, rel, c.line_start, c.symbol, c.text))
    if not scored:
        return None
    scored.sort(key=lambda x: x[0], reverse=True)
    _, rel, ln, sym, txt = scored[0]
    return rel, ln, sym, txt


def upsert_defect_and_draft_issue(
    dsn: str,
    study_id: str,
    repo_full_name: str,
    rel_path: str,
    line_start: int,
    symbol: str,
    ctrl_text: str,
    lex_text: str,
    before_audit: AnchorAuditReport,
    after_audit: AnchorAuditReport,
    readiness_status: str = "READY_TO_FILE",
    readiness_warnings: tuple[str, ...] = (),
) -> int:
    """Persist ``wild_repos``, ``prompt_defects``, and Law-80.81 drafted issue rows.

    Builds a SHA3-512 sealed Cadastral Code-Deed BOM for the candidate defect,
    upserts repository and defect telemetry into PostgreSQL, and creates a
    human-gated ``status='drafted'`` entry in ``github_issues`` if absent.

    Args:
        dsn (str): PostgreSQL connection DSN for the ``lex_telemetry`` database.
        study_id (str): Canonical parent study identifier for lineage binding.
        repo_full_name (str): Target GitHub repository slug (``owner/repo``).
        rel_path (str): Repository-relative source path containing the prompt.
        line_start (int): One-indexed starting line number of the prompt symbol.
        symbol (str): AST symbol or constant name holding the prompt string.
        ctrl_text (str): Verbatim original upstream prompt text.
        lex_text (str): LEX-compacted prompt text after masking and P_30 repair.
        before_audit (AnchorAuditReport): Lexical audit metrics before compaction.
        after_audit (AnchorAuditReport): Lexical audit metrics after compaction.
        readiness_status (str): Publication readiness tag (default
            ``"READY_TO_FILE"``).
        readiness_warnings (tuple[str, ...]): Diagnostic warnings emitted during
            compaction or readiness gating.

    Returns:
        int: Primary key ``defect_id`` of the inserted or updated
        ``prompt_defects`` record.
    """
    import psycopg2

    digest = hashlib.sha3_512(ctrl_text.encode("utf-8")).hexdigest()
    bom = build_code_deed_bom(
        study_id=study_id,
        repo_full_name=repo_full_name,
        file_path=rel_path,
        line_start=line_start,
        symbol=symbol,
        ctrl_text=ctrl_text,
        lex_text=lex_text,
        words_before=before_audit.word_count,
        words_after=after_audit.word_count,
        tokens_before=before_audit.token_count,
        tokens_after=after_audit.token_count,
        banned_openers=list(before_audit.banned_openers_found),
        law_before=before_audit.passes_single_tuple_law,
        law_after=after_audit.passes_single_tuple_law,
        readiness_status=readiness_status,
        readiness_warnings=readiness_warnings,
    )
    us_payload, ds_payload = bom.to_storage_payloads()
    conn = psycopg2.connect(dsn)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO wild_repos (repo_full_name, study_id, prompts_total, prompts_changed)
                VALUES (%s, %s, 1, 1)
                ON CONFLICT (repo_full_name) DO NOTHING
                """,
                (repo_full_name, study_id),
            )
            cur.execute(
                """
                SELECT defect_id FROM prompt_defects
                WHERE repo_full_name = %s AND file_path = %s AND line_start = %s AND symbol = %s
                LIMIT 1
                """,
                (repo_full_name, rel_path, line_start, symbol),
            )
            existing = cur.fetchone()
            if existing is not None:
                defect_id = int(existing[0])
                cur.execute(
                    """
                    UPDATE prompt_defects
                    SET words_after = %s, tokens_after = %s, compacted_text = %s,
                        adj_after = %s, law_after = %s,
                        user_story_json = %s, data_struct_json = %s
                    WHERE defect_id = %s
                    """,
                    (
                        after_audit.word_count,
                        after_audit.token_count,
                        lex_text,
                        after_audit.passes_single_tuple_law,
                        after_audit.passes_single_tuple_law,
                        json.dumps(us_payload),
                        json.dumps(ds_payload),
                        defect_id,
                    ),
                )
            else:
                cur.execute(
                    """
                    INSERT INTO prompt_defects (
                        repo_full_name, file_path, line_start, symbol,
                        words_before, words_after, tokens_before, tokens_after,
                        banned_openers, adj_before, adj_after, law_before, law_after,
                        original_digest, hash_alg, user_story_json, data_struct_json,
                        compacted_text, non_dense_text
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        %s, 'SHA3-512', %s, %s, %s, %s
                    )
                    RETURNING defect_id
                    """,
                    (
                        repo_full_name,
                        rel_path,
                        line_start,
                        symbol,
                        before_audit.word_count,
                        after_audit.word_count,
                        before_audit.token_count,
                        after_audit.token_count,
                        json.dumps(list(before_audit.banned_openers_found)),
                        False,
                        after_audit.passes_single_tuple_law,
                        before_audit.passes_single_tuple_law,
                        after_audit.passes_single_tuple_law,
                        digest,
                        json.dumps(us_payload),
                        json.dumps(ds_payload),
                        lex_text,
                        ctrl_text,
                    ),
                )
                defect_id = int(cur.fetchone()[0])
            cur.execute(
                "SELECT issue_id FROM github_issues WHERE repo_full_name = %s AND defect_id = %s",
                (repo_full_name, defect_id),
            )
            if cur.fetchone() is None:
                title = f"[LEX] Compact & front-load {symbol} in {rel_path} (Teach, Learn, Care)"
                cur.execute(
                    """
                    INSERT INTO github_issues (repo_full_name, defect_id, status, issue_title, agents_md_included)
                    VALUES (%s, %s, 'drafted', %s, TRUE)
                    """,
                    (repo_full_name, defect_id, title),
                )
        conn.commit()
        return defect_id
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    """Clone target repos to RAMDisk, compact top offenders, and run ABABAB soaks.

    Args:
        argv (list[str] | None): Optional CLI argument vector; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        int: Exit code ``0`` after completing the multi-repository soak batch.
    """
    parser = argparse.ArgumentParser(description="Autonomous multi-repo LEX soak pipeline.")
    parser.add_argument("--repos", nargs="+", required=True, help="GitHub owner/repo targets.")
    parser.add_argument("--ollama-url", required=True, help="Ollama endpoint for compaction & soak.")
    parser.add_argument("--compact-model", default="gemma4:12b", help="Model for semantic compaction.")
    parser.add_argument("--soak-models", nargs="+", default=["gemma4:26b"], help="Models to soaktest.")
    parser.add_argument("--ssh-nvml", default=None, help="SSH host alias for NVML power streaming.")
    parser.add_argument("--gpu-index", type=int, default=0, help="CUDA GPU index for nvidia-smi -i (default: 0).")
    parser.add_argument(
        "--nvml-mode",
        choices=("auto", "none", "local", "ssh"),
        default="auto",
        help="NVML power polling mode forwarded to run_wilcoxon_abab_soak.py.",
    )
    parser.add_argument(
        "--min-retention-ratio",
        type=float,
        default=0.15,
        help="Minimum words_after/words_before floor before flagging NEEDS_POLISH.",
    )
    parser.add_argument("--pairs", type=int, default=10, help="Alternating ABABAB pairs per model.")
    parser.add_argument("--pg-dsn", default=os.environ.get("LEX_TELEMETRY_DSN", ""), help="Postgres DSN.")
    parser.add_argument("--study-id", default="STUDY-20261227-SOAK2", help="Parent study_id.")
    parser.add_argument("--node-label", default="cuda-node", help="Telemetry node label.")
    parser.add_argument("--gpu-label", default="CUDA-GPU", help="Telemetry GPU label.")
    parser.add_argument("--stage-root", type=Path, default=Path("/dev/shm"), help="Volatile staging root.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for JSON soak summaries.")
    args = parser.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    soak_script = ROOT / "scripts" / "run_wilcoxon_abab_soak.py"

    for repo in args.repos:
        safe = repo.replace("/", "__")
        tmp_dir = Path(tempfile.mkdtemp(prefix=f"lex_roam_{safe}_", dir=str(args.stage_root)))
        try:
            print(f"\n=== [ROAM] CLONING {repo} -> {tmp_dir} ===", flush=True)
            clone_res = subprocess.run(
                ["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", str(tmp_dir / "repo")],
                capture_output=True,
                text=True,
                timeout=90,
            )
            if clone_res.returncode != 0:
                print(f"[SKIP] clone failed for {repo}: {clone_res.stderr.strip()[:200]}", flush=True)
                continue
            picked = select_top_offender(tmp_dir / "repo")
            if picked is None:
                print(f"[SKIP] no failing 90-2200w prompt found in {repo}", flush=True)
                continue
            rel_path, line_start, symbol, ctrl_text = picked
            cand = PromptCandidate(Path(rel_path), "python_ast", symbol, line_start, line_start, 0, 0, ctrl_text)
            res = lexify_candidate(
                cand,
                num_ctx=8192,
                use_ollama=True,
                ollama_url=args.ollama_url,
                ollama_model=args.compact_model,
                min_retention_ratio=args.min_retention_ratio,
            )
            print(
                f"[COMPACTED] {repo} {rel_path}:{line_start} ({symbol}) | "
                f"words {res.before_audit.word_count}->{res.after_audit.word_count} ({res.word_delta_pct:+.1f}%) | "
                f"law={res.after_audit.passes_single_tuple_law} | readiness={res.readiness_status} | warnings={list(res.warnings)}",
                flush=True,
            )
            ctrl_file = tmp_dir / "ctrl.txt"
            lex_file = tmp_dir / "lex.txt"
            ctrl_file.write_text(ctrl_text, encoding="utf-8")
            lex_file.write_text(res.lexified_text, encoding="utf-8")

            defect_id = 0
            if args.pg_dsn:
                defect_id = upsert_defect_and_draft_issue(
                    args.pg_dsn,
                    args.study_id,
                    repo,
                    rel_path,
                    line_start,
                    symbol,
                    ctrl_text,
                    res.lexified_text,
                    res.before_audit,
                    res.after_audit,
                    readiness_status=res.readiness_status,
                    readiness_warnings=res.warnings,
                )
                print(f"[DB] upserted defect_id={defect_id} + drafted issue for {repo}", flush=True)

            for model in args.soak_models:
                arch = "Dense" if ("31b" in model or "12b" in model) else "MoE"
                out_json = args.out_dir / f"{safe}__{model.replace(':', '_')}.json"
                cmd = [
                    sys.executable,
                    str(soak_script),
                    "--ollama-url", args.ollama_url,
                    "--model", model,
                    "--ctrl-file", str(ctrl_file),
                    "--lex-file", str(lex_file),
                    "--pairs", str(args.pairs),
                    "--out-json", str(out_json),
                    "--defect-id", str(defect_id or 1),
                    "--node-label", args.node_label,
                    "--gpu-label", args.gpu_label,
                    "--arch-class", arch,
                    "--user-task", "Execute your core task concisely on a representative sample input.",
                    "--pass-substr", "",
                    "--num-predict", "120",
                ]
                if args.ssh_nvml:
                    cmd.extend(["--ssh-nvml", args.ssh_nvml])
                cmd.extend(["--gpu-index", str(args.gpu_index), "--nvml-mode", args.nvml_mode])
                if args.pg_dsn:
                    cmd.extend(["--pg-dsn", args.pg_dsn])
                print(f"[SOAK] {repo} | {model} ({args.pairs} ABABAB pairs)", flush=True)
                subprocess.run(cmd, check=False)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
    print("\n=== [ROAM] MULTI-REPO SOAK BATCH COMPLETE ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
