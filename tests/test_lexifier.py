"""Unit tests for lex_bench.lexifier, scripts/lexify.py, and portable skills/lexifier.

Covers boilerplate stripping, placeholder and fenced-code preservation, AST prompt
discovery and safe in-place rewriting, CLI JSON reporting, local syntagmatic
adjacency verification, UserStory/DataStruct translation objects, post-LLM P_30
repair, readiness gating, and standalone skill PR-SBOM generation.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import ast
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from lex_bench.lexical_auditor import LexicalAuditor
from lex_bench.lexifier import (
    DEFAULT_LEX_PROFILE,
    DataStruct,
    LexTranslationObject,
    UserStory,
    _ensure_p30_post_llm,
    apply_results_to_file,
    discover_prompts,
    evaluate_readiness,
    extract_structural_anchors,
    lexify_candidate,
    lexify_text,
)


def test_lexify_text_strips_boilerplate_and_preserves_placeholders() -> None:
    """Verify lexify_text strips banned openers while preserving placeholders and code blocks.

    Confirms deterministic offline compaction removes conversational persona
    openers, passes the Single-Tuple Law, lowers word count, emits zero warnings,
    and retains template placeholders and fenced JSON verbatim.
    """
    raw = (
        "You are an expert AI assistant. Please carefully analyze the record below.\n"
        "In order to help the user, please make sure to extract {entity_name} and "
        "<<DATE_RANGE>> in valid JSON format.\n"
        '```json\n{"entity": "value"}\n```'
    )
    cleaned, before, after, warnings = lexify_text(raw, use_ollama=False)
    assert "you are an expert" in before.banned_openers_found
    assert not after.banned_openers_found
    assert after.passes_single_tuple_law
    assert "{entity_name}" in cleaned
    assert "<<DATE_RANGE>>" in cleaned
    assert '```json\n{"entity": "value"}\n```' in cleaned
    assert after.word_count < before.word_count
    assert not warnings


def test_discover_and_apply_python_file(tmp_path: Path) -> None:
    """Verify AST prompt discovery, backup creation, and syntax-valid in-place rewriting.

    Args:
        tmp_path (Path): Pytest temporary directory for writing and rewriting a sample module.
    """
    sample = tmp_path / "agent.py"
    sample.write_text(
        'SYSTEM_PROMPT = """You are a helpful AI assistant.\n'
        "Please carefully extract the invoice_id and total_usd from {document_text}.\n"
        "Return only valid JSON.\n"
        '"""\n'
        "\n"
        "def build_messages(doc: str) -> list[dict[str, str]]:\n"
        '    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": doc}]\n',
        encoding="utf-8",
    )

    candidates = discover_prompts(sample)
    assert len(candidates) == 1
    assert candidates[0].symbol == "SYSTEM_PROMPT"

    results = [lexify_candidate(c, use_ollama=False) for c in candidates]
    assert results[0].changed
    assert results[0].after_audit.passes_single_tuple_law

    wrote = apply_results_to_file(sample, results, backup=True)
    assert wrote
    assert (tmp_path / "agent.py.bak").is_file()

    updated_src = sample.read_text(encoding="utf-8")
    ast.parse(updated_src)
    assert "You are a helpful AI assistant" not in updated_src
    assert "{document_text}" in updated_src


def test_lexify_cli_json_output(tmp_path: Path) -> None:
    """Verify scripts/lexify.py --json reports prompt counts and Single-Tuple Law pass.

    Args:
        tmp_path (Path): Pytest temporary directory holding a sample Python prompt file.
    """
    sample = tmp_path / "worker.py"
    sample.write_text(
        'prompt = "You are an expert engineer. Please kindly parse the SQL schema and return JSON."\n',
        encoding="utf-8",
    )
    repo_root = Path(__file__).resolve().parent.parent
    proc = subprocess.run(
        [sys.executable, str(repo_root / "scripts" / "lexify.py"), str(sample), "--no-ollama", "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert payload["total_prompts"] == 1
    assert payload["changed_prompts"] == 1
    assert payload["results"][0]["after"]["passes_single_tuple_law"] is True


def test_syntagmatic_adjacency_requires_local_coupling() -> None:
    """Verify portable lexify enforces <=3-token syntagmatic coupling over scattered keywords.

    Dynamically loads skills/lexifier/scripts/lexify.py and checks that distant
    pillar words fail syntagmatic_adjacency_pass while tightly coupled clauses pass.
    """
    spec = importlib.util.spec_from_file_location(
        "portable_lexify",
        Path(__file__).resolve().parent.parent / "skills" / "lexifier" / "scripts" / "lexify.py",
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["portable_lexify"] = mod
    spec.loader.exec_module(mod)

    scattered = "Extract the historical county record from the archive and then eventually produce valid JSON."
    coupled = "Extract strict JSON from the historical county archive record."
    assert mod.audit_prompt(scattered).syntagmatic_adjacency_pass is False
    assert mod.audit_prompt(coupled).syntagmatic_adjacency_pass is True


def test_asset_decomposition_translation_object() -> None:
    """Verify LexTranslationObject emits valid compacted and non-dense prompts from asset specs.

    Constructs a UserStory and DataStruct pair with a placeholder invariant and
    confirms both compacted and non-dense translation methods preserve {deed_id}
    while the compacted output satisfies Single-Tuple Law.
    """
    story = UserStory(
        goal="Extract strict JSON",
        target_register="deed_ocr",
        invariants=("Preserve {deed_id} verbatim.",),
    )
    struct = DataStruct(
        schema_keys=("grantor", "grantee", "parcel_id"),
        constraints=("Return only valid JSON.",),
    )
    translator = LexTranslationObject(user_story=story, data_struct=struct)
    res_compact = translator.translate_compacted(use_ollama=False)
    res_nondense = translator.translate_non_dense()
    assert "{deed_id}" in res_compact.lexified_text
    assert "{deed_id}" in res_nondense.lexified_text
    assert res_compact.after_audit.passes_single_tuple_law is True


def test_post_llm_p30_repair_strips_act_as_and_enforces_adjacency() -> None:
    """Verify _ensure_p30_post_llm removes 'Act as' persona drift and restores Single-Tuple Law.

    Checks that post-Ollama repair strips conversational framing without introducing
    awkward duplicate adverbs or synthetic TASK: prefixes while passing LexicalAuditor.
    """
    drifted = "Act as insurance FNOL agent. Speak briefly and collect claimant vehicle facts."
    repaired = _ensure_p30_post_llm(drifted, DEFAULT_LEX_PROFILE, num_ctx=8192)
    audit = LexicalAuditor.audit_prompt(repaired, DEFAULT_LEX_PROFILE, num_ctx=8192)
    assert not repaired.lower().startswith("act as")
    assert "only strictly" not in repaired.lower()
    assert "TASK:" not in repaired
    assert audit.passes_single_tuple_law is True


def test_readiness_flags_word_inflation_and_dropped_structural_anchors() -> None:
    """Verify evaluate_readiness catches dropped structural markers and excessive compression.

    Confirms extract_structural_anchors detects XML/output tags, over-compressed
    candidates missing anchors receive NEEDS_POLISH with diagnostic reasons, and
    anchor-preserving candidates above the retention floor receive READY_TO_FILE.
    """
    original = (
        "Answer the question using provided summaries.\n"
        "<role>analyst</role>\n"
        + ("Detailed domain context sentence for testing retention. " * 25)
        + "\nFINAL ANSWER: concise output\nSOURCES: doc1, doc2\n"
    )
    anchors = extract_structural_anchors(original)
    assert "FINAL ANSWER:" in anchors
    assert "SOURCES:" in anchors
    assert "<role>" in anchors

    # Over-compressed output missing structural markers -> NEEDS_POLISH
    stripped = "Extract deterministic rules from summaries and answer cleanly."
    audit_stripped = LexicalAuditor.audit_prompt(stripped, DEFAULT_LEX_PROFILE, num_ctx=8192)
    status_bad, reasons_bad = evaluate_readiness(original, stripped, audit_stripped, min_retention_ratio=0.15)
    assert status_bad == "NEEDS_POLISH"
    assert any("dropped_structural_anchors" in r for r in reasons_bad)
    assert any("retention_below_floor" in r for r in reasons_bad)

    # Clean compaction keeping all anchors and >=15% retention -> READY_TO_FILE
    clean = (
        "Extract deterministic answers from summaries.\n"
        "<role>analyst</role>\n"
        + ("Concise preserved requirement line for testing retention. " * 6)
        + "\nFINAL ANSWER: concise output\nSOURCES: doc1\n"
    )
    audit_clean = LexicalAuditor.audit_prompt(clean, DEFAULT_LEX_PROFILE, num_ctx=8192)
    status_ok, reasons_ok = evaluate_readiness(original, clean, audit_clean, min_retention_ratio=0.15)
    assert status_ok == "READY_TO_FILE"
    assert reasons_ok == ()


def test_portable_skill_ts_claude_discovery_lexentr_and_sbom(tmp_path: Path) -> None:
    """Verify standalone skills/lexifier CLI discovers TS/Claude prompts, grades LEXentr, and writes PR-SBOM.

    Args:
        tmp_path (Path): Pytest temporary directory containing synthetic .claude and .ts files.
    """
    claude_dir = tmp_path / ".claude" / "commands"
    claude_dir.mkdir(parents=True)
    (claude_dir / "triage.md").write_text(
        "You are an expert assistant. Please carefully review {user_input} and classify issues.\n",
        encoding="utf-8",
    )
    (tmp_path / "repl.ts").write_text(
        "const SYSTEM_PROMPT = `You are a helpful AI assistant. Please carefully parse {query} and return valid JSON.`;\n",
        encoding="utf-8",
    )
    sbom_path = tmp_path / "out_sbom.json"
    repo_root = Path(__file__).resolve().parent.parent
    proc = subprocess.run(
        [
            sys.executable,
            str(repo_root / "skills" / "lexifier" / "scripts" / "lexify.py"),
            str(tmp_path),
            "--no-ollama",
            "--json",
            "--sbom-out",
            str(sbom_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert payload["total_prompts"] == 2
    kinds = {r["kind"] for r in payload["results"]}
    assert kinds == {"text_file", "ts_template"}
    for r in payload["results"]:
        assert r["lexentr_before"]["score"] > 0.0
        assert "UNQUARANTINED_PROMPT_INJECTION_SURFACE" in r["lexentr_before"]["antipatterns"]
        assert "30.31" in r["lexentr_before"]["law_slots_triggered"]
        assert r["after"]["passes_single_tuple_law"] is True

    sbom = json.loads(sbom_path.read_text(encoding="utf-8"))
    assert sbom["bomFormat"] == "CycloneDX-LEX-CodeDeed"
    assert len(sbom["components"]) == 2
