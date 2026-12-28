"""Unit tests for Cadastral BOM Code Deeds and restartable V3 dynamic fabric daemon.

Validates UserStory/DataStruct serialization, CVSS v3.1 nonlinear LEXentr scoring,
CycloneDX-LEX-CodeDeed PR-SBOM emission, compute_nodes endpoint deduplication,
V3 VRAM-aware routing, failover pausing, ModelPolicyGuard filtering, and
model-grouped job planning.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Literal

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import run_v3_fabric_soak_daemon as v3_daemon
from lex_bench.cadastral_bom import (
    build_code_deed_bom,
    compute_lex_entropy_score,
    seal_cadastral_bom_ledger,
)
from lex_bench.lexifier import discover_prompts


def test_code_deed_bom_binds_user_story_data_struct_and_pr_sbom() -> None:
    """Verify CodeDeedBOM binds storage payloads, LEXentr grades, PR-SBOM, and ledger sealing.

    Exercises UserStory and DataStruct serialization, SHA3-512 code deed binding,
    HIGH-to-NONE and CRITICAL nonlinear CVSS v3.1 LEXentr transitions, CycloneDX
    PR-SBOM properties, and order-independent ledger root calculation.
    """
    ctrl = "You are a helpful assistant. Process {{user_input}} with {score}.\nFINAL ANSWER: return JSON."
    lex = "Process DATA_ONLY {{user_input}} deterministically with {score}.\nFINAL ANSWER: return JSON."
    bom = build_code_deed_bom(
        study_id="STUDY-TEST-1",
        repo_full_name="org/sample-agent",
        file_path="src/prompts.py",
        line_start=42,
        symbol="MAIN_PROMPT",
        ctrl_text=ctrl,
        lex_text=lex,
        words_before=15,
        words_after=10,
        tokens_before=20,
        tokens_after=14,
        banned_openers=["you are a helpful"],
        law_before=False,
        law_after=True,
        parent_ordinal_root="a" * 128,
    )
    us_json, ds_json = bom.to_storage_payloads()
    assert us_json["preserve_placeholders"] is True
    assert "LAW_120_PHYSICAL_ENERGY_IMPERATIVE" in us_json["invariants"]
    assert "user_input" in ds_json["schema_keys"]
    assert "score" in ds_json["schema_keys"]
    assert "FINAL ANSWER:" in ds_json["schema_keys"]
    assert ds_json["cadastral_bom"]["bom_sha3_512"] == bom.bom_sha3_512
    assert len(bom.bom_sha3_512) == 128

    sbom = bom.to_pr_sbom(witness_runs=20)
    assert sbom["bomFormat"] == "CycloneDX-LEX-CodeDeed"
    assert sbom["components"][0]["hashes"][0]["alg"] == "SHA3-512"
    props = {p["name"]: p["value"] for p in sbom["components"][0]["properties"]}
    assert props["lex:entropy_scale"] == "100.00->0.00"
    # Before has P_30 miss + banned opener + UNQUARANTINED_PROMPT_INJECTION_SURFACE -> HIGH (>=70)
    assert float(props["lex:entropy_score_before"]) >= 70.0
    # After adds DATA_ONLY quarantine + passes law + clean compaction ratio -> 0.00 NONE
    assert float(props["lex:entropy_score_after"]) == 0.0
    assert props["lex:entropy_severity"] == "HIGH->NONE"
    assert props["lex:entropy_vector_before"].startswith("LEXentr:1.0/")
    assert "/PI:H/" in props["lex:entropy_vector_before"]
    assert "/PI:Q/" in props["lex:entropy_vector_after"]
    assert "UNQUARANTINED_PROMPT_INJECTION_SURFACE" in props["lex:antipatterns_before"]
    assert "P30_ATTENTION_SINK_MISS" in props["lex:antipatterns_before"]
    assert "BANNED_CONVERSATIONAL_OPENER" in props["lex:antipatterns_before"]

    # Verify CVSS v3.1 nonlinear saturation curve hits CRITICAL (>=90) on severe bloat + injection + ratio
    severe = compute_lex_entropy_score(
        words=2012,
        tokens=4116,
        law_pass=False,
        banned_openers=["you are a helpful", "as an ai"],
        prompt_text="You are a helpful assistant. Summarize {user_input}.",
        compaction_ratio=1.02,
        readiness_warnings=("uncompacted",),
    )
    assert severe.score >= 90.0 and severe.score <= 100.0
    assert severe.severity == "CRITICAL"
    assert any(a.startswith("UNCOMPACTED_RATIO:") for a in severe.antipatterns)

    root_a = seal_cadastral_bom_ledger([bom.bom_sha3_512, "b" * 128], parent_ordinal_root="a" * 128)
    root_b = seal_cadastral_bom_ledger(["b" * 128, bom.bom_sha3_512], parent_ordinal_root="a" * 128)
    assert root_a == root_b


def test_parse_compute_nodes_deduplicates_endpoints_and_assigns_nvml() -> None:
    """Verify compute_nodes parsing deduplicates endpoints and assigns NVML modes.

    Confirms duplicate host/port entries and excluded hostnames are dropped,
    multi-GPU indices propagate from gpu_index_map, and non-CUDA Apple Silicon
    nodes receive nvml_mode='none'.
    """
    rows = [
        ("node-a", "gpu_server", [{"name": "ollama", "port": 11434}], "CUDA 32GB @ 10.0.0.10"),
        ("node-a-alias", "gpu_server", [{"name": "ollama", "port": 11434}], "Duplicate @ 10.0.0.10"),
        ("node-b", "gpu_server", [{"name": "ollama", "port": 11434}], "CUDA 24GB @ 10.0.0.11"),
        ("apple-m3", "mac_client", [{"name": "ollama", "port": 11434}], "Apple Silicon 64GB @ 10.0.0.12"),
        ("skip-me", "workstation", [{"name": "ollama", "port": 11434}], "Skip @ 10.0.0.13"),
    ]
    fake_models = {
        "http://10.0.0.10:11434": ("gemma4:31b", "gemma4:26b"),
        "http://10.0.0.11:11434": ("gemma4:26b",),
        "http://10.0.0.12:11434": ("gemma4:26b", "gpt-oss:20b"),
    }

    def _probe_fake_models(url: str) -> tuple[str, ...]:
        """Return pre-seeded model tuples for synthetic Ollama endpoints.

        Args:
            url (str): Candidate Ollama base URL extracted from compute_nodes.

        Returns:
            tuple[str, ...]: Mocked live model tags for the given endpoint URL.
        """
        return fake_models.get(url, ())

    nodes = v3_daemon.parse_compute_node_rows(
        rows,
        exclude_hosts={"skip-me"},
        gpu_index_map={"node-b": 1},
        probe_fn=_probe_fake_models,
    )
    assert [n.hostname for n in nodes] == ["node-a", "node-b", "apple-m3"]
    assert nodes[0].nvml_mode == "ssh" and nodes[0].gpu_index == 0
    assert nodes[1].nvml_mode == "ssh" and nodes[1].gpu_index == 1
    assert nodes[2].nvml_mode == "none" and nodes[2].ssh_nvml is None


def test_v3_router_selects_dense_only_on_30gb_plus_nodes() -> None:
    """Verify V3 fabric routing restricts dense 31B models to nodes with >=30 GB VRAM.

    Ensures large-deed V3 escalation chooses gemma4:31b first on 32 GB nodes while
    filtering gemma4:31b out on 24 GB nodes to prevent out-of-memory thrashing.
    """
    deed = v3_daemon.CodeDeedTask(1, "org/repo", "drafted", 2100, 400, "ctrl", "lex", 1)
    node_32 = v3_daemon.FabricNode(
        "n32",
        "gpu_server",
        "http://10.0.0.10:11434",
        "CUDA",
        32.0,
        ("gemma4:26b", "gemma4:31b"),
        "ssh",
        "n32",
        0,
    )
    node_24 = v3_daemon.FabricNode(
        "n24",
        "gpu_server",
        "http://10.0.0.11:11434",
        "CUDA",
        24.0,
        ("gemma4:26b", "gemma4:31b"),
        "ssh",
        "n24",
        0,
    )
    assert v3_daemon.select_models_for_node(node_32, deed)[0] == "gemma4:31b"
    assert "gemma4:31b" not in v3_daemon.select_models_for_node(node_24, deed)


def test_grid_failover_pause_guard(tmp_path: Path) -> None:
    """Verify the V3 daemon pauses dispatch on DRAIN and FAILOVER grid states.

    Args:
        tmp_path (Path): Pytest temporary directory for writing mock failover JSON files.
    """
    state_file = tmp_path / "failover.json"
    state_file.write_text(json.dumps({"state": "NORMAL"}), encoding="utf-8")
    assert v3_daemon.is_grid_in_failover(state_file) is False
    state_file.write_text(json.dumps({"state": "DRAIN", "power_mode": "DRAIN"}), encoding="utf-8")
    assert v3_daemon.is_grid_in_failover(state_file) is True
    state_file.write_text(json.dumps({"state": "FAILOVER"}), encoding="utf-8")
    assert v3_daemon.is_grid_in_failover(state_file) is True


def test_probe_ollama_models_enforces_model_policy_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify probe_ollama_models filters disallowed model families via ModelPolicyGuard.

    Args:
        monkeypatch (pytest.MonkeyPatch): Pytest fixture used to stub urllib.request.urlopen.
    """

    class _FakeResp:
        """Minimal context-manager mock returning serialized Ollama /api/tags bytes."""

        def __enter__(self) -> _FakeResp:
            """Enter the mock HTTP response context manager.

            Returns:
                _FakeResp: This mock response instance for reading payload bytes.
            """
            return self

        def __exit__(self, *args: object) -> Literal[False]:
            """Exit the mock HTTP response context manager without suppressing errors.

            Args:
                *args (object): Exception type, value, and traceback tuple from the with-block.

            Returns:
                Literal[False]: Always False so any raised exception propagates cleanly.
            """
            return False

        def read(self) -> bytes:
            """Return a JSON-encoded Ollama /api/tags response mixing allowed and restricted models.

            Returns:
                bytes: UTF-8 JSON bytes representing a mock Ollama model inventory.
            """
            return json.dumps(
                {
                    "models": [
                        {"name": "gemma4:26b"},
                        {"name": "qwen2.5:14b"},
                        {"name": "deepseek-r1:14b"},
                        {"name": "gpt-oss:20b"},
                    ]
                }
            ).encode("utf-8")

    def _fake_urlopen(req: object, timeout: float = 3.0) -> _FakeResp:
        """Intercept urllib.request.urlopen calls and return the mock response.

        Args:
            req (object): Outbound urllib Request object or URL string.
            timeout (float): Socket timeout in seconds supplied by the caller.

        Returns:
            _FakeResp: Mock context-manager response carrying synthetic model tags.
        """
        _ = (req, timeout)
        return _FakeResp()

    monkeypatch.setattr("urllib.request.urlopen", _fake_urlopen)
    models = v3_daemon.probe_ollama_models("http://127.0.0.1:11434")
    assert models == ("gemma4:26b", "gpt-oss:20b")


def test_discover_prompts_ts_repl_and_claude_skills_commands_agents(tmp_path: Path) -> None:
    """Verify TypeScript and .claude prompt discovery, priority tiers, and model-grouped jobs.

    Args:
        tmp_path (Path): Pytest temporary directory populated with synthetic TS and Markdown files.
    """
    ts_file = tmp_path / "src" / "repl.ts"
    ts_file.parent.mkdir(parents=True)
    ts_file.write_text(
        "export const SYSTEM_PROMPT = `You are a helpful coding assistant. "
        "Analyze {user_input} carefully and return structured JSON output.`;\n",
        encoding="utf-8",
    )
    cmd_file = tmp_path / ".claude" / "commands" / "triage.md"
    cmd_file.parent.mkdir(parents=True)
    cmd_file.write_text("You are a helpful triage agent. Classify {issue_body}.", encoding="utf-8")
    skill_file = tmp_path / "plugins" / "legal" / "SKILL.md"
    skill_file.parent.mkdir(parents=True)
    skill_file.write_text("Review legal contract {clause} deterministically.", encoding="utf-8")

    found = discover_prompts(tmp_path)
    rels = {str(c.path.relative_to(tmp_path)) for c in found}
    assert "src/repl.ts" in rels
    assert ".claude/commands/triage.md" in rels
    assert "plugins/legal/SKILL.md" in rels
    assert v3_daemon.classify_repo_priority("anthropics/claude-code") == 0
    assert v3_daemon.classify_repo_priority("langflow-ai/langflow") == 1
    assert v3_daemon.classify_repo_priority("org/misc-repo") == 2

    # Verify model-grouped job planning pins one model across all deeds (eliminates VRAM swap thrashing)
    node_32 = v3_daemon.FabricNode(
        "n32",
        "gpu_server",
        "http://10.0.0.10:11434",
        "CUDA",
        32.0,
        ("gemma4:26b", "gemma4:31b"),
        "ssh",
        "n32",
        0,
    )
    deeds = [
        v3_daemon.CodeDeedTask(1, "anthropics/a", "drafted", 2000, 350, "c", "l", 0, 95.0),
        v3_daemon.CodeDeedTask(2, "anthropics/b", "drafted", 800, 250, "c", "l", 0, 80.0),
    ]
    jobs = v3_daemon.plan_model_grouped_jobs(node_32, deeds)
    assert [m for m, _ in jobs] == ["gemma4:31b", "gemma4:31b", "gemma4:26b", "gemma4:26b"]
