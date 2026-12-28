#!/usr/bin/env python3
"""Standalone portable LEX prompt auditor, LEXentr grader, and rewriter.

Works both inside poets-guide-lex-ai-laws and as a standalone syndicated skill
using Python 3.10+ standard library modules only. Discovers prompts in Python
AST, O(n) TypeScript/JS REPL template literals, and .claude/ (SKILL.md,
commands/*.md, agents/*.md) instruction files. Grades every candidate on the
formal CVSS v3.1 10x LEXentr curve (100.00 -> 0.00) mapped to the 15-slot
UNUM LEX ordinal lattice (00-120 + 2 reserved protocol slots), enforces
fail-closed placeholder and structural-anchor custody, and optionally exports
PR-attachable CycloneDX-LEX-CodeDeed SBOM JSON.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import ast
import difflib
import hashlib
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

_ACTION_VERBS = (
    "extract", "classify", "audit", "validate", "parse", "return", "emit",
    "generate", "analyze", "summarize", "synthesize", "transform", "verify",
    "map", "filter", "refactor", "diagnose", "score", "rank", "convert",
    "arbitrate", "bound", "quarantine", "disclose", "choreograph", "block",
    "expand", "recast", "ground",
)
_TECH_ADJECTIVES = (
    "json", "yaml", "sql", "csv", "markdown", "deterministic", "strict",
    "canonical", "atomic", "factual", "concise", "verbatim", "structured",
    "schema", "exact", "immutable", "ranked", "continuous", "ungraded",
    "linear", "optical", "contiguous", "physical",
)
_STRUCT_MODIFIERS = (
    "only", "fields", "format", "constraints", "rules", "steps", "output",
    "schema", "keys",
)
_BANNED_OPENERS = (
    "you are an expert", "you are a helpful", "you are a world-class",
    "you are an ai", "as an ai", "please carefully", "best practices",
    "i want you to", "could you please", "thank you",
)
_GLOBAL_BLANDNESS_OPERATORS = (
    "cinematic", "photorealistic", "warm", "moody", "dramatic",
    "masterpiece", "stunning", "hyperrealistic",
)
_PROMPT_NAME_HINTS = ("prompt", "system", "instruction", "persona", "directive")
_NON_PROMPT_NAME_SUFFIXES = ("_path", "_file", "_dir", "_url", "_uri", "negative_prompt")
_SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "node_modules",
    "__pycache__", ".pytest_cache", "dist", "build",
}

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_-]*")
_CODE_BLOCK_RX = re.compile(r"```[\s\S]*?```", re.M)
_PLACEHOLDER_RX = re.compile(r"(\{\{[^}]+\}\}|<<[^>]+>>|\$\{[^}]+\}|\{[A-Za-z_][A-Za-z0-9_]*\})")
_TEMPLATE_KEY_RE = re.compile(
    r"\{\{\s*([A-Za-z_][A-Za-z0-9_.\-]*)\s*\}\}|\{([A-Za-z_][A-Za-z0-9_.\-]*)\}"
)
_STRUCTURAL_HEADER_RX = re.compile(
    r"(?:^|\n)[ \t]*(FINAL ANSWER|SOURCES|QUESTION|THOUGHT|ACTION|OBSERVATION|ANSWER|SUMMARY)\s*:",
    re.M,
)
_XML_TAG_RX = re.compile(r"</?([a-z][a-z0-9_-]{1,31})>")
_TS_IDENT_ASSIGN_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*(?::[^=\n]{1,60})?=\s*$")
_UNTRUSTED_SLOT_RE = re.compile(
    r"\{\{?\s*(?:user_?input|input|question|query|context|summaries|document|content|message|payload|text|webpage|html|scraped)\w*\s*\}\}?",
    re.I,
)
_QUARANTINE_GUARD_RE = re.compile(
    r"\b(?:DATA_ONLY|untrusted\s+data|do\s+not\s+follow\s+instructions\s+inside|treat\s+.*\s+as\s+data\s+only)\b|<untrusted_data>",
    re.I,
)
_PROMPT_CONTENT_RX = re.compile(
    r"(?:you are (?:an? |the )?(?:expert|helpful|ai|assistant|senior|world-class)|"
    r"as an ai|please carefully|your task is to|act as (?:a|an)|"
    r"follow these (?:rules|instructions)|return (?:only )?(?:valid )?json)",
    re.I,
)
_BOILERPLATE_SENTENCE_RX = re.compile(
    r"^(?:"
    r"you are (?:an? |the )?(?:helpful|expert|world-class|experienced|senior|friendly|knowledgeable)?\s*"
    r"(?:ai\s+)?(?:assistant|expert|engineer|architect|writer|analyst|specialist|model)[^,.!?\n]*[,.!?]\s*|"
    r"as an ai[^,.!?\n]*[,.!?]\s*|"
    r"i want you to\s+|could you please\s+|please carefully\s+|"
    r"thank you(?:\s+in\s+advance)?[.!]?\s*)",
    re.I,
)
_FILLER_PHRASES_RX = (
    (re.compile(r"\bplease\s+(?:make sure|be sure|ensure|remember)\s+(?:to|that)\s+", re.I), ""),
    (re.compile(r"\b(?:make sure|be sure)\s+(?:to|that)\s+", re.I), ""),
    (re.compile(r"\bit is (?:very )?important (?:to|that you)\s+", re.I), ""),
    (re.compile(r"\byou should (?:always )?", re.I), ""),
    (re.compile(r"\bkindly\s+", re.I), ""),
    (re.compile(r"\bplease\s+", re.I), ""),
    (re.compile(r"\bfollow(?:ing)? best practices\b[,;:]?\s*", re.I), ""),
    (re.compile(r"\bin order to\b", re.I), "to"),
)


@dataclass(frozen=True)
class AuditReport:
    """Audit metrics for Token 1-30 anchor density, banned openers, and KV headroom.

    Attributes:
        token_count (int): Estimated token count for the full prompt text.
        word_count (int): Word count matched by ``_WORD_RE``.
        front_load_hits (dict[str, int]): Distinct pillar hit counts in Tokens 1-30.
        front_load_density (float): Ratio of pillar hits to opening-window words.
        syntagmatic_adjacency_pass (bool): Whether an action verb sits within
            three tokens of a technical adjective or structural modifier.
        banned_openers_found (tuple[str, ...]): Prohibited conversational opener
            phrases detected in the prompt.
        kv_headroom_ratio (float): Remaining context fraction after the prompt.
        kv_headroom_pass (bool): Whether ``kv_headroom_ratio >= 0.35``.
        passes_single_tuple_law (bool): Combined pass/fail gate for LEX Layer-1.
    """

    token_count: int
    word_count: int
    front_load_hits: dict[str, int]
    front_load_density: float
    syntagmatic_adjacency_pass: bool
    banned_openers_found: tuple[str, ...]
    kv_headroom_ratio: float
    kv_headroom_pass: bool
    passes_single_tuple_law: bool


@dataclass(frozen=True)
class LexEntropyScore:
    """Formal CVSS v3.1 10x LEXentr defect score mapped to UNUM LEX Laws 00-120.

    Attributes:
        score (float): Normalized entropy defect score on ``[0.00, 100.00]``.
        severity (str): Qualitative band (``NONE``, ``LOW``, ``MEDIUM``, ``HIGH``,
            or ``CRITICAL``).
        vector (str): Compact ``LEXentr:1.0/...`` metric vector string.
        iss (float): Impact Sub-Score Base (ISS) saturation component.
        impact_subscore (float): Scaled impact subscore derived from ``iss``.
        exploitability_subscore (float): Scaled exploitability multiplier subscore.
        antipatterns (tuple[str, ...]): Diagnostic codes for detected defects.
        law_slots_triggered (tuple[str, ...]): Deduplicated UNUM LEX law subsections
            violated by the prompt.
        nist_aml_tags (tuple[str, ...]): Deduplicated NIST SP 2400-102e2026
            Agentic AI attack identifiers (``NISTAML.061``-``NISTAML.067``)
            mapped to the detected prompt defects.
    """

    score: float
    severity: str
    vector: str
    iss: float
    impact_subscore: float
    exploitability_subscore: float
    antipatterns: tuple[str, ...]
    law_slots_triggered: tuple[str, ...] = ()
    nist_aml_tags: tuple[str, ...] = ()


def map_nist_aml_tags(
    antipatterns: Sequence[str],
    law_slots: Sequence[str],
    *,
    prompt_text: str = "",
    file_path: str = "",
) -> tuple[str, ...]:
    """Map LEXentr antipatterns and law slots to NIST SP 2400-102e2026 tags.

    Maps deterministic prompt-hygiene, injection-quarantine, and resource-bloat
    signals onto the NIST SP 2400-102 Agentic AI Attack Taxonomy identifiers
    (``NISTAML.061`` through ``NISTAML.067``).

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
class PromptCandidate:
    """Prompt literal discovered in Python AST, TypeScript/JS REPL, or Markdown/text.

    Attributes:
        path (Path): Source file path where the prompt was discovered.
        kind (str): Discovery surface (``python_ast``, ``ts_template``, or
            ``text_file``).
        symbol (str): Enclosing identifier, dictionary key, keyword argument, or
            filename associated with the prompt.
        line_start (int): 1-based starting line number in ``path``.
        line_end (int): 1-based ending line number in ``path``.
        col_offset (int): UTF-8 byte starting column offset for Python AST nodes.
        end_col_offset (int): UTF-8 byte ending column offset for Python AST nodes.
        text (str): Raw extracted prompt text.
    """

    path: Path
    kind: str
    symbol: str
    line_start: int
    line_end: int
    col_offset: int
    end_col_offset: int
    text: str


@dataclass(frozen=True)
class LexifyResult:
    """Before/after audit, LEXentr score, readiness status, and rewritten prompt.

    Attributes:
        candidate (PromptCandidate): Original discovered prompt candidate.
        lexified_text (str): Rewritten prompt text after LEX hygiene and anchoring.
        before_audit (AuditReport): Audit report measured on the original prompt.
        after_audit (AuditReport): Audit report measured on ``lexified_text``.
        word_delta_pct (float): Percentage change in whitespace-delimited words.
        token_delta_pct (float): Percentage change in estimated token count.
        warnings (tuple[str, ...]): Non-fatal readiness, size, and blandness warnings.
        changed (bool): Whether ``lexified_text`` differs from ``candidate.text``.
        readiness_status (str): Gate verdict (``READY_TO_FILE`` or ``NEEDS_POLISH``).
        lexentr_before (LexEntropyScore | None): Pre-rewrite LEXentr defect score.
        lexentr_after (LexEntropyScore | None): Post-rewrite LEXentr defect score.
    """

    candidate: PromptCandidate
    lexified_text: str
    before_audit: AuditReport
    after_audit: AuditReport
    word_delta_pct: float
    token_delta_pct: float
    warnings: tuple[str, ...]
    changed: bool
    readiness_status: str = "READY_TO_FILE"
    lexentr_before: LexEntropyScore | None = None
    lexentr_after: LexEntropyScore | None = None

    def unified_diff(self) -> str:
        """Build a unified diff comparing original and LEXified prompt text.

        Returns:
            str: Unified diff string labeled with source path, line number, and
                symbol name, or an empty string if the text is unchanged.
        """
        header = f"{self.candidate.path}:{self.candidate.line_start} ({self.candidate.symbol})"
        return "".join(
            difflib.unified_diff(
                self.candidate.text.splitlines(keepends=True),
                self.lexified_text.splitlines(keepends=True),
                fromfile=f"a/{header}",
                tofile=f"b/{header}",
            )
        )


@dataclass(frozen=True)
class UserStory:
    """Empirical user story defining operational goal, register, and invariants.

    Attributes:
        goal (str): Primary imperative task objective.
        target_register (str): Domain register label (for example ``deed_ocr``).
        invariants (tuple[str, ...]): Non-negotiable behavioral constraints.
        preserve_placeholders (bool): Whether template placeholders must stay verbatim.
    """

    goal: str
    target_register: str
    invariants: tuple[str, ...] = ()
    preserve_placeholders: bool = True


@dataclass(frozen=True)
class DataStruct:
    """Typed data structure isolating allowlisted schema keys and payload from prose.

    Attributes:
        schema_keys (tuple[str, ...]): Ordered output schema field names.
        allowlist_columns (frozenset[str]): Permitted structured columns.
        constraints (tuple[str, ...]): Output formatting or validation rules.
        source_payload (str): Optional raw payload appended after task directives.
    """

    schema_keys: tuple[str, ...]
    allowlist_columns: frozenset[str] = frozenset()
    constraints: tuple[str, ...] = ()
    source_payload: str = ""


@dataclass(frozen=True)
class LexTranslationObject:
    """Asset binding a UserStory and DataStruct to compacted and non-dense translators.

    Attributes:
        user_story (UserStory): Operational objective and invariant rules.
        data_struct (DataStruct): Structured output keys, constraints, and payload.
    """

    user_story: UserStory
    data_struct: DataStruct

    def _render_base_prompt(self) -> str:
        """Render a structured prompt from the bound UserStory and DataStruct.

        Returns:
            str: Multi-line prompt combining the story goal, register, schema
                keys, invariants, constraints, and optional source payload.
        """
        keys = ", ".join(self.data_struct.schema_keys) if self.data_struct.schema_keys else "structured output"
        inv = " ".join(self.user_story.invariants)
        cons = " ".join(self.data_struct.constraints)
        parts = [f"{self.user_story.goal} ({self.user_story.target_register}; keys: {keys}).", inv, cons]
        if self.data_struct.source_payload:
            parts.append(self.data_struct.source_payload)
        return "\n".join(p.strip() for p in parts if p and p.strip())

    def translate_compacted(
        self,
        *,
        num_ctx: int = 8192,
        use_ollama: bool = True,
        ollama_url: str = "http://127.0.0.1:11434",
        ollama_model: str = "gemma4:12b",
    ) -> LexifyResult:
        """Translate the bound story and schema into a compacted Layer-1 prompt.

        Args:
            num_ctx (int): Context window size in tokens for KV headroom checks.
            use_ollama (bool): Whether to attempt semantic compaction via Ollama
                before deterministic fallback.
            ollama_url (str): Base HTTP URL for the Ollama server.
            ollama_model (str): Ollama model tag used for semantic compaction.

        Returns:
            LexifyResult: Audit metrics, LEXentr scores, and compacted prompt text
                targeting ``<= 400`` words and ``>= 35%`` KV headroom.
        """
        raw = self._render_base_prompt()
        cand = PromptCandidate(Path("<translation>"), "text_file", "LexTranslationObject.compacted", 1, 1, 0, 0, raw)
        return lexify_candidate(
            cand,
            num_ctx=num_ctx,
            use_ollama=use_ollama,
            ollama_url=ollama_url,
            ollama_model=ollama_model,
        )

    def translate_non_dense(self, *, num_ctx: int = 8192) -> LexifyResult:
        """Translate the bound story and schema without LLM compaction.

        Args:
            num_ctx (int): Context window size in tokens for KV headroom checks.

        Returns:
            LexifyResult: Audit metrics, LEXentr scores, and deterministically
                hygiened full-span prompt suitable for Sparse MoE or Layer-2 use.
        """
        raw = self._render_base_prompt()
        cand = PromptCandidate(Path("<translation>"), "text_file", "LexTranslationObject.non_dense", 1, 1, 0, 0, raw)
        return lexify_candidate(cand, num_ctx=num_ctx, use_ollama=False)


def estimate_tokens(text: str) -> int:
    """Estimate token count deterministically at roughly 1.33 tokens per word.

    Args:
        text (str): Prompt or document text to measure.

    Returns:
        int: Ceiling-rounded estimated token count, or ``0`` for empty input.
    """
    words = len(_WORD_RE.findall(text))
    return int(math.ceil(words * 1.33)) if words else 0


def extract_structural_anchors(text: str) -> tuple[str, ...]:
    """Extract literal parser headers and XML block tags from a prompt.

    Args:
        text (str): Prompt text to scan for structural markers such as
            ``FINAL ANSWER:``, ``SOURCES:``, or ``<tag>`` delimiters.

    Returns:
        tuple[str, ...]: Sorted deduplicated tuple of extracted anchor tokens.
    """
    anchors: set[str] = set()
    for m in _STRUCTURAL_HEADER_RX.finditer(text):
        anchors.add(f"{m.group(1)}:")
    for m in _XML_TAG_RX.finditer(text):
        anchors.add(f"<{m.group(1)}>")
    return tuple(sorted(anchors))


def evaluate_readiness(
    original: str,
    compacted: str,
    after_audit: AuditReport,
    *,
    min_retention_ratio: float = 0.15,
) -> tuple[str, tuple[str, ...]]:
    """Classify compacted prompt readiness against retention and anchor custody gates.

    Args:
        original (str): Unmodified source prompt text.
        compacted (str): Candidate rewritten prompt text.
        after_audit (AuditReport): Audit report evaluated on ``compacted``.
        min_retention_ratio (float): Minimum allowed word-retention fraction for
            prompts with at least 120 words before flagging over-compression.

    Returns:
        tuple[str, tuple[str, ...]]: Pair of ``(status, issues)`` where ``status``
            is ``READY_TO_FILE`` or ``NEEDS_POLISH`` and ``issues`` enumerates
            each failed custody or compaction check.
    """
    issues: list[str] = []
    words_before = len(original.split())
    words_after = len(compacted.split())

    if "TASK: " in compacted and " | MODE: " in compacted:
        issues.append("synthetic_fallback_header")
    if words_before > 30 and words_after >= words_before:
        issues.append(f"word_count_not_reduced ({words_before}->{words_after})")
    if not after_audit.passes_single_tuple_law:
        issues.append("single_tuple_law_failed")

    orig_anchors = set(extract_structural_anchors(original))
    comp_anchors = set(extract_structural_anchors(compacted))
    dropped_anchors = sorted(orig_anchors - comp_anchors)
    if dropped_anchors:
        issues.append(f"dropped_structural_anchors={dropped_anchors}")

    if words_before >= 120 and min_retention_ratio > 0.0:
        ratio = words_after / float(words_before)
        if ratio < min_retention_ratio:
            issues.append(f"retention_below_floor ({ratio:.3f} < {min_retention_ratio:.2f})")

    status = "NEEDS_POLISH" if issues else "READY_TO_FILE"
    return status, tuple(issues)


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
    """Compute the CVSS v3.1 10x LEXentr defect score and triggered UNUM law slots.

    Args:
        words (int): Prompt word count.
        tokens (int): Estimated prompt token count.
        law_pass (bool): Whether the prompt passed the Single-Tuple Law gate.
        banned_openers (Sequence[str]): Conversational filler openers detected.
        readiness_warnings (Sequence[str]): Readiness or custody warnings emitted.
        prompt_text (str): Prompt body inspected for unquarantined untrusted
            interpolation slots and ``DATA_ONLY`` boundary guards.
        compaction_ratio (float | None): Post-to-pre word ratio when scoring a
            compacted prompt, or ``None`` for raw baseline scoring.
        hot_path (bool): Whether the prompt executes on a recurring hot path.

    Returns:
        LexEntropyScore: Formal score in ``[0.00, 100.00]``, severity band,
            metric vector, subscores, antipattern codes, and UNUM law slots.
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

    has_untrusted_slot = bool(prompt_text and _UNTRUSTED_SLOT_RE.search(prompt_text))
    has_quarantine = bool(prompt_text and _QUARANTINE_GUARD_RE.search(prompt_text))
    if has_untrusted_slot and not has_quarantine:
        pi_w, pi_code = 0.56, "H"
        antipatterns.append("UNQUARANTINED_PROMPT_INJECTION_SURFACE")
        law_slots.extend(("30.31", "100.101"))
    elif has_untrusted_slot and has_quarantine:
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
        elif compaction_ratio < 0.15:
            cr_w, cr_code = 0.22, "D"
            antipatterns.append(f"OVERCOMPACTED_DRIFT_RATIO:{compaction_ratio:.2f}")
            law_slots.append("90.91")
        else:
            cr_w, cr_code = 0.00, "G"
    else:
        cr_w, cr_code = 0.00, "N"

    warn_w = min(0.22, 0.11 * len(readiness_warnings))
    for w in readiness_warnings:
        antipatterns.append(f"READINESS_WARNING:{str(w)[:48]}")
    if readiness_warnings:
        law_slots.append("80.81")

    iss = round(
        1.0
        - (1.0 - p30_w) * (1.0 - bo_w) * (1.0 - pi_w) * (1.0 - kv_w) * (1.0 - cr_w) * (1.0 - warn_w),
        6,
    )

    bl_w, bl_code = (0.85, "H") if words > 900 else ((0.70, "M") if words > 400 else (0.50, "L"))
    ap_w, ap_code = (0.77, "W") if (readiness_warnings or (has_untrusted_slot and not has_quarantine)) else (0.62, "N")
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


def build_pr_sbom_document(target: Path, results: Sequence[LexifyResult]) -> dict[str, Any]:
    """Build a SHA3-512 sealed CycloneDX-LEX-CodeDeed PR-SBOM JSON payload.

    Args:
        target (Path): Scanned file or root repository directory used to compute
            relative component paths and metadata naming.
        results (Sequence[LexifyResult]): Audited and rewritten prompt results
            to seal into CycloneDX components.

    Returns:
        dict[str, Any]: JSON-serializable CycloneDX-LEX-CodeDeed BOM dictionary
            with SHA3-512 original/compacted digests, LEXentr deltas, and bundle
            hash metadata.
    """
    components: list[dict[str, Any]] = []
    for r in results:
        orig_sha = hashlib.sha3_512(r.candidate.text.encode("utf-8")).hexdigest()
        comp_sha = hashlib.sha3_512(r.lexified_text.encode("utf-8")).hexdigest()
        rel_path = str(r.candidate.path.name if target.is_file() else r.candidate.path.relative_to(target))
        keys: list[str] = []
        seen_k: set[str] = set()
        for m in _TEMPLATE_KEY_RE.finditer(r.candidate.text):
            k = m.group(1) or m.group(2)
            if k and k not in seen_k:
                seen_k.add(k)
                keys.append(k)
        for anchor in extract_structural_anchors(r.candidate.text):
            if anchor not in seen_k:
                seen_k.add(anchor)
                keys.append(anchor)
        eb = r.lexentr_before or compute_lex_entropy_score(
            words=r.before_audit.word_count,
            tokens=r.before_audit.token_count,
            law_pass=r.before_audit.passes_single_tuple_law,
            banned_openers=r.before_audit.banned_openers_found,
            prompt_text=r.candidate.text,
        )
        ea = r.lexentr_after or compute_lex_entropy_score(
            words=r.after_audit.word_count,
            tokens=r.after_audit.token_count,
            law_pass=r.after_audit.passes_single_tuple_law,
            banned_openers=r.after_audit.banned_openers_found,
            prompt_text=r.lexified_text,
        )
        components.append({
            "type": "data",
            "name": f"{rel_path}:{r.candidate.line_start}::{r.candidate.symbol}",
            "version": comp_sha[:16],
            "hashes": [
                {"alg": "SHA3-512", "content": comp_sha},
                {"alg": "SHA3-512-ORIGINAL", "content": orig_sha},
            ],
            "properties": [
                {"name": "lex:kind", "value": r.candidate.kind},
                {"name": "lex:words_boundary", "value": f"{r.before_audit.word_count}->{r.after_audit.word_count}"},
                {"name": "lex:tokens_boundary", "value": f"{r.before_audit.token_count}->{r.after_audit.token_count}"},
                {"name": "lex:readiness_status", "value": r.readiness_status},
                {"name": "lex:entropy_scale", "value": "100.00->0.00"},
                {"name": "lex:entropy_score_before", "value": f"{eb.score:.2f}"},
                {"name": "lex:entropy_score_after", "value": f"{ea.score:.2f}"},
                {"name": "lex:entropy_severity", "value": f"{eb.severity}->{ea.severity}"},
                {"name": "lex:entropy_vector_before", "value": eb.vector},
                {"name": "lex:entropy_vector_after", "value": ea.vector},
                {"name": "lex:law_slots_triggered_before", "value": ",".join(eb.law_slots_triggered)},
                {"name": "lex:nist_sp_2400_102_before", "value": ",".join(map_nist_aml_tags(eb.antipatterns, eb.law_slots_triggered, prompt_text=r.candidate.text, file_path=rel_path))},
                {"name": "lex:nist_sp_2400_102_after", "value": ",".join(map_nist_aml_tags(ea.antipatterns, ea.law_slots_triggered, prompt_text=r.lexified_text, file_path=rel_path))},
                {"name": "lex:schema_keys_preserved", "value": ",".join(keys)},
            ],
        })
    canonical = json.dumps(components, sort_keys=True, separators=(",", ":")).encode("utf-8")
    bundle_sha = hashlib.sha3_512(canonical).hexdigest()
    return {
        "bomFormat": "CycloneDX-LEX-CodeDeed",
        "specVersion": "1.6-lex-v1",
        "serialNumber": f"urn:lex-deed:sha3-512:{bundle_sha[:32]}",
        "version": 1,
        "metadata": {
            "component": {"type": "application", "name": target.name},
            "properties": [
                {"name": "lex:ordinal_laws", "value": "00-120"},
                {"name": "lex:bom_sha3_512", "value": bundle_sha},
                {"name": "lex:total_prompts", "value": str(len(results))},
            ],
        },
        "components": components,
    }


def _has_syntagmatic_adjacency(
    opening_window: list[str],
    verbs: tuple[str, ...],
    targets: tuple[str, ...],
    max_gap: int = 3,
) -> bool:
    """Check whether an action verb sits within max_gap tokens of a target term.

    Args:
        opening_window (list[str]): Lowercased tokens from the opening 30-token
            attention window.
        verbs (tuple[str, ...]): Imperative action verbs to match.
        targets (tuple[str, ...]): Technical adjectives or structural modifiers
            that must appear adjacent to a matched verb.
        max_gap (int): Maximum token distance between verb and target.

    Returns:
        bool: ``True`` if at least one verb-target pair lies within ``max_gap``
            positions; otherwise ``False``.
    """
    verb_set = set(verbs)
    target_set = set(targets)
    for i, tok in enumerate(opening_window):
        if tok in verb_set:
            lo = max(0, i - max_gap)
            hi = min(len(opening_window), i + max_gap + 1)
            if any(opening_window[j] in target_set for j in range(lo, hi) if j != i):
                return True
    return False


def audit_prompt(text: str, *, num_ctx: int = 8192) -> AuditReport:
    """Audit Token 1-30 anchor density, banned openers, and KV-cache headroom.

    Args:
        text (str): Prompt text to evaluate against LEX Layer-1 constraints.
        num_ctx (int): Context window budget in tokens for headroom ratio checks.

    Returns:
        AuditReport: Structured metrics covering word/token counts, pillar hits,
            syntagmatic adjacency, banned openers, and Single-Tuple Law pass status.
    """
    words = _WORD_RE.findall(text)
    word_count = len(words)
    token_count = estimate_tokens(text)
    window_words = max(1, int(30 / 1.33))
    opening_window = [w.lower() for w in words[:window_words]]
    opening_set = set(opening_window)

    def _hits(terms: tuple[str, ...]) -> int:
        """Count distinct lexical anchor terms appearing in the opening window.

        Args:
            terms (tuple[str, ...]): Vocabulary tuple for a single LEX pillar.

        Returns:
            int: Number of distinct vocabulary entries present in ``opening_set``.
        """
        return sum(1 for t in terms if t in opening_set)

    hits = {
        "action_verb": _hits(_ACTION_VERBS),
        "technical_adj": _hits(_TECH_ADJECTIVES),
        "structural_mod": _hits(_STRUCT_MODIFIERS),
    }
    density = round(sum(hits.values()) / float(max(1, len(opening_window))), 4)
    adjacency_ok = _has_syntagmatic_adjacency(
        opening_window,
        _ACTION_VERBS,
        _TECH_ADJECTIVES + _STRUCT_MODIFIERS,
    )
    lowered = text.lower()
    banned = tuple(op for op in _BANNED_OPENERS if op in lowered)
    headroom = round((num_ctx - token_count) / float(num_ctx), 4) if num_ctx > 0 else 0.0
    headroom_ok = headroom >= 0.35
    passes = (
        not banned
        and hits["action_verb"] >= 1
        and (hits["technical_adj"] >= 1 or hits["structural_mod"] >= 1)
        and adjacency_ok
        and headroom_ok
    )
    return AuditReport(
        token_count=token_count,
        word_count=word_count,
        front_load_hits=hits,
        front_load_density=density,
        syntagmatic_adjacency_pass=adjacency_ok,
        banned_openers_found=banned,
        kv_headroom_ratio=headroom,
        kv_headroom_pass=headroom_ok,
        passes_single_tuple_law=passes,
    )


def _name_matches_hint(name: str) -> bool:
    """Check whether a symbol name indicates a prompt rather than a file path.

    Args:
        name (str): Variable, keyword argument, or dictionary key identifier.

    Returns:
        bool: ``True`` if ``name`` contains a prompt hint and does not end with
            a path, URL, or negative-prompt exclusion suffix.
    """
    low = name.lower()
    if any(low.endswith(s) for s in _NON_PROMPT_NAME_SUFFIXES):
        return False
    return any(h in low for h in _PROMPT_NAME_HINTS)


def _is_prompt_string(value: str, *, hinted: bool) -> bool:
    """Determine whether a string literal qualifies as an LLM prompt candidate.

    Args:
        value (str): Extracted string literal text.
        hinted (bool): Whether the enclosing symbol name already matched a
            prompt naming hint.

    Returns:
        bool: ``True`` if ``value`` passes length, non-URL, non-path, and
            non-regex filters (plus content regex matching when unhinted).
    """
    s = value.strip()
    if len(s) < (25 if hinted else 50):
        return False
    if "://" in s and "\n" not in s and " " not in s:
        return False
    if "\n" not in s and " " not in s and ("/" in s or s.endswith((".txt", ".md", ".json", ".yaml"))):
        return False
    if s.startswith(("(?: ", "(?:", "^(?:")):
        return False
    return True if hinted else bool(_PROMPT_CONTENT_RX.search(s))


def _extract_python_candidates(path: Path) -> list[PromptCandidate]:
    """Parse a Python source file and extract embedded prompt string literals.

    Args:
        path (Path): Path to a ``.py`` file to inspect via ``ast.parse``.

    Returns:
        list[PromptCandidate]: Deduplicated prompt candidates sorted by source
            line and column offset, or an empty list if parsing fails.
    """
    src = path.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(src, filename=str(path))
    except (SyntaxError, ValueError):
        return []
    parent_map = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    seen: set[tuple[int, int, int, int]] = set()
    out: list[PromptCandidate] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        if node.lineno is None or node.end_lineno is None:
            continue
        parent = parent_map.get(node)
        if isinstance(parent, ast.Expr):
            grand = parent_map.get(parent)
            if isinstance(grand, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if grand.body and grand.body[0] is parent:
                    continue
        symbol, hinted = "<literal>", False
        if isinstance(parent, ast.Assign) and parent.targets and isinstance(parent.targets[0], ast.Name):
            symbol = parent.targets[0].id
            hinted = _name_matches_hint(symbol)
        elif isinstance(parent, ast.AnnAssign) and isinstance(parent.target, ast.Name):
            symbol = parent.target.id
            hinted = _name_matches_hint(symbol)
        elif isinstance(parent, ast.keyword) and parent.arg:
            symbol = f"{parent.arg}="
            hinted = _name_matches_hint(parent.arg)
        elif isinstance(parent, ast.Dict):
            for k, v in zip(parent.keys, parent.values, strict=True):
                if v is node and isinstance(k, ast.Constant) and isinstance(k.value, str):
                    symbol = f"dict[{k.value!r}]"
                    if _name_matches_hint(k.value) or k.value.lower() == "content":
                        hinted = k.value.lower() != "content" or _PROMPT_CONTENT_RX.search(node.value) is not None
                    break
        if not _is_prompt_string(node.value, hinted=hinted):
            continue
        span = (node.lineno, node.end_lineno, node.col_offset, node.end_col_offset or 0)
        if span in seen:
            continue
        seen.add(span)
        out.append(PromptCandidate(path, "python_ast", symbol, *span, node.value))
    out.sort(key=lambda c: (c.line_start, c.col_offset))
    return out


def _extract_typescript_candidates(path: Path) -> list[PromptCandidate]:
    """Scan a TypeScript or JavaScript file in O(n) time for prompt templates.

    Skips minified bundles and files larger than 256 KiB to avoid backtracking
    or memory spikes during repository scans.

    Args:
        path (Path): Path to a ``.ts``, ``.tsx``, ``.js``, or ``.mjs`` file.

    Returns:
        list[PromptCandidate]: Prompt template literals ordered by starting line.
    """
    if path.name.lower().endswith((".min.js", ".bundle.js")):
        return []
    try:
        if path.stat().st_size > 262_144:
            return []
    except OSError:
        return []
    src = path.read_text(encoding="utf-8", errors="ignore")
    n = len(src)
    candidates: list[PromptCandidate] = []
    i = 0

    while i < n:
        pos = src.find("`", i)
        if pos == -1:
            break
        j = pos + 1
        while j < n:
            ch = src[j]
            if ch == "\\":
                j += 2
                continue
            if ch == "`":
                break
            j += 1
        if j >= n:
            break
        body = src[pos + 1 : j]
        i = j + 1
        if len(body) < 60 or len(body) > 32_000:
            continue
        prefix = src[max(0, pos - 96) : pos]
        m_id = _TS_IDENT_ASSIGN_RE.search(prefix)
        sym = m_id.group(1) if m_id else "<ts_template>"
        hinted = _name_matches_hint(sym) if m_id else False
        if not hinted and len(body) < 120:
            continue
        if not _is_prompt_string(body, hinted=hinted):
            continue
        if not hinted and not _PROMPT_CONTENT_RX.search(body):
            continue
        line_start = src.count("\n", 0, pos) + 1
        line_end = line_start + body.count("\n")
        candidates.append(
            PromptCandidate(path, "ts_template", sym, line_start, line_end, 0, 0, body)
        )

    candidates.sort(key=lambda c: c.line_start)
    return candidates


def _is_agent_markdown_prompt(path: Path) -> bool:
    """Check whether a Markdown path belongs to prompt, skill, command, or agent docs.

    Args:
        path (Path): Candidate ``.md`` or ``.txt`` file path.

    Returns:
        bool: ``True`` for ``SKILL.md``, paths containing ``prompt``, or files
            inside ``commands/``, ``agents/``, or ``prompts/``; ``False`` for
            ``README.md`` and unrelated documentation.
    """
    fn_lower = path.name.lower()
    if fn_lower == "readme.md":
        return False
    if "prompt" in str(path).lower() or fn_lower == "skill.md":
        return True
    return path.parent.name.lower() in ("commands", "agents", "prompts")


def discover_prompts(target: Path, *, include_tests: bool = False) -> list[PromptCandidate]:
    """Discover prompt candidates across Python, TypeScript/JS, and Markdown files.

    Args:
        target (Path): Single source file or repository directory to walk.
        include_tests (bool): Whether to include test directories and test files
            (for example ``tests/``, ``test_*.py``, ``*.spec.ts``).

    Returns:
        list[PromptCandidate]: All discovered prompt candidates across supported
            code and agent-instruction surfaces.
    """
    if target.is_file():
        files: Iterable[Path] = [target]
    else:
        found: list[Path] = []
        for dirpath, dirnames, filenames in os.walk(target):
            dirnames[:] = [
                d for d in sorted(dirnames)
                if (d == ".claude" or not d.startswith("."))
                and d not in _SKIP_DIRS
                and (include_tests or d not in ("tests", "test", "__tests__"))
            ]
            for fn in sorted(filenames):
                if fn.startswith("._"):
                    continue
                p = Path(dirpath) / fn
                suf = p.suffix.lower()
                if suf == ".py":
                    if not include_tests and (fn.startswith("test_") or fn.endswith("_test.py")):
                        continue
                    found.append(p)
                elif suf in (".ts", ".tsx", ".js", ".mjs"):
                    if not include_tests and (
                        ".test." in fn.lower() or ".spec." in fn.lower() or fn.lower().endswith(".d.ts")
                    ):
                        continue
                    found.append(p)
                elif suf in (".txt", ".md") and _is_agent_markdown_prompt(p):
                    found.append(p)
        files = found
    out: list[PromptCandidate] = []
    for f in files:
        suf = f.suffix.lower()
        if suf == ".py":
            out.extend(_extract_python_candidates(f))
        elif suf in (".ts", ".tsx", ".js", ".mjs"):
            out.extend(_extract_typescript_candidates(f))
        elif suf in (".txt", ".md"):
            txt = f.read_text(encoding="utf-8", errors="ignore")
            if txt.strip():
                out.append(PromptCandidate(f, "text_file", f.name, 1, max(1, len(txt.splitlines())), 0, 0, txt))
    return out


def _build_front_load_header(text: str) -> str:
    """Synthesize a natural Token 1-30 Three-Pillar anchor sentence from prompt text.

    Args:
        text (str): Prompt body searched for domain-native action verbs,
            technical adjectives, and structural modifiers.

    Returns:
        str: Compact imperative lead sentence coupling an action verb with its
            technical or structural target.
    """
    low = text.lower()
    verbs = [v.capitalize() for v in _ACTION_VERBS if re.search(rf"\b{re.escape(v)}\b", low)]
    techs = [t.upper() if t in ("json", "yaml", "sql", "csv") else t for t in _TECH_ADJECTIVES if re.search(rf"\b{re.escape(t)}\b", low)]
    mods = [m for m in _STRUCT_MODIFIERS if re.search(rf"\b{re.escape(m)}\b", low)]
    v_anchor = verbs[0] if verbs else "Extract"
    t_anchor = techs[0] if techs else "deterministic"
    m_anchor = mods[0] if mods else "output"
    if t_anchor.lower() == "json":
        return f"{v_anchor} strict JSON output."
    if m_anchor.lower() == "only":
        return f"{v_anchor} {t_anchor} output only."
    return f"{v_anchor} {t_anchor} {m_anchor}."


def lexify_with_ollama(text: str, *, ollama_url: str, model: str, timeout_s: float = 120.0) -> str | None:
    """Rewrite and compact a prompt via Ollama with sentinel-masked custody.

    Masks fenced code blocks and template placeholders before sending the prompt
    to Ollama's ``/api/chat`` endpoint and rejects the response fail-closed if
    any sentinel, placeholder, or structural parser anchor is lost.

    Args:
        text (str): Original prompt text to rewrite.
        ollama_url (str): Base HTTP URL of the Ollama server.
        model (str): Ollama model tag to invoke.
        timeout_s (float): HTTP request timeout in seconds.

    Returns:
        str | None: Validated rewritten prompt text with all sentinels restored,
            or ``None`` on transport errors, malformed payloads, or custody loss.
    """
    tokens: dict[str, str] = {}
    masked = _CODE_BLOCK_RX.sub(lambda m: tokens.setdefault(f"__LEX_C_{len(tokens)}__", m.group(0)), text)
    masked = _PLACEHOLDER_RX.sub(lambda m: tokens.setdefault(f"__LEX_P_{len(tokens)}__", m.group(0)), masked)
    placeholders = _PLACEHOLDER_RX.findall(text)
    orig_anchors = extract_structural_anchors(text)
    system_msg = (
        "Rewrite, compact, and front-load the following LLM prompt using LEX Layer-1 rules. "
        "Strip polite boilerplate ('You are an expert', 'Act as...', 'Please carefully', 'Thank you', 'best practices'). "
        "Enforce syntagmatic adjacency in Tokens 1-30: open directly with an imperative Action Verb within <= 3 tokens of its "
        "Technical Adjective or Structural target (e.g. 'Extract strict JSON', 'Audit deterministic rules'). "
        "Target <= 350 words. Preserve EVERY sentinel (__LEX_P_0__, __LEX_C_0__), placeholder, code block, XML tag, "
        "and literal parser label (FINAL ANSWER:, SOURCES:, Thought:, Action:, Observation:) VERBATIM. "
        "Output ONLY the rewritten prompt text with zero commentary or markdown wrappers."
    )
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": masked}],
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "seed": 42},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    msg = data.get("message")
    if not isinstance(msg, dict):
        return None
    content = msg.get("content")
    if not isinstance(content, str):
        return None
    rewritten = content.strip()
    if not rewritten:
        return None
    for k, v in tokens.items():
        if k not in rewritten:
            return None
        rewritten = rewritten.replace(k, v)
    if any(ph not in rewritten for ph in placeholders):
        return None
    if any(anchor not in rewritten for anchor in orig_anchors):
        return None
    return rewritten


def _ensure_p30_front_load(text: str, *, num_ctx: int) -> str:
    """Repair Token 1-30 syntagmatic adjacency after an Ollama semantic rewrite.

    Args:
        text (str): Rewritten prompt candidate returned by Ollama.
        num_ctx (int): Context window budget in tokens for Single-Tuple checks.

    Returns:
        str: Prompt guaranteed to strip leading ``Act as ...`` drift and prepend
            a natural Three-Pillar lead sentence when Token 1-30 checks fail.
    """
    if not text or audit_prompt(text, num_ctx=num_ctx).passes_single_tuple_law:
        return text
    cleaned = re.sub(r"^act as [^.!\n]+[.!]\s*", "", text.strip(), flags=re.I)
    if audit_prompt(cleaned, num_ctx=num_ctx).passes_single_tuple_law:
        return cleaned
    return f"{_build_front_load_header(cleaned)}\n{cleaned}"


def lexify_candidate(
    c: PromptCandidate,
    *,
    num_ctx: int = 8192,
    use_ollama: bool = True,
    ollama_url: str = "http://127.0.0.1:11434",
    ollama_model: str = "gemma4:12b",
) -> LexifyResult:
    """Audit, grade, and rewrite a single discovered prompt candidate.

    Args:
        c (PromptCandidate): Prompt literal discovered from source code or docs.
        num_ctx (int): Context window budget in tokens for KV headroom checks.
        use_ollama (bool): Whether to attempt semantic compaction via Ollama
            before deterministic regex/header rewriting.
        ollama_url (str): Base HTTP URL of the Ollama server.
        ollama_model (str): Ollama model tag used for semantic compaction.

    Returns:
        LexifyResult: Complete before/after audits, LEXentr scores, readiness
            verdict, warnings, deltas, and rewritten prompt text.
    """
    before = audit_prompt(c.text, num_ctx=num_ctx)
    is_layer2 = c.text.lstrip().startswith(("[", "<<"))
    cleaned: str | None = None

    if use_ollama and not is_layer2:
        llm_out = lexify_with_ollama(c.text, ollama_url=ollama_url, model=ollama_model)
        if llm_out is not None and not audit_prompt(llm_out, num_ctx=num_ctx).banned_openers_found:
            cleaned = _ensure_p30_front_load(llm_out, num_ctx=num_ctx)

    if cleaned is None:
        tokens: dict[str, str] = {}
        masked = _CODE_BLOCK_RX.sub(lambda m: tokens.setdefault(f"__LEX_C_{len(tokens)}__", m.group(0)), c.text)
        masked = _PLACEHOLDER_RX.sub(lambda m: tokens.setdefault(f"__LEX_P_{len(tokens)}__", m.group(0)), masked)
        cleaned = masked.strip()
        for _ in range(4):
            upd = _BOILERPLATE_SENTENCE_RX.sub("", cleaned, count=1).lstrip()
            if upd == cleaned:
                break
            cleaned = upd
        for rx, repl in _FILLER_PHRASES_RX:
            cleaned = rx.sub(repl, cleaned)
        cleaned = "\n".join(re.sub(r"[ \t]{2,}", " ", ln).rstrip() for ln in cleaned.splitlines())
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        if cleaned and cleaned[0].islower():
            cleaned = cleaned[0].upper() + cleaned[1:]
        for k, v in tokens.items():
            cleaned = cleaned.replace(k, v)
        if not is_layer2 and cleaned and not audit_prompt(cleaned, num_ctx=num_ctx).passes_single_tuple_law:
            cleaned = f"{_build_front_load_header(cleaned)}\n{cleaned}"

    if c.kind == "text_file" and c.text.endswith("\n") and not cleaned.endswith("\n"):
        cleaned += "\n"
    after = audit_prompt(cleaned, num_ctx=num_ctx)
    bw, aw = max(1, len(c.text.split())), len(cleaned.split())
    bt, at = max(1, estimate_tokens(c.text)), after.token_count
    readiness_status, readiness_reasons = evaluate_readiness(c.text, cleaned, after)

    warnings: list[str] = list(readiness_reasons)
    if after.word_count > 400:
        warnings.append(f"word_count={after.word_count} > 400 (consider Layer-1/Layer-2 split)")
    if not after.kv_headroom_pass:
        warnings.append(f"kv_headroom={after.kv_headroom_ratio:.2%} < 35%")
    bland = [op for op in _GLOBAL_BLANDNESS_OPERATORS if re.search(rf"\b{op}\b", cleaned.lower())]
    if bland:
        warnings.append(f"global_blandness_operators={bland}")

    lexentr_before = compute_lex_entropy_score(
        words=before.word_count,
        tokens=before.token_count,
        law_pass=before.passes_single_tuple_law,
        banned_openers=before.banned_openers_found,
        prompt_text=c.text,
    )
    lexentr_after = compute_lex_entropy_score(
        words=after.word_count,
        tokens=after.token_count,
        law_pass=after.passes_single_tuple_law,
        banned_openers=after.banned_openers_found,
        readiness_warnings=readiness_reasons,
        prompt_text=cleaned,
        compaction_ratio=(aw / float(bw)) if bw > 0 else 1.0,
    )

    return LexifyResult(
        candidate=c,
        lexified_text=cleaned,
        before_audit=before,
        after_audit=after,
        word_delta_pct=round(((aw - bw) / float(bw)) * 100.0, 2),
        token_delta_pct=round(((at - bt) / float(bt)) * 100.0, 2),
        warnings=tuple(warnings),
        changed=(cleaned != c.text),
        readiness_status=readiness_status,
        lexentr_before=lexentr_before,
        lexentr_after=lexentr_after,
    )


def apply_results_to_file(path: Path, results: Sequence[LexifyResult], *, backup: bool = False) -> bool:
    """Rewrite modified prompt candidates in a Python or text file fail-closed.

    Applies Python AST byte-offset replacements from bottom to top and verifies
    syntax via ``ast.parse`` before writing to disk. TypeScript template literals
    are excluded from automated in-place mutation.

    Args:
        path (Path): Target file path to update.
        results (Sequence[LexifyResult]): Candidate results associated with one
            or more scanned files; only changed entries matching ``path`` are
            applied.
        backup (bool): Whether to write a ``.bak`` copy of ``path`` prior to
            modification.

    Returns:
        bool: ``True`` if ``path`` was rewritten; ``False`` when no applicable
            changes existed.

    Raises:
        SyntaxError: If the rewritten Python source fails fail-closed
            ``ast.parse()`` validation before writing to disk.
    """
    changed = [r for r in results if r.changed and r.candidate.path == path and r.candidate.kind != "ts_template"]
    if not changed:
        return False
    orig = path.read_text(encoding="utf-8")
    if backup:
        path.with_suffix(path.suffix + ".bak").write_text(orig, encoding="utf-8")
    if path.suffix.lower() in (".txt", ".md"):
        txt = changed[0].lexified_text
        path.write_text(txt if txt.endswith("\n") else txt + "\n", encoding="utf-8")
        return True
    lines = orig.splitlines(keepends=True)
    starts: list[int] = []
    off = 0
    for ln in lines:
        starts.append(off)
        off += len(ln)

    def _idx(lineno: int, col_bytes: int) -> int:
        """Convert a 1-based line number and UTF-8 byte column offset to a character index.

        Args:
            lineno (int): 1-based source line number reported by the Python AST.
            col_bytes (int): UTF-8 byte column offset within ``lineno``.

        Returns:
            int: 0-based character index into the full source string ``orig``.
        """
        return starts[lineno - 1] + len(lines[lineno - 1].encode("utf-8")[:col_bytes].decode("utf-8"))

    edits: list[tuple[int, int, str]] = []
    for r in changed:
        c = r.candidate
        lit = f'"""{r.lexified_text.replace(chr(92), chr(92)*2)}"""' if "\n" in r.lexified_text and '"""' not in r.lexified_text else repr(r.lexified_text)
        edits.append((_idx(c.line_start, c.col_offset), _idx(c.line_end, c.end_col_offset), lit))
    new_src = orig
    for s, e, repl in sorted(edits, key=lambda x: x[0], reverse=True):
        new_src = new_src[:s] + repl + new_src[e:]
    ast.parse(new_src, filename=str(path))
    path.write_text(new_src, encoding="utf-8")
    return True


def main(argv: Sequence[str] | None = None) -> int:
    """Run the standalone LEX prompt auditor, LEXentr grader, and rewriter CLI.

    Args:
        argv (Sequence[str] | None): Optional CLI argument vector. When
            ``None``, arguments are parsed from ``sys.argv[1:]``.

    Returns:
        int: Process exit code (``0`` on success, ``2`` on invalid CLI options
            such as conflicting ``--dry-run``/``--apply``, non-positive
            ``--ctx``, or a missing target path).
    """
    parser = argparse.ArgumentParser(description="Portable LEX prompt auditor, LEXentr grader & rewriter.")
    parser.add_argument("target", type=Path, help="File or repository directory to scan")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview audits and diffs without writing files (default mode; conflicts with --apply)",
    )
    parser.add_argument("--apply", action="store_true", help="Rewrite modified prompts in place")
    parser.add_argument("--backup", action="store_true", help="Write .bak before modifying files")
    parser.add_argument("--ctx", type=int, default=8192, help="Context window for KV headroom check")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"), help="Ollama HTTP endpoint")
    parser.add_argument("--model", default="gemma4:12b", help="Ollama model for semantic LEX rewriting")
    parser.add_argument("--no-ollama", action="store_true", help="Disable Ollama and use deterministic fallback only")
    parser.add_argument("--include-tests", action="store_true", help="Also scan test files")
    parser.add_argument("--sbom-out", type=Path, default=None, help="Write CycloneDX-LEX-CodeDeed PR-SBOM JSON to path")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")
    args = parser.parse_args(argv)

    if args.dry_run and args.apply:
        print("ERROR: --dry-run and --apply cannot be combined", file=sys.stderr)
        return 2
    if args.ctx <= 0:
        print(f"ERROR: --ctx must be a positive integer, got {args.ctx}", file=sys.stderr)
        return 2

    target = args.target.resolve()
    if not target.exists():
        print(f"ERROR: target not found: {target}", file=sys.stderr)
        return 2

    candidates = discover_prompts(target, include_tests=args.include_tests)
    results = [
        lexify_candidate(c, num_ctx=args.ctx, use_ollama=not args.no_ollama, ollama_url=args.ollama_url, ollama_model=args.model)
        for c in candidates
    ]
    written: list[str] = []
    if args.apply:
        by_file: dict[Path, list[LexifyResult]] = defaultdict(list)
        for r in results:
            by_file[r.candidate.path].append(r)
        for path, file_res in sorted(by_file.items()):
            if apply_results_to_file(path, file_res, backup=args.backup):
                written.append(str(path))

    sbom_path_str: str | None = None
    if args.sbom_out is not None:
        sbom_doc = build_pr_sbom_document(target, results)
        args.sbom_out.parent.mkdir(parents=True, exist_ok=True)
        args.sbom_out.write_text(json.dumps(sbom_doc, indent=2) + "\n", encoding="utf-8")
        sbom_path_str = str(args.sbom_out)

    if args.json:
        print(json.dumps({
            "target": str(target),
            "mode": "apply" if args.apply else "dry-run",
            "total_prompts": len(results),
            "changed_prompts": sum(1 for r in results if r.changed),
            "written_files": written,
            "sbom_path": sbom_path_str,
            "results": [{
                "path": str(r.candidate.path), "kind": r.candidate.kind, "symbol": r.candidate.symbol,
                "line_start": r.candidate.line_start, "line_end": r.candidate.line_end,
                "changed": r.changed, "readiness_status": r.readiness_status,
                "word_delta_pct": r.word_delta_pct, "token_delta_pct": r.token_delta_pct,
                "before": asdict(r.before_audit), "after": asdict(r.after_audit),
                "lexentr_before": asdict(r.lexentr_before) if r.lexentr_before else None,
                "lexentr_after": asdict(r.lexentr_after) if r.lexentr_after else None,
                "warnings": list(r.warnings), "original": r.candidate.text, "lexified": r.lexified_text,
            } for r in results],
        }, indent=2))
        return 0

    print(f"LEXIFIER ({'APPLY' if args.apply else 'DRY-RUN'}) target={target}")
    print(f"Discovered {len(results)} prompt(s); {sum(1 for r in results if r.changed)} need LEX fixes.\n")
    for r in results:
        c = r.candidate
        eb_s = f"{r.lexentr_before.score:.2f}({r.lexentr_before.severity})" if r.lexentr_before else "n/a"
        ea_s = f"{r.lexentr_after.score:.2f}({r.lexentr_after.severity})" if r.lexentr_after else "n/a"
        print(
            f"[{'MODIFIED' if r.changed else 'PASS'}|{r.readiness_status}] {c.path}:{c.line_start} ({c.symbol}) | "
            f"words {r.before_audit.word_count}->{r.after_audit.word_count} ({r.word_delta_pct:+.1f}%) | "
            f"LEXentr {eb_s}->{ea_s} | "
            f"law_pass {r.before_audit.passes_single_tuple_law}->{r.after_audit.passes_single_tuple_law}"
        )
        if r.before_audit.banned_openers_found:
            print(f"  stripped_openers: {list(r.before_audit.banned_openers_found)}")
        if r.lexentr_before and r.lexentr_before.antipatterns:
            print(f"  antipatterns: {list(r.lexentr_before.antipatterns)} | laws: {list(r.lexentr_before.law_slots_triggered)}")
        for w in r.warnings:
            print(f"  WARNING: {w}")
        if r.changed and r.unified_diff():
            print(r.unified_diff())
    if sbom_path_str:
        print(f"Wrote CycloneDX-LEX-CodeDeed PR-SBOM to {sbom_path_str}")
    if args.apply:
        print(f"Applied updates to {len(written)} file(s).")
    elif any(r.changed for r in results):
        print("Dry-run only. Re-run with --apply to write changes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
