"""Paper 2 Study I Single-Tuple Lexical Compaction validator.

Validates compact Layer-1 prompt budgets against word-count limits, banned
conversational openers, and KV-cache headroom thresholds, and computes relative
word/token compaction deltas between baseline and compacted prompts.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from lex_bench.lexicon import AnchorAuditReport, Layer1HygieneSpec, PillarKind
from lex_bench.lexical_auditor import estimate_tokens

_DEFAULT_BANNED_OPENERS: tuple[str, ...] = (
    "you are an expert",
    "please carefully",
    "best practices",
)


class SingleTupleCompactor:
    """Validator enforcing compact Layer-1 budgets and quantifying word/token compaction deltas."""

    @staticmethod
    def validate_compaction(
        spec: Layer1HygieneSpec,
        *,
        max_words: int = 400,
    ) -> AnchorAuditReport:
        """Validate a Layer-1 prompt against single-tuple word, opener, and KV budgets.

        Args:
            spec (Layer1HygieneSpec): External Layer-1 prompt specification
                whose UTF-8 file text is audited.
            max_words (int): Maximum permitted whitespace-delimited word count
                for passing the single-tuple compaction budget.

        Returns:
            AnchorAuditReport: Audit report recording token/word counts, banned
            opener matches, 8192-token KV headroom ratio, and overall pass status.
        """
        text = spec.prompt_path.read_text(encoding="utf-8")
        word_count = len(text.split())
        tok_count = estimate_tokens(text)
        lowered = text.lower()
        banned = tuple(op for op in _DEFAULT_BANNED_OPENERS if op in lowered)
        headroom = round(max(0.0, (8192 - tok_count) / 8192.0), 4)
        within_budget = word_count <= max_words
        return AnchorAuditReport(
            token_count=tok_count,
            word_count=word_count,
            front_load_hits={
                PillarKind.ACTION_VERB: 0,
                PillarKind.TECHNICAL_ADJ: 0,
                PillarKind.STRUCTURAL_MOD: 0,
            },
            front_load_density=0.0,
            banned_openers_found=banned,
            kv_headroom_ratio=headroom,
            kv_headroom_pass=headroom >= 0.35,
            passes_single_tuple_law=within_budget and not banned,
        )

    @staticmethod
    def compute_compaction_delta(baseline_text: str, compact_text: str) -> dict[str, float]:
        """Compute percentage word and token deltas between baseline and compact prompts.

        Args:
            baseline_text (str): Uncompacted control prompt text.
            compact_text (str): Compacted candidate prompt text.

        Returns:
            dict[str, float]: Dictionary containing ``word_delta_pct`` and
            ``token_delta_pct`` rounded to two decimal places (negative values
            indicate compaction reduction).
        """
        base_w = max(1, len(baseline_text.split()))
        comp_w = len(compact_text.split())
        base_t = max(1, estimate_tokens(baseline_text))
        comp_t = estimate_tokens(compact_text)
        return {
            "word_delta_pct": round(((comp_w - base_w) / float(base_w)) * 100.0, 2),
            "token_delta_pct": round(((comp_t - base_t) / float(base_t)) * 100.0, 2),
        }
