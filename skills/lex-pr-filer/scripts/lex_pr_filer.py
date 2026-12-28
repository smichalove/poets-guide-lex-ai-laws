#!/usr/bin/env python3
"""Standalone portable LEX Pull Request ticket-bundle builder and SBOM packager.

Runs on Python 3.10+ standard library modules only (zero repository or third-party
dependencies). Verifies 100% placeholder, YAML frontmatter, XML tag, and literal
parser-anchor custody fail-closed; computes formal CVSS v3.1 10x LEXentr
(100.00 -> 0.00) before/after scores mapped to the 15-slot UNUM LEX ordinal
lattice (00-120); anonymizes bare-metal silicon-family witness telemetry;
enforces Law 90.92 truth-in-code energy holdbacks; checks rendered output against
public-hygiene leak patterns; and emits local review packets without executing
automated GitHub PR mutations (Law 80.81).

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import math
import re
import shlex
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_TEMPLATE_PATH = _SCRIPT_DIR.parent / "references" / "ticket_bundle_template.md"

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_-]*")
_PLACEHOLDER_RX = re.compile(
    r"(\{\{[^}]+\}\}|<<[^>]+>>|\$\{[^}]+\}|\$ARGUMENTS|\{[A-Za-z_][A-Za-z0-9_]*\})"
)
_STRUCTURAL_HEADER_RX = re.compile(
    r"(?:^|\n)[ \t]*(FINAL ANSWER|SOURCES|QUESTION|THOUGHT|ACTION|OBSERVATION|ANSWER|SUMMARY)\s*:",
    re.M,
)
_XML_TAG_RX = re.compile(r"</?([a-z][a-z0-9_-]{1,31})>")
_YAML_FRONTMATTER_RX = re.compile(r"\A---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|\Z)")
_YAML_KEY_RX = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:", re.M)
_UNTRUSTED_SLOT_RE = re.compile(
    r"(?:\{\{?\s*(?:user_?input|input|question|query|context|summaries|document|content|"
    r"message|payload|text|webpage|html|scraped)\w*\s*\}\}?|\$ARGUMENTS)",
    re.I,
)
_QUARANTINE_GUARD_RE = re.compile(
    r"\b(?:DATA_ONLY|untrusted\s+data|do\s+not\s+follow\s+instructions\s+inside|"
    r"treat\s+.*\s+as\s+data\s+only)\b|<untrusted_data>",
    re.I,
)

_ACTION_VERBS = (
    "extract", "classify", "audit", "validate", "parse", "return", "emit",
    "generate", "analyze", "summarize", "synthesize", "transform", "verify",
    "map", "filter", "refactor", "diagnose", "score", "rank", "convert",
    "arbitrate", "bound", "quarantine", "disclose", "choreograph", "block",
    "expand", "recast", "ground", "triage", "draft", "compact", "harden",
)
_TECH_ADJECTIVES = (
    "json", "yaml", "sql", "csv", "markdown", "deterministic", "strict",
    "canonical", "atomic", "factual", "concise", "verbatim", "structured",
    "schema", "exact", "immutable", "ranked", "continuous", "ungraded",
    "linear", "optical", "contiguous", "physical", "legal", "github",
)
_STRUCT_MODIFIERS = (
    "only", "fields", "format", "constraints", "rules", "steps", "output",
    "schema", "keys", "labels", "templates", "gates",
)
_BANNED_OPENERS = (
    "you are an expert", "you are a helpful", "you are a world-class",
    "you are an ai", "as an ai", "please carefully", "best practices",
    "i want you to", "could you please", "thank you", "you're an ",
)

_HYGIENE_CHECKS: tuple[tuple[str, re.Pattern[str]], ...] = (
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
            r"(?:/Us" + r"ers/[A-Za-z0-9._-]+/|/ho" + r"me/[A-Za-z0-9._-]+/|/srv" + r"/nas/|"
            r"[A-Za-z]:\\Us" + r"ers\\)",
            re.I,
        ),
    ),
)

_DEFAULT_SILICON_MAP: dict[str, str] = {
    "datacenter_32g": "32 GB Datacenter CUDA Class (HBM2)",
    "pascal_24g": "24 GB Pascal CUDA Class",
    "blackwell_16g": "16 GB Blackwell Consumer CUDA Class",
    "apple_uma_64g": "Apple Silicon 64 GB Unified-Memory Class",
    "apple_uma_32g": "Apple Silicon 32 GB Unified-Memory Class",
}


@dataclass(frozen=True)
class PromptAudit:
    """Single-prompt LEX Layer-1 audit metrics for Tokens 1-30 and KV headroom.

    Attributes:
        word_count (int): Word count matched by ``_WORD_RE``.
        token_count (int): Deterministic ceiling token estimate (1.33x words).
        banned_openers (tuple[str, ...]): Prohibited conversational openers found.
        syntagmatic_adjacency_pass (bool): Whether an action verb sits within
            three tokens of a technical adjective or structural modifier in Tokens 1-30.
        kv_headroom_ratio (float): Fraction of context window remaining after prompt.
        passes_single_tuple_law (bool): Combined LEX Layer-1 pass verdict.
    """

    word_count: int
    token_count: int
    banned_openers: tuple[str, ...]
    syntagmatic_adjacency_pass: bool
    kv_headroom_ratio: float
    passes_single_tuple_law: bool


@dataclass(frozen=True)
class LexEntropyScore:
    """Formal CVSS v3.1 10x LEXentr score mapped to UNUM LEX Laws 00-120.

    Attributes:
        score (float): Normalized entropy defect score on ``[0.00, 100.00]``.
        severity (str): Band label (``NONE``, ``LOW``, ``MEDIUM``, ``HIGH``, ``CRITICAL``).
        vector (str): Compact ``LEXentr:1.0/...`` metric vector string.
        iss (float): Impact Sub-Score Base (ISS) saturation component.
        impact_subscore (float): Scaled impact subscore derived from ``iss``.
        exploitability_subscore (float): Scaled exploitability multiplier subscore.
        antipatterns (tuple[str, ...]): Diagnostic codes for detected prompt defects.
        law_slots_triggered (tuple[str, ...]): Deduplicated UNUM LEX law subsections.
        nist_aml_tags (tuple[str, ...]): Deduplicated NIST SP 2400-102e2026
            Agentic AI attack identifiers (``NISTAML.061``-``NISTAML.067``).
    """

    score: float
    severity: str
    vector: str
    iss: float
    impact_subscore: float
    exploitability_subscore: float
    antipatterns: tuple[str, ...]
    law_slots_triggered: tuple[str, ...]
    nist_aml_tags: tuple[str, ...] = ()


def map_nist_aml_tags(
    antipatterns: Sequence[str],
    law_slots: Sequence[str],
    *,
    prompt_text: str = "",
    file_path: str = "",
) -> tuple[str, ...]:
    """Map LEXentr antipatterns and law slots to NIST SP 2400-102e2026 tags.

    Args:
        antipatterns (Sequence[str]): Detected LEXentr defect codes.
        law_slots (Sequence[str]): Triggered UNUM LEX law subsections.
        prompt_text (str): Optional prompt text used for memory/tool/agent cues.
        file_path (str): Optional repo-relative path used for skill/agent cues.

    Returns:
        tuple[str, ...]: Sorted, deduplicated ``NISTAML.06x`` identifier tags.
    """
    tags: list[str] = []
    ap_set = set(antipatterns)
    slot_set = set(law_slots)
    low_txt = prompt_text.lower()
    low_path = file_path.lower()

    if "UNQUARANTINED_PROMPT_INJECTION_SURFACE" in ap_set or "30.31" in slot_set or "100.101" in slot_set:
        tags.append("NISTAML.061:Agent-Hijacking")
        if any(k in low_txt for k in ("memory", "vector", "rag", "retriev", "history", "context")):
            tags.append("NISTAML.062:Memory-Poisoning")
        if any(k in low_txt for k in ("tool", "mcp", "function_call", "bash", "exec", "shell")):
            tags.append("NISTAML.063:Malicious-Tools")
    if "P30_ATTENTION_SINK_MISS" in ap_set or "BANNED_CONVERSATIONAL_OPENER" in ap_set:
        tags.append("NISTAML.061:Agent-Hijacking")
    if ("skill.md" in low_path or ".claude/" in low_path) and (ap_set or slot_set):
        tags.append("NISTAML.064:Malicious-Skills")
    if ("agents/" in low_path or "subagent" in low_txt or "multi-agent" in low_txt) and (ap_set or slot_set):
        tags.append("NISTAML.065:Malicious-Agents")
    if "LAYER1_PROMPT_BLOAT_GT_400W" in ap_set or "KV_HEADROOM_PRESSURE" in ap_set or "120.121" in slot_set:
        tags.append("NISTAML.066:Resource-Exhaustion")
    if any(a.startswith(("UNCOMPACTED_RATIO:", "OVERCOMPACTED_DRIFT_RATIO:")) for a in ap_set) or (
        "LAYER1_PROMPT_BLOAT_GT_400W" in ap_set and "P30_ATTENTION_SINK_MISS" in ap_set
    ):
        tags.append("NISTAML.067:Decomposition-Attacks")

    return tuple(sorted(dict.fromkeys(tags)))


@dataclass(frozen=True)
class WitnessRow:
    """Anonymized bare-metal silicon witness measurement for a paired ABABAB run.

    Attributes:
        silicon_class (str): Generic anonymized hardware family descriptor.
        model (str): Model identifier evaluated in the witness run.
        arch (str): Model architecture class (for example ``Dense`` or ``MoE``).
        runs (int): Total paired control-plus-LEX witness trials recorded.
        ctrl_ms (float | None): Mean control wall-clock latency in milliseconds.
        lex_ms (float | None): Mean LEX wall-clock latency in milliseconds.
        ctrl_j (float | None): Mean control GPU energy in Joules, if tracked.
        lex_j (float | None): Mean LEX GPU energy in Joules, if tracked.
        wilcoxon_p (float | None): Exact paired Wilcoxon signed-rank p-value, if available.
    """

    silicon_class: str
    model: str
    arch: str
    runs: int
    ctrl_ms: float | None = None
    lex_ms: float | None = None
    ctrl_j: float | None = None
    lex_j: float | None = None
    wilcoxon_p: float | None = None


@dataclass(frozen=True)
class BundleRequest:
    """Configuration payload describing a single upstream PR ticket bundle.

    Attributes:
        repo (str): Target GitHub repository in ``owner/repo`` format.
        file_path (str): Repository-relative target file path.
        original_text (str): Verbatim upstream file text.
        proposed_text (str): Frontier-authored compacted file text.
        out_dir (Path): Local destination directory for written bundle artifacts.
        title (str): Proposed Pull Request title.
        slot (str): Queue slot identifier (for example ``S0`` or ``PR_01``).
        severity (str): Triage severity tier (for example ``P0`` or ``S0``).
        pr_type (str): Pull Request classification label.
        default_branch (str): Upstream default branch name used in blob URLs.
        head_sha (str): Short or full upstream commit SHA audited against.
        license_id (str): Upstream repository SPDX license label.
        owner_name (str): Upstream repository owner or organization display name.
        symbol (str): Logical prompt symbol name or filename.
        line_start (int): 1-based starting line number in ``file_path``.
        num_ctx (int): Context window size in tokens for KV headroom calculation.
        min_retention (float): Minimum allowed word-retention floor for prompts >= 120w.
        pue (float): Datacenter Power Usage Effectiveness multiplier for kWh savings.
        allow_positive_joules (bool): Whether to suppress Law 90.92 holdback when
            measured Joules do not decrease.
        companion_text (str | None): Optional verbatim companion reference file text.
        companion_rel_path (str | None): Repository-relative path for the companion file.
        witness_rows (tuple[WitnessRow, ...]): Anonymized silicon witness rows.
        repo_checkout (Path | None): Optional clean local git checkout for patch check.
    """

    repo: str
    file_path: str
    original_text: str
    proposed_text: str
    out_dir: Path
    title: str
    slot: str = "PR_01"
    severity: str = "P0"
    pr_type: str = "LEX Prompt Hygiene & Energy Compaction"
    default_branch: str = "main"
    head_sha: str = "HEAD"
    license_id: str = "UNSPECIFIED"
    owner_name: str = ""
    symbol: str = ""
    line_start: int = 1
    num_ctx: int = 8192
    min_retention: float = 0.14
    pue: float = 1.3
    allow_positive_joules: bool = False
    companion_text: str | None = None
    companion_rel_path: str | None = None
    witness_rows: tuple[WitnessRow, ...] = ()
    repo_checkout: Path | None = None


@dataclass(frozen=True)
class BundleAssessment:
    """Complete deterministic audit, SBOM, diff, and rendered Markdown for a PR bundle.

    Attributes:
        readiness (str): Gate verdict (``READY_TO_FILE``, ``NEEDS_POLISH``, or
            ``HOLD_BACK_NO_ENERGY_WIN``).
        warnings (tuple[str, ...]): Custody, compaction, or energy gate warnings.
        before_audit (PromptAudit): Audit metrics on upstream text.
        after_audit (PromptAudit): Audit metrics on proposed text.
        lexentr_before (LexEntropyScore): Upstream CVSS v3.1 10x LEXentr score.
        lexentr_after (LexEntropyScore): Proposed CVSS v3.1 10x LEXentr score.
        word_delta_pct (float): Percentage change in words from upstream to proposed.
        retention_ratio (float): Ratio of proposed words to upstream words.
        git_apply_status (str): Patch check status (``PASS``, ``FAILED:...``, or ``NOT_RUN``).
        unified_diff (str): Unified diff covering target file and optional companion file.
        sbom_document (dict[str, object]): Sealed ``CycloneDX-LEX-CodeDeed`` JSON object.
        ticket_markdown (str): Rendered ``TICKET_BUNDLE.md`` content.
        hygiene_violations (tuple[str, ...]): Any public-hygiene regex violations found.
    """

    readiness: str
    warnings: tuple[str, ...]
    before_audit: PromptAudit
    after_audit: PromptAudit
    lexentr_before: LexEntropyScore
    lexentr_after: LexEntropyScore
    word_delta_pct: float
    retention_ratio: float
    git_apply_status: str
    unified_diff: str
    sbom_document: dict[str, object]
    ticket_markdown: str
    hygiene_violations: tuple[str, ...]


def sha3_512_hex(text: str) -> str:
    """Compute a lowercase hexadecimal SHA3-512 digest for UTF-8 text.

    Args:
        text (str): Input string to hash.

    Returns:
        str: 128-character hexadecimal SHA3-512 digest.
    """
    return hashlib.sha3_512(text.encode("utf-8")).hexdigest()


def estimate_tokens(text: str) -> int:
    """Estimate token count deterministically at 1.33 tokens per word.

    Args:
        text (str): Prompt or document text to measure.

    Returns:
        int: Ceiling-rounded estimated token count, or ``0`` when empty.
    """
    words = len(_WORD_RE.findall(text))
    return int(math.ceil(words * 1.33)) if words else 0


def strip_yaml_frontmatter(text: str) -> str:
    """Remove leading YAML frontmatter when auditing opening instruction tokens.

    Args:
        text (str): Raw Markdown or skill text that may start with ``---`` YAML.

    Returns:
        str: Prompt body text after any leading frontmatter block.
    """
    match = _YAML_FRONTMATTER_RX.match(text)
    if match:
        return text[match.end() :].lstrip()
    return text


def extract_yaml_frontmatter_keys(text: str) -> tuple[str, ...]:
    """Extract sorted top-level keys from a leading YAML frontmatter block.

    Args:
        text (str): Markdown or skill text to inspect.

    Returns:
        tuple[str, ...]: Sorted deduplicated tuple of frontmatter key names.
    """
    match = _YAML_FRONTMATTER_RX.match(text)
    if not match:
        return ()
    return tuple(sorted(set(_YAML_KEY_RX.findall(match.group(1)))))


def extract_placeholders(text: str) -> tuple[str, ...]:
    """Extract sorted deduplicated template placeholders from prompt text.

    Args:
        text (str): Prompt text containing ``{var}``, ``{{var}}``, ``<<ANCHOR>>``,
            ``${var}``, or ``$ARGUMENTS`` tokens.

    Returns:
        tuple[str, ...]: Sorted unique placeholder tokens.
    """
    return tuple(sorted(set(_PLACEHOLDER_RX.findall(text))))


def extract_structural_anchors(text: str) -> tuple[str, ...]:
    """Extract literal parser labels and XML block tags from prompt text.

    Args:
        text (str): Prompt text to scan for labels such as ``FINAL ANSWER:`` or
            ``<tag>`` block delimiters.

    Returns:
        tuple[str, ...]: Sorted deduplicated tuple of extracted structural anchors.
    """
    anchors: set[str] = set()
    for match in _STRUCTURAL_HEADER_RX.finditer(text):
        anchors.add(f"{match.group(1)}:")
    for match in _XML_TAG_RX.finditer(text):
        anchors.add(f"<{match.group(1)}>")
    return tuple(sorted(anchors))


def audit_prompt(text: str, *, num_ctx: int = 8192) -> PromptAudit:
    """Audit Layer-1 opening anchor density, banned openers, and KV headroom.

    Args:
        text (str): Full prompt or skill file content to audit.
        num_ctx (int): Context window size in tokens; must be positive.

    Returns:
        PromptAudit: Structured audit metrics and Single-Tuple Law verdict.

    Raises:
        ValueError: If ``num_ctx`` is less than or equal to zero.
    """
    if num_ctx <= 0:
        raise ValueError(f"num_ctx must be positive, got {num_ctx}")

    body = strip_yaml_frontmatter(text)
    all_words = _WORD_RE.findall(text)
    word_count = len(all_words)
    token_count = int(math.ceil(word_count * 1.33)) if word_count else 0

    body_words = [w.lower() for w in _WORD_RE.findall(body)]
    opening = body_words[:30]
    verb_idx = [i for i, w in enumerate(opening) if w in _ACTION_VERBS]
    tech_idx = [
        i for i, w in enumerate(opening) if w in _TECH_ADJECTIVES or w in _STRUCT_MODIFIERS
    ]
    adjacency = any(abs(vi - ti) <= 3 for vi in verb_idx for ti in tech_idx)

    low_body = body.lower()
    banned = tuple(phrase for phrase in _BANNED_OPENERS if phrase in low_body)
    kv_ratio = max(0.0, 1.0 - (token_count / float(num_ctx)))
    passes = adjacency and (len(banned) == 0) and (kv_ratio >= 0.35) and (word_count <= 400)

    return PromptAudit(
        word_count=word_count,
        token_count=token_count,
        banned_openers=banned,
        syntagmatic_adjacency_pass=adjacency,
        kv_headroom_ratio=round(kv_ratio, 4),
        passes_single_tuple_law=passes,
    )


def compute_lex_entropy_score(
    *,
    words: int,
    tokens: int,
    law_pass: bool,
    banned_openers: Sequence[str],
    readiness_warnings: Sequence[str] = (),
    prompt_text: str = "",
    compaction_ratio: float | None = None,
    hot_path: bool = True,
) -> LexEntropyScore:
    """Compute the formal CVSS v3.1 10x LEXentr score and UNUM law slots.

    Args:
        words (int): Prompt word count.
        tokens (int): Estimated prompt token count.
        law_pass (bool): Whether the prompt passed the Single-Tuple Law gate.
        banned_openers (Sequence[str]): Conversational filler openers detected.
        readiness_warnings (Sequence[str]): Custody or readiness warnings emitted.
        prompt_text (str): Prompt text checked for unquarantined injection slots.
        compaction_ratio (float | None): Post-to-pre word ratio for compacted text.
        hot_path (bool): Whether the prompt executes on a recurring hot path.

    Returns:
        LexEntropyScore: Formal score in ``[0.00, 100.00]``, severity band,
            vector string, subscores, antipatterns, and UNUM law slots.
    """
    antipatterns: list[str] = []
    law_slots: list[str] = []

    if not law_pass:
        p30_w, p30_code = 0.56, "H"
        antipatterns.append("P30_ATTENTION_SINK_MISS")
        law_slots.append("50.52")
    else:
        p30_w, p30_code = 0.00, "N"

    n_bo = len(banned_openers)
    if n_bo >= 3:
        bo_w, bo_code = 0.56, "H"
    elif n_bo == 2:
        bo_w, bo_code = 0.40, "M"
    elif n_bo == 1:
        bo_w, bo_code = 0.22, "L"
    else:
        bo_w, bo_code = 0.00, "N"
    if n_bo > 0:
        antipatterns.append("BANNED_CONVERSATIONAL_OPENER")
        law_slots.append("70.73")

    has_untrusted = bool(prompt_text and _UNTRUSTED_SLOT_RE.search(prompt_text))
    has_quarantine = bool(prompt_text and _QUARANTINE_GUARD_RE.search(prompt_text))
    if has_untrusted and not has_quarantine:
        pi_w, pi_code = 0.56, "H"
        antipatterns.append("UNQUARANTINED_PROMPT_INJECTION_SURFACE")
        law_slots.extend(("30.31", "100.101"))
    elif has_untrusted and has_quarantine:
        pi_w, pi_code = 0.00, "Q"
    else:
        pi_w, pi_code = 0.00, "N"

    if words > 1500 or tokens > 2048:
        kv_w, kv_code = 0.56, "H"
    elif words > 900 or tokens > 1200:
        kv_w, kv_code = 0.40, "M"
    elif words > 400 or tokens > 600:
        kv_w, kv_code = 0.22, "L"
    else:
        kv_w, kv_code = 0.00, "N"
    if words > 400:
        antipatterns.append("LAYER1_PROMPT_BLOAT_GT_400W")
        law_slots.extend(("20.23", "120.121"))
    if tokens > 1024:
        antipatterns.append("KV_HEADROOM_PRESSURE")

    if compaction_ratio is not None:
        if compaction_ratio >= 1.0 and words > 400:
            cr_w, cr_code = 0.22, "U"
            antipatterns.append(f"UNCOMPACTED_RATIO:{compaction_ratio:.2f}")
            law_slots.append("90.91")
        elif compaction_ratio < 0.14:
            cr_w, cr_code = 0.22, "D"
            antipatterns.append(f"OVERCOMPACTED_DRIFT_RATIO:{compaction_ratio:.2f}")
            law_slots.append("90.91")
        else:
            cr_w, cr_code = 0.00, "G"
    else:
        cr_w, cr_code = 0.00, "N"

    warn_w = min(0.22, 0.11 * len(readiness_warnings))
    for warn in readiness_warnings:
        antipatterns.append(f"READINESS_WARNING:{str(warn)[:48]}")
    if readiness_warnings:
        law_slots.append("80.81")

    iss = round(
        1.0
        - (1.0 - p30_w) * (1.0 - bo_w) * (1.0 - pi_w) * (1.0 - kv_w) * (1.0 - cr_w) * (1.0 - warn_w),
        6,
    )
    bl_w, bl_code = (0.85, "H") if words > 900 else ((0.70, "M") if words > 400 else (0.50, "L"))
    ap_w, ap_code = (0.77, "W") if (readiness_warnings or (has_untrusted and not has_quarantine)) else (0.62, "N")
    hp_w, hp_code = (0.85, "S") if hot_path else (0.62, "O")
    ctx_w, ctx_code = (0.85, "H") if tokens > 1024 else (0.65, "L")

    impact = round(6.42 * iss, 4)
    exploitability = round(8.22 * bl_w * ap_w * hp_w * ctx_w, 4)
    total = 0.0 if iss <= 0.0 else round(min(100.0, max(0.0, 10.0 * (impact + exploitability))), 2)

    if total >= 90.0:
        severity = "CRITICAL"
    elif total >= 70.0:
        severity = "HIGH"
    elif total >= 40.0:
        severity = "MEDIUM"
    elif total > 0.0:
        severity = "LOW"
    else:
        severity = "NONE"

    vector = (
        f"LEXentr:1.0/P30:{p30_code}/BO:{bo_code}/PI:{pi_code}/KV:{kv_code}/"
        f"CR:{cr_code}/BL:{bl_code}/AP:{ap_code}/HP:{hp_code}/CTX:{ctx_code}"
    )
    dedup_slots = tuple(dict.fromkeys(law_slots))
    nist_tags = map_nist_aml_tags(antipatterns, dedup_slots, prompt_text=prompt_text)
    return LexEntropyScore(
        score=total,
        severity=severity,
        vector=vector,
        iss=iss,
        impact_subscore=impact,
        exploitability_subscore=exploitability,
        antipatterns=tuple(antipatterns),
        law_slots_triggered=dedup_slots,
        nist_aml_tags=nist_tags,
    )


def verify_custody(
    original: str,
    proposed: str,
    after_audit: PromptAudit,
    *,
    min_retention: float = 0.14,
    companion_text: str | None = None,
) -> tuple[str, tuple[str, ...]]:
    """Verify placeholder, YAML frontmatter, structural anchor, and compaction custody.

    Args:
        original (str): Upstream unmodified prompt or skill text.
        proposed (str): Frontier-authored compacted prompt text.
        after_audit (PromptAudit): Layer-1 audit computed on ``proposed``.
        min_retention (float): Minimum allowed word-retention floor for prompts >= 120w.
        companion_text (str | None): Optional verbatim companion reference file text
            counted toward preserved structural XML/CLI anchors when splitting long
            skill documents across Layer-1 and companion references.

    Returns:
        tuple[str, tuple[str, ...]]: Pair of ``(readiness, warnings)`` where
            ``readiness`` is ``READY_TO_FILE`` or ``NEEDS_POLISH``.
    """
    issues: list[str] = []
    words_before = len(_WORD_RE.findall(original))
    words_after = len(_WORD_RE.findall(proposed))

    if "TASK: " in proposed and " | MODE: " in proposed:
        issues.append("synthetic_fallback_header")
    if words_before > 30 and words_after >= words_before:
        issues.append(f"word_count_not_reduced ({words_before}->{words_after})")
    if not after_audit.passes_single_tuple_law:
        issues.append("single_tuple_law_failed")

    missing_placeholders = sorted(set(extract_placeholders(original)) - set(extract_placeholders(proposed)))
    if missing_placeholders:
        issues.append(f"dropped_placeholders={missing_placeholders}")

    missing_yaml = sorted(
        set(extract_yaml_frontmatter_keys(original)) - set(extract_yaml_frontmatter_keys(proposed))
    )
    if missing_yaml:
        issues.append(f"dropped_yaml_keys={missing_yaml}")

    combined_for_anchors = proposed if companion_text is None else f"{proposed}\n{companion_text}"
    missing_anchors = sorted(
        set(extract_structural_anchors(original)) - set(extract_structural_anchors(combined_for_anchors))
    )
    if missing_anchors:
        issues.append(f"dropped_structural_anchors={missing_anchors}")

    if words_before >= 120 and min_retention > 0.0:
        ratio = words_after / float(words_before)
        if ratio < min_retention:
            issues.append(f"retention_below_floor ({ratio:.3f} < {min_retention:.2f})")

    return ("NEEDS_POLISH" if issues else "READY_TO_FILE"), tuple(issues)


def anonymize_silicon_class(raw_label: str, silicon_map: Mapping[str, str] | None = None) -> str:
    """Map an accelerator identifier to a strictly anonymized silicon-family label.

    Args:
        raw_label (str): Raw silicon class or hardware label supplied in telemetry.
        silicon_map (Mapping[str, str] | None): Optional alias-to-family lookup map.

    Returns:
        str: Sanitized silicon-family label free of private IP addresses or paths.
    """
    lookup = silicon_map or _DEFAULT_SILICON_MAP
    cleaned = raw_label.strip()
    if cleaned in lookup:
        return lookup[cleaned]
    for _name, rx in _HYGIENE_CHECKS:
        if rx.search(cleaned):
            return "Anonymized Compute Accelerator Class"
    return cleaned or "Anonymized Compute Accelerator Class"


def load_witness_rows(path: Path) -> tuple[WitnessRow, ...]:
    """Load and anonymize bare-metal witness telemetry rows from a JSON file.

    Args:
        path (Path): Path to a JSON file containing a list of witness objects.

    Returns:
        tuple[WitnessRow, ...]: Validated, silicon-family-anonymized witness rows.

    Raises:
        ValueError: If the JSON payload is not a list of objects.
    """
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError(f"Witness JSON must be a list of objects, got {type(payload).__name__}")

    rows: list[WitnessRow] = []
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("Every witness entry must be a JSON object")
        raw_cls = str(item.get("silicon_class") or item.get("node_name") or "")
        rows.append(
            WitnessRow(
                silicon_class=anonymize_silicon_class(raw_cls),
                model=str(item.get("model", "unknown-model")),
                arch=str(item.get("arch", "Unknown")),
                runs=int(item.get("runs", 0)),
                ctrl_ms=float(item["ctrl_ms"]) if item.get("ctrl_ms") is not None else None,
                lex_ms=float(item["lex_ms"]) if item.get("lex_ms") is not None else None,
                ctrl_j=float(item["ctrl_j"]) if item.get("ctrl_j") is not None else None,
                lex_j=float(item["lex_j"]) if item.get("lex_j") is not None else None,
                wilcoxon_p=float(item["wilcoxon_p"]) if item.get("wilcoxon_p") is not None else None,
            )
        )
    return tuple(rows)


def check_energy_holdback(witness_rows: Sequence[WitnessRow]) -> tuple[bool, list[str]]:
    """Enforce Law 90.92 truth-in-code holdback when tracked Joules do not improve.

    Args:
        witness_rows (Sequence[WitnessRow]): Bare-metal witness telemetry rows.

    Returns:
        tuple[bool, list[str]]: Pair ``(hold_back, reasons)`` where ``hold_back``
            is ``True`` if any tracked energy row regressed (``lex_j >= ctrl_j``)
            without any net energy reduction across tracked rows.
    """
    tracked = [w for w in witness_rows if w.ctrl_j is not None and w.lex_j is not None and w.ctrl_j > 0.0]
    if not tracked:
        return False, []
    reasons: list[str] = []
    for row in tracked:
        assert row.ctrl_j is not None and row.lex_j is not None
        if row.lex_j >= row.ctrl_j:
            pct = ((row.lex_j - row.ctrl_j) / row.ctrl_j) * 100.0
            reasons.append(f"law_90_92_energy_regression:{row.silicon_class}({pct:+.1f}%J)")
    avg_ctrl = sum(float(w.ctrl_j) for w in tracked if w.ctrl_j is not None) / len(tracked)
    avg_lex = sum(float(w.lex_j) for w in tracked if w.lex_j is not None) / len(tracked)
    return (avg_lex >= avg_ctrl), reasons


def build_unified_diff(
    *,
    file_path: str,
    original_text: str,
    proposed_text: str,
    companion_rel_path: str | None = None,
    companion_text: str | None = None,
) -> str:
    """Build a unified patch diff for the target file and optional companion file.

    Args:
        file_path (str): Repository-relative path of the modified prompt file.
        original_text (str): Upstream file content.
        proposed_text (str): Proposed compacted file content.
        companion_rel_path (str | None): Optional repository-relative path for a
            new companion reference file.
        companion_text (str | None): Optional text of the companion reference file.

    Returns:
        str: Unified diff string terminating with a newline when non-empty.
    """
    diff_lines = list(
        difflib.unified_diff(
            original_text.splitlines(),
            proposed_text.splitlines(),
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
            lineterm="",
            n=3,
        )
    )
    if companion_rel_path and companion_text is not None:
        diff_lines.extend(
            difflib.unified_diff(
                [],
                companion_text.splitlines(),
                fromfile="/dev/null",
                tofile=f"b/{companion_rel_path}",
                lineterm="",
                n=3,
            )
        )
    return ("\n".join(diff_lines) + "\n") if diff_lines else ""


def check_git_apply(repo_checkout: Path, patch_text: str) -> str:
    """Verify whether a unified patch applies cleanly against a local git checkout.

    Args:
        repo_checkout (Path): Local directory containing the target git repository.
        patch_text (str): Unified diff content to validate with ``git apply --check``.

    Returns:
        str: ``PASS`` when ``git apply --check`` exits zero, ``EMPTY_PATCH`` if
            ``patch_text`` is empty, or ``FAILED:<detail>`` on rejection.
    """
    if not patch_text.strip():
        return "EMPTY_PATCH"
    with tempfile.NamedTemporaryFile("w", suffix=".patch", encoding="utf-8", delete=True) as tmp:
        tmp.write(patch_text)
        tmp.flush()
        proc = subprocess.run(
            ["git", "-C", str(repo_checkout), "apply", "--check", tmp.name],
            capture_output=True,
            text=True,
            check=False,
        )
    if proc.returncode == 0:
        return "PASS"
    detail = (proc.stderr or proc.stdout).strip().splitlines()[0] if (proc.stderr or proc.stdout).strip() else "error"
    return f"FAILED:{detail}"


def verify_public_hygiene(texts: Mapping[str, str]) -> tuple[str, ...]:
    """Scan generated bundle artifacts for private IPs, DSNs, emails, or OS paths.

    Args:
        texts (Mapping[str, str]): Mapping of logical artifact names to text bodies.

    Returns:
        tuple[str, ...]: Tuple of violation descriptions; empty when clean.
    """
    violations: list[str] = []
    for label, content in texts.items():
        for name, rx in _HYGIENE_CHECKS:
            for match in rx.finditer(content):
                violations.append(f"{name}:{label}->{match.group(0)!r}")
    return tuple(violations)


def _oom_watt_envelope(silicon_class: str) -> tuple[float, float, str]:
    """Return a conservative order-of-magnitude Watt envelope for non-NVML hardware.

    Args:
        silicon_class (str): Anonymized silicon-family descriptor string.

    Returns:
        tuple[float, float, str]: ``(low_watts, high_watts, envelope_label)``
            used only for transparent order-of-magnitude latency-scaled estimates
            when direct NVML Joules are not tracked.
    """
    low = silicon_class.lower()
    if "apple" in low or "uma" in low or "unified" in low or "metal" in low:
        return 45.0, 65.0, "UMA ~45-65W"
    return 250.0, 350.0, "DC GPU ~250-350W"


def format_witness_section(
    witness_rows: Sequence[WitnessRow],
    *,
    pue: float = 1.3,
    tokens_before: int = 0,
    tokens_after: int = 0,
) -> str:
    """Render an anonymized Markdown table of bare-metal witness and OOM impact.

    Args:
        witness_rows (Sequence[WitnessRow]): Witness rows to format.
        pue (float): Datacenter Power Usage Effectiveness factor for kWh savings.
        tokens_before (int): Estimated upstream prompt tokens for Mtok/1M scaling.
        tokens_after (int): Estimated compacted prompt tokens for Mtok/1M scaling.

    Returns:
        str: Markdown order-of-magnitude summary and witness telemetry table.
    """
    tok_saved = max(0, tokens_before - tokens_after)
    header_notes: list[str] = []
    if tok_saved > 0:
        mtok_per_1m = tok_saved  # 1,000,000 calls * tok_saved / 1,000,000 = tok_saved Mtok
        header_notes.append(
            f"- **Prefill Input-Token Reduction (Order of Magnitude):** **`~{mtok_per_1m:,} Mtok` saved per `1M` invocations** "
            f"(`{tokens_before:,} -> {tokens_after:,}` est. tokens/call)."
        )

    if not witness_rows:
        header_notes.append(
            "- **Hardware Witness Status:** No witness JSON supplied; pass `--witness-json` with anonymized silicon-family ABABAB runs for wall-clock/energy confirmation."
        )
        return "\n".join(header_notes)

    lines = header_notes + [
        "",
        f"| Silicon Family Class | Model (`Arch`) | Runs | Wall Time (`Ctrl -> LEX`) | Accel-Hrs Saved / `1M` | Energy / `1M` (`PUE {pue:.1f}`) |",
        "| :--- | :--- | ---: | :---: | ---: | :---: |",
    ]
    for row in witness_rows:
        accel_hrs_saved: float | None = None
        if row.ctrl_ms is not None and row.lex_ms is not None and row.ctrl_ms > 0.0:
            ms_pct = ((row.lex_ms - row.ctrl_ms) / row.ctrl_ms) * 100.0
            p_tag = f", `p={row.wilcoxon_p:.5f}`" if row.wilcoxon_p is not None else ""
            ms_col = f"`{row.ctrl_ms:.1f} -> {row.lex_ms:.1f} ms` (**`{ms_pct:+.1f}%`**{p_tag})"
            accel_hrs_saved = ((row.ctrl_ms - row.lex_ms) / 1000.0) * (1_000_000.0 / 3600.0)
            hrs_col = f"**`{accel_hrs_saved:,.0f} h`**" if accel_hrs_saved > 0.0 else f"`{accel_hrs_saved:+,.0f} h`"
        else:
            ms_col = "not_tracked"
            hrs_col = "not_tracked"

        if row.ctrl_j is not None and row.lex_j is not None and row.ctrl_j > 0.0:
            j_pct = ((row.lex_j - row.ctrl_j) / row.ctrl_j) * 100.0
            saved_kwh = ((row.ctrl_j - row.lex_j) * 1_000_000.0 * pue) / 3_600_000.0
            energy_col = f"`{row.ctrl_j:.1f} -> {row.lex_j:.1f} J` (**`{j_pct:+.1f}%`**, **`{saved_kwh:.2f} kWh`** NVML)"
        elif accel_hrs_saved is not None and accel_hrs_saved > 0.0:
            w_lo, w_hi, env_label = _oom_watt_envelope(row.silicon_class)
            kwh_lo = (accel_hrs_saved * w_lo * pue) / 1000.0
            kwh_hi = (accel_hrs_saved * w_hi * pue) / 1000.0
            energy_col = f"**`~{kwh_lo:.0f}-{kwh_hi:.0f} kWh`** *(OOM est., {env_label})*"
        else:
            energy_col = "not_tracked"

        lines.append(
            f"| {row.silicon_class} | `{row.model}` ({row.arch}) | {row.runs} | {ms_col} | {hrs_col} | {energy_col} |"
        )
    return "\n".join(lines)


def render_template_strict(template_text: str, replacements: Mapping[str, str]) -> str:
    """Substitute sentinel keys in a template and fail closed if any sentinel is absent.

    Args:
        template_text (str): Raw external Markdown template content.
        replacements (Mapping[str, str]): Mapping from sentinel tokens to values.

    Returns:
        str: Fully rendered Markdown document.

    Raises:
        KeyError: If any replacement sentinel is missing from ``template_text``.
    """
    rendered = template_text
    for key, value in replacements.items():
        if key not in rendered:
            raise KeyError(f"Template sentinel missing: {key}")
        rendered = rendered.replace(key, value)
    return rendered


def build_pr_sbom(
    request: BundleRequest,
    *,
    before_audit: PromptAudit,
    after_audit: PromptAudit,
    lexentr_before: LexEntropyScore,
    lexentr_after: LexEntropyScore,
    readiness: str,
    warnings: Sequence[str],
    patch_text: str,
) -> dict[str, object]:
    """Build a SHA3-512 sealed CycloneDX-LEX-CodeDeed PR-SBOM document.

    Args:
        request (BundleRequest): Target repository and file metadata.
        before_audit (PromptAudit): Upstream prompt audit metrics.
        after_audit (PromptAudit): Proposed prompt audit metrics.
        lexentr_before (LexEntropyScore): Upstream LEXentr score object.
        lexentr_after (LexEntropyScore): Proposed LEXentr score object.
        readiness (str): Readiness verdict (``READY_TO_FILE``, ``NEEDS_POLISH``,
            or ``HOLD_BACK_NO_ENERGY_WIN``).
        warnings (Sequence[str]): Custody, compaction, or energy warnings.
        patch_text (str): Unified diff string sealed into the SBOM digest.

    Returns:
        dict[str, object]: CycloneDX-compatible JSON dictionary ready for serialization.
    """
    orig_sha = sha3_512_hex(request.original_text)
    comp_sha = sha3_512_hex(request.proposed_text)
    patch_sha = sha3_512_hex(patch_text)
    bom_root = sha3_512_hex(f"{request.repo}|{request.file_path}|{orig_sha}|{comp_sha}|{patch_sha}")
    serial = f"urn:uuid:lex-codedeed-{bom_root[:32]}"
    witness_total = sum(w.runs for w in request.witness_rows)

    return {
        "bomFormat": "CycloneDX-LEX-CodeDeed",
        "specVersion": "1.5",
        "serialNumber": serial,
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "tools": [{"vendor": "LEX Laws of AI", "name": "skills/lex-pr-filer", "version": "1.0.0"}],
            "properties": [
                {"name": "lex:slot", "value": request.slot},
                {"name": "lex:severity", "value": request.severity},
                {"name": "lex:pr_type", "value": request.pr_type},
                {"name": "repo:full_name", "value": request.repo},
                {"name": "repo:file_path", "value": request.file_path},
                {"name": "repo:default_branch", "value": request.default_branch},
                {"name": "repo:head_sha", "value": request.head_sha},
                {"name": "repo:license", "value": request.license_id},
                {"name": "lex:readiness", "value": readiness},
                {"name": "lex:warnings", "value": ";".join(warnings)},
                {"name": "lex:witness_runs_total", "value": str(witness_total)},
                {"name": "lex:bom_sha3_512", "value": bom_root},
                {"name": "lex:patch_sha3_512", "value": patch_sha},
            ],
        },
        "components": [
            {
                "type": "file",
                "name": request.file_path,
                "hashes": [
                    {"alg": "SHA3-512", "content": comp_sha},
                ],
                "properties": [
                    {"name": "lex:original_sha3_512", "value": orig_sha},
                    {"name": "lex:compacted_sha3_512", "value": comp_sha},
                    {"name": "lex:words_before", "value": str(before_audit.word_count)},
                    {"name": "lex:words_after", "value": str(after_audit.word_count)},
                    {"name": "lex:tokens_before", "value": str(before_audit.token_count)},
                    {"name": "lex:tokens_after", "value": str(after_audit.token_count)},
                    {"name": "lex:lexentr_before", "value": f"{lexentr_before.score:.2f}"},
                    {"name": "lex:lexentr_after", "value": f"{lexentr_after.score:.2f}"},
                    {"name": "lex:lexentr_vector_before", "value": lexentr_before.vector},
                    {"name": "lex:lexentr_vector_after", "value": lexentr_after.vector},
                    {"name": "lex:law_slots_before", "value": ",".join(lexentr_before.law_slots_triggered)},
                    {"name": "lex:law_slots_after", "value": ",".join(lexentr_after.law_slots_triggered)},
                    {
                        "name": "lex:nist_sp_2400_102_before",
                        "value": ",".join(
                            map_nist_aml_tags(
                                lexentr_before.antipatterns,
                                lexentr_before.law_slots_triggered,
                                prompt_text=request.original_text,
                                file_path=request.file_path,
                            )
                        ),
                    },
                    {
                        "name": "lex:nist_sp_2400_102_after",
                        "value": ",".join(
                            map_nist_aml_tags(
                                lexentr_after.antipatterns,
                                lexentr_after.law_slots_triggered,
                                prompt_text=request.proposed_text,
                                file_path=request.file_path,
                            )
                        ),
                    },
                    {"name": "lex:placeholders_preserved", "value": ",".join(extract_placeholders(request.original_text))},
                ],
            }
        ],
    }


def assess_pr_bundle(request: BundleRequest, *, template_path: Path = _TEMPLATE_PATH) -> BundleAssessment:
    """Run full custody, LEXentr, Law 90.92, diff, SBOM, and hygiene assessment.

    Args:
        request (BundleRequest): Input repository, file text, and witness configuration.
        template_path (Path): Path to the external ``ticket_bundle_template.md`` file.

    Returns:
        BundleAssessment: Deterministic assessment including rendered Markdown,
            unified diff, CycloneDX PR-SBOM, and hygiene verification status.
    """
    before_audit = audit_prompt(request.original_text, num_ctx=request.num_ctx)
    after_audit = audit_prompt(request.proposed_text, num_ctx=request.num_ctx)
    readiness, custody_warnings = verify_custody(
        request.original_text,
        request.proposed_text,
        after_audit,
        min_retention=request.min_retention,
        companion_text=request.companion_text,
    )

    warnings_list = list(custody_warnings)
    energy_holdback, energy_reasons = check_energy_holdback(request.witness_rows)
    if energy_reasons:
        warnings_list.extend(energy_reasons)
    if energy_holdback and not request.allow_positive_joules:
        readiness = "HOLD_BACK_NO_ENERGY_WIN"

    retention = (
        round(after_audit.word_count / float(before_audit.word_count), 3)
        if before_audit.word_count > 0
        else 1.0
    )
    word_delta_pct = (
        round(((after_audit.word_count - before_audit.word_count) / float(before_audit.word_count)) * 100.0, 1)
        if before_audit.word_count > 0
        else 0.0
    )

    lexentr_before = compute_lex_entropy_score(
        words=before_audit.word_count,
        tokens=before_audit.token_count,
        law_pass=before_audit.passes_single_tuple_law,
        banned_openers=before_audit.banned_openers,
        prompt_text=request.original_text,
    )
    lexentr_after = compute_lex_entropy_score(
        words=after_audit.word_count,
        tokens=after_audit.token_count,
        law_pass=after_audit.passes_single_tuple_law,
        banned_openers=after_audit.banned_openers,
        readiness_warnings=warnings_list,
        prompt_text=request.proposed_text,
        compaction_ratio=retention,
    )

    patch_text = build_unified_diff(
        file_path=request.file_path,
        original_text=request.original_text,
        proposed_text=request.proposed_text,
        companion_rel_path=request.companion_rel_path,
        companion_text=request.companion_text,
    )
    git_status = check_git_apply(request.repo_checkout, patch_text) if request.repo_checkout else "NOT_RUN"
    if git_status.startswith("FAILED:"):
        warnings_list.append(f"git_apply_check_failed:{git_status}")
        if readiness == "READY_TO_FILE":
            readiness = "NEEDS_POLISH"

    warnings_tuple = tuple(warnings_list)
    sbom = build_pr_sbom(
        request,
        before_audit=before_audit,
        after_audit=after_audit,
        lexentr_before=lexentr_before,
        lexentr_after=lexentr_after,
        readiness=readiness,
        warnings=warnings_tuple,
        patch_text=patch_text,
    )

    repo_url = f"https://github.com/{request.repo}"
    blob_url = f"{repo_url}/blob/{request.default_branch}/{request.file_path}#L{request.line_start}"
    owner_name = request.owner_name or request.repo.split("/", 1)[0]
    symbol = request.symbol or Path(request.file_path).name
    orig_sha = sha3_512_hex(request.original_text)
    comp_sha = sha3_512_hex(request.proposed_text)
    patch_sha = sha3_512_hex(patch_text)
    bom_root = sha3_512_hex(f"{request.repo}|{request.file_path}|{orig_sha}|{comp_sha}|{patch_sha}")

    companion_bullet = ""
    if request.companion_rel_path and request.companion_text is not None:
        comp_words = len(_WORD_RE.findall(request.companion_text))
        companion_bullet = (
            f"- **Companion Reference File Added:** `{request.companion_rel_path}` "
            f"(`{comp_words}` words preserved verbatim)\n"
        )

    nist_before = map_nist_aml_tags(
        lexentr_before.antipatterns,
        lexentr_before.law_slots_triggered,
        prompt_text=request.original_text,
        file_path=request.file_path,
    )
    nist_after = map_nist_aml_tags(
        lexentr_after.antipatterns,
        lexentr_after.law_slots_triggered,
        prompt_text=request.proposed_text,
        file_path=request.file_path,
    )

    replacements = {
        "__SLOT__": request.slot,
        "__REPO__": request.repo,
        "__SEVERITY__": request.severity,
        "__PR_TYPE__": request.pr_type,
        "__FILE_PATH__": request.file_path,
        "__LINE_START__": str(request.line_start),
        "__BLOB_URL__": blob_url,
        "__WORDS_BEFORE__": str(before_audit.word_count),
        "__WORDS_AFTER__": str(after_audit.word_count),
        "__WORD_DELTA_PCT__": f"{word_delta_pct:+.1f}%",
        "__LEXENTR_BEFORE__": f"{lexentr_before.score:.2f}",
        "__BAND_BEFORE__": lexentr_before.severity,
        "__LEXENTR_AFTER__": f"{lexentr_after.score:.2f}",
        "__BAND_AFTER__": lexentr_after.severity,
        "__LEXENTR_DELTA__": f"{lexentr_after.score - lexentr_before.score:+.2f}",
        "__READINESS__": readiness,
        "__BOM_SHORT__": bom_root[:24],
        "__REPO_URL__": repo_url,
        "__DEFAULT_BRANCH__": request.default_branch,
        "__HEAD_SHA__": request.head_sha,
        "__LICENSE_ID__": request.license_id,
        "__SYMBOL__": symbol,
        "__OWNER_NAME__": owner_name,
        "__PR_TITLE__": request.title,
        "__WARNINGS__": ", ".join(warnings_tuple) if warnings_tuple else "none",
        "__GIT_APPLY_STATUS__": git_status,
        "__COMPANION_BULLET__": companion_bullet,
        "__TOKENS_BEFORE__": str(before_audit.token_count),
        "__TOKENS_AFTER__": str(after_audit.token_count),
        "__RETENTION__": f"{retention:.2f}",
        "__LAW_BEFORE__": str(before_audit.passes_single_tuple_law),
        "__LAW_AFTER__": str(after_audit.passes_single_tuple_law),
        "__LAW_DELTA__": "Fixed" if after_audit.passes_single_tuple_law else "Needs Review",
        "__VECTOR_BEFORE__": lexentr_before.vector,
        "__VECTOR_AFTER__": lexentr_after.vector,
        "__SLOTS_BEFORE__": ", ".join(lexentr_before.law_slots_triggered) or "none",
        "__SLOTS_AFTER__": ", ".join(lexentr_after.law_slots_triggered) or "none",
        "__SLOTS_DELTA__": "Cleared" if not lexentr_after.law_slots_triggered else "Remaining",
        "__ANTIPATTERNS_BEFORE__": ", ".join(lexentr_before.antipatterns) or "none",
        "__ANTIPATTERNS_AFTER__": ", ".join(lexentr_after.antipatterns) or "none",
        "__NIST_AML_BEFORE__": ", ".join(nist_before) or "none",
        "__NIST_AML_AFTER__": ", ".join(nist_after) or "none",
        "__NIST_AML_DELTA__": "Mitigated" if (nist_before and not nist_after) else ("None" if not nist_after else "Remaining"),
        "__ORIG_SHA_SHORT__": orig_sha[:16],
        "__COMP_SHA_SHORT__": comp_sha[:16],
        "__PATCH_SHA_SHORT__": patch_sha[:16],
        "__PUE__": f"{request.pue:.1f}",
        "__WITNESS_SECTION__": format_witness_section(
            request.witness_rows,
            pue=request.pue,
            tokens_before=before_audit.token_count,
            tokens_after=after_audit.token_count,
        ),
        "__SBOM_SERIAL__": str(sbom["serialNumber"]),
        "__UNIFIED_DIFF__": patch_text.rstrip("\n") or "(no diff)",
    }
    template_text = template_path.read_text(encoding="utf-8")
    ticket_md = render_template_strict(template_text, replacements)

    sbom_json = json.dumps(sbom, indent=2) + "\n"
    violations = verify_public_hygiene(
        {
            "TICKET_BUNDLE.md": ticket_md,
            "PR_SBOM_CycloneDX_LEX.json": sbom_json,
            "proposed.patch": patch_text,
        }
    )

    return BundleAssessment(
        readiness=readiness,
        warnings=warnings_tuple,
        before_audit=before_audit,
        after_audit=after_audit,
        lexentr_before=lexentr_before,
        lexentr_after=lexentr_after,
        word_delta_pct=word_delta_pct,
        retention_ratio=retention,
        git_apply_status=git_status,
        unified_diff=patch_text,
        sbom_document=sbom,
        ticket_markdown=ticket_md,
        hygiene_violations=violations,
    )


def write_bundle_files(request: BundleRequest, assessment: BundleAssessment) -> tuple[Path, ...]:
    """Persist verified ticket bundle artifacts into ``request.out_dir``.

    Args:
        request (BundleRequest): Target output directory and proposed file text.
        assessment (BundleAssessment): Evaluated bundle assessment to serialize.

    Returns:
        tuple[Path, ...]: Written artifact file paths.

    Raises:
        ValueError: If ``assessment.hygiene_violations`` is non-empty (fail-closed).
    """
    if assessment.hygiene_violations:
        joined = "; ".join(assessment.hygiene_violations[:5])
        raise ValueError(f"Refusing to write bundle with public-hygiene violations: {joined}")

    request.out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    ticket_path = request.out_dir / "TICKET_BUNDLE.md"
    ticket_path.write_text(assessment.ticket_markdown, encoding="utf-8")
    written.append(ticket_path)

    sbom_path = request.out_dir / "PR_SBOM_CycloneDX_LEX.json"
    sbom_path.write_text(json.dumps(assessment.sbom_document, indent=2) + "\n", encoding="utf-8")
    written.append(sbom_path)

    patch_path = request.out_dir / "proposed.patch"
    patch_path.write_text(assessment.unified_diff, encoding="utf-8")
    written.append(patch_path)

    content_path = request.out_dir / "proposed_patch_content.txt"
    content_path.write_text(request.proposed_text.rstrip("\n") + "\n", encoding="utf-8")
    written.append(content_path)

    if request.companion_rel_path and request.companion_text is not None:
        comp_name = Path(request.companion_rel_path).name
        comp_path = request.out_dir / f"companion_{comp_name}"
        comp_path.write_text(request.companion_text.rstrip("\n") + "\n", encoding="utf-8")
        written.append(comp_path)

    return tuple(written)


def format_gh_pr_command(request: BundleRequest) -> str:
    """Format a reviewable human-executed ``gh pr create`` command (never executed).

    Args:
        request (BundleRequest): Repository, branch, title, and output bundle info.

    Returns:
        str: Shell-quoted ``gh pr create`` command string for manual review.
    """
    body_path = request.out_dir / "TICKET_BUNDLE.md"
    return (
        "gh pr create "
        f"--repo {shlex.quote(request.repo)} "
        f"--base {shlex.quote(request.default_branch)} "
        f"--title {shlex.quote(request.title)} "
        f"--body-file {shlex.quote(str(body_path))}"
    )


def build_arg_parser() -> argparse.ArgumentParser:
    """Construct the standalone CLI argument parser for ``lex_pr_filer``.

    Returns:
        argparse.ArgumentParser: Configured CLI parser enforcing Law 80.81 defaults.
    """
    parser = argparse.ArgumentParser(
        prog="lex_pr_filer",
        description="Assemble and hygiene-gate LEX Pull Request ticket bundles and CycloneDX PR-SBOMs (dry-run default).",
    )
    parser.add_argument("--repo", required=True, help="Target repository in owner/repo format.")
    parser.add_argument("--file", required=True, dest="file_path", help="Repo-relative path to the prompt file.")
    parser.add_argument("--original", required=True, type=Path, help="Path to upstream original file.")
    parser.add_argument("--proposed", required=True, type=Path, help="Path to frontier-authored proposed file.")
    parser.add_argument("--out-dir", required=True, type=Path, help="Output directory for local review bundle.")
    parser.add_argument("--title", default="", help="Proposed PR title (auto-generated if omitted).")
    parser.add_argument("--slot", default="PR_01", help="Queue slot label (for example S0 or PR_01).")
    parser.add_argument("--severity", default="P0", help="Triage severity tier (for example P0 or S0).")
    parser.add_argument("--pr-type", default="LEX Prompt Hygiene & Energy Compaction", help="PR type label.")
    parser.add_argument("--default-branch", default="main", help="Upstream default branch name.")
    parser.add_argument("--head-sha", default="HEAD", help="Upstream commit SHA audited against.")
    parser.add_argument("--license-id", default="UNSPECIFIED", help="Upstream repository license label.")
    parser.add_argument("--owner-name", default="", help="Upstream organization or maintainer name.")
    parser.add_argument("--symbol", default="", help="Prompt symbol name or filename.")
    parser.add_argument("--line-start", type=int, default=1, help="1-based starting line number.")
    parser.add_argument("--num-ctx", type=int, default=8192, help="Context window tokens (> 0).")
    parser.add_argument("--min-retention", type=float, default=0.14, help="Min retention ratio in (0, 1].")
    parser.add_argument("--pue", type=float, default=1.3, help="Datacenter PUE multiplier (> 0).")
    parser.add_argument("--witness-json", type=Path, default=None, help="Optional anonymized witness JSON array.")
    parser.add_argument("--companion-file", type=Path, default=None, help="Optional extracted companion reference file.")
    parser.add_argument("--companion-rel-path", default=None, help="Repo-relative path for companion reference file.")
    parser.add_argument("--repo-checkout", type=Path, default=None, help="Optional clean local git clone for patch check.")
    parser.add_argument("--allow-positive-joules", action="store_true", help="Override Law 90.92 holdback for inspection.")
    parser.add_argument("--dry-run", action="store_true", help="Audit and report without writing files (default).")
    parser.add_argument("--write-bundle", action="store_true", help="Write local review bundle files into --out-dir.")
    parser.add_argument("--print-gh-command", action="store_true", help="Print reviewable gh pr create command (never executed).")
    parser.add_argument("--json", action="store_true", dest="emit_json", help="Print machine-readable JSON assessment summary.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the standalone LEX PR Filer CLI.

    Args:
        argv (Sequence[str] | None): Optional CLI argument vector; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        int: Process exit code (``0`` clean audit/write, ``1`` hygiene failure,
            ``2`` invalid CLI argument combination).
    """
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.dry_run and args.write_bundle:
        parser.error("Cannot combine --dry-run and --write-bundle")
    if args.num_ctx <= 0:
        parser.error("--num-ctx must be greater than 0")
    if not (0.0 < args.min_retention <= 1.0):
        parser.error("--min-retention must be within (0, 1]")
    if args.pue <= 0.0:
        parser.error("--pue must be greater than 0")
    if bool(args.companion_file) != bool(args.companion_rel_path):
        parser.error("--companion-file and --companion-rel-path must be provided together")

    original_text = args.original.read_text(encoding="utf-8")
    proposed_text = args.proposed.read_text(encoding="utf-8")
    companion_text = args.companion_file.read_text(encoding="utf-8") if args.companion_file else None
    witness_rows = load_witness_rows(args.witness_json) if args.witness_json else ()

    title = args.title or f"Compact and harden {args.file_path} under LEX Layer-1 hygiene"
    request = BundleRequest(
        repo=args.repo,
        file_path=args.file_path,
        original_text=original_text,
        proposed_text=proposed_text,
        out_dir=args.out_dir,
        title=title,
        slot=args.slot,
        severity=args.severity,
        pr_type=args.pr_type,
        default_branch=args.default_branch,
        head_sha=args.head_sha,
        license_id=args.license_id,
        owner_name=args.owner_name,
        symbol=args.symbol,
        line_start=args.line_start,
        num_ctx=args.num_ctx,
        min_retention=args.min_retention,
        pue=args.pue,
        allow_positive_joules=args.allow_positive_joules,
        companion_text=companion_text,
        companion_rel_path=args.companion_rel_path,
        witness_rows=witness_rows,
        repo_checkout=args.repo_checkout,
    )

    assessment = assess_pr_bundle(request)
    if assessment.hygiene_violations:
        print(f"HYGIENE_BLOCKED: {list(assessment.hygiene_violations)}", file=sys.stderr)
        return 1

    written_paths: tuple[Path, ...] = ()
    if args.write_bundle:
        written_paths = write_bundle_files(request, assessment)

    summary: dict[str, object] = {
        "repo": request.repo,
        "file_path": request.file_path,
        "mode": "write_bundle" if args.write_bundle else "dry_run",
        "readiness": assessment.readiness,
        "warnings": list(assessment.warnings),
        "words_before": assessment.before_audit.word_count,
        "words_after": assessment.after_audit.word_count,
        "word_delta_pct": assessment.word_delta_pct,
        "lexentr_before": asdict(assessment.lexentr_before),
        "lexentr_after": asdict(assessment.lexentr_after),
        "git_apply_status": assessment.git_apply_status,
        "written_files": [str(p) for p in written_paths],
    }
    if args.print_gh_command:
        summary["gh_pr_command"] = format_gh_pr_command(request)

    if args.emit_json:
        print(json.dumps(summary, indent=2))
    else:
        print(
            f"[{request.slot}] {request.repo}:{request.file_path} | "
            f"words {assessment.before_audit.word_count}->{assessment.after_audit.word_count} "
            f"({assessment.word_delta_pct:+.1f}%) | "
            f"LEXentr {assessment.lexentr_before.score:.2f}->{assessment.lexentr_after.score:.2f} "
            f"({assessment.lexentr_before.severity}->{assessment.lexentr_after.severity}) | "
            f"readiness={assessment.readiness} | git_apply={assessment.git_apply_status} | "
            f"mode={'WRITE' if args.write_bundle else 'DRY_RUN'}"
        )
        if assessment.warnings:
            print(f"  warnings: {list(assessment.warnings)}")
        for path in written_paths:
            print(f"  wrote: {path}")
        if args.print_gh_command:
            print(f"  review_gh_cmd (Law 80.81 manual): {format_gh_pr_command(request)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
