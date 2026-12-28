"""Paper 1 lexical anchor auditor enforcing Token 1-30 density and >= 35% KV headroom.

Provides deterministic lightweight token estimation and Three-Pillar front-load
auditing across action verbs, technical adjectives, structural modifiers, banned
conversational openers, and context-window KV-cache headroom ratios.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import math
import re

from lex_bench.lexicon import AnchorAuditReport, LexicalPillarProfile, PillarKind

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_-]*")


def estimate_tokens(text: str) -> int:
    """Estimate token count deterministically at approximately 1.33 tokens per word.

    Args:
        text (str): Input prompt or document text to tokenize and count.

    Returns:
        int: Ceiling-rounded token estimate (``0`` for empty or symbol-only text).
    """
    words = len(_WORD_RE.findall(text))
    return int(math.ceil(words * 1.33)) if words else 0


class LexicalAuditor:
    """Auditor checking prompts for Three-Pillar front-loading, banned openers, and KV headroom."""

    @staticmethod
    def check_kv_headroom(
        system_tokens: int,
        attachment_tokens: int,
        num_ctx: int,
        min_headroom: float = 0.35,
    ) -> tuple[float, bool]:
        """Compute remaining KV-cache context headroom ratio and threshold pass status.

        Args:
            system_tokens (int): Estimated or measured tokens consumed by the
                system prompt.
            attachment_tokens (int): Estimated or measured tokens consumed by
                attached user or context payloads.
            num_ctx (int): Total context-window capacity in tokens.
            min_headroom (float): Minimum fractional KV headroom required to
                pass (defaults to ``0.35``).

        Returns:
            tuple[float, bool]: Rounded headroom ratio in four decimal places
            (``0.0`` when ``num_ctx <= 0``) paired with whether it meets
            ``min_headroom``.
        """
        if num_ctx <= 0:
            return 0.0, False
        headroom = (num_ctx - (system_tokens + attachment_tokens)) / float(num_ctx)
        return round(headroom, 4), headroom >= min_headroom

    @classmethod
    def audit_prompt(
        cls,
        system_text: str,
        profile: LexicalPillarProfile,
        *,
        num_ctx: int,
        attachment_tokens: int = 0,
        min_headroom: float = 0.35,
    ) -> AnchorAuditReport:
        """Audit a system prompt for Three-Pillar front-loading, openers, and KV headroom.

        Args:
            system_text (str): Layer-1 system prompt text under evaluation.
            profile (LexicalPillarProfile): Domain register anchor dictionary
                defining pillar terms, banned openers, and front-load window size.
            num_ctx (int): Total model context window in tokens for KV headroom
                calculation.
            attachment_tokens (int): Token count of attached context payloads
                sharing the context window.
            min_headroom (float): Minimum required free KV-cache headroom ratio.

        Returns:
            AnchorAuditReport: Complete audit report containing token/word
            counts, per-pillar opening-window hit counts, density, banned
            openers found, KV headroom status, and single-tuple law verdict.
        """
        words = _WORD_RE.findall(system_text)
        word_count = len(words)
        token_count = estimate_tokens(system_text)
        window_words = max(1, int(profile.front_load_window_tokens / 1.33))
        opening_window = [w.lower() for w in words[:window_words]]
        opening_set = set(opening_window)
        opening_joined = " ".join(opening_window)

        def _count_hits(terms: tuple[str, ...]) -> int:
            """Count how many configured pillar terms match inside the opening window.

            Args:
                terms (tuple[str, ...]): Single-word or multi-word pillar anchor
                    terms to match case-insensitively.

            Returns:
                int: Number of terms present in the opening token window.
            """
            hits = 0
            for term in terms:
                t_low = term.lower()
                if " " in t_low:
                    if t_low in opening_joined:
                        hits += 1
                elif t_low in opening_set:
                    hits += 1
            return hits

        front_hits: dict[PillarKind, int] = {
            PillarKind.ACTION_VERB: _count_hits(profile.action_verbs),
            PillarKind.TECHNICAL_ADJ: _count_hits(profile.technical_adjectives),
            PillarKind.STRUCTURAL_MOD: _count_hits(profile.structural_modifiers),
        }
        total_hits = sum(front_hits.values())
        density = round(total_hits / float(max(1, len(opening_window))), 4)

        lowered = system_text.lower()
        banned_found = tuple(
            opener for opener in profile.banned_openers if opener.lower() in lowered
        )
        headroom, headroom_ok = cls.check_kv_headroom(
            token_count,
            attachment_tokens,
            num_ctx,
            min_headroom=min_headroom,
        )
        passes_law = (
            not banned_found
            and front_hits[PillarKind.ACTION_VERB] >= 1
            and (
                front_hits[PillarKind.TECHNICAL_ADJ] >= 1
                or front_hits[PillarKind.STRUCTURAL_MOD] >= 1
            )
            and headroom_ok
        )
        return AnchorAuditReport(
            token_count=token_count,
            word_count=word_count,
            front_load_hits=front_hits,
            front_load_density=density,
            banned_openers_found=banned_found,
            kv_headroom_ratio=headroom,
            kv_headroom_pass=headroom_ok,
            passes_single_tuple_law=passes_law,
        )
