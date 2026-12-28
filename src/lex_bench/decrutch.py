"""Paper 2 Study II Third-Order cross-unit stateless de-crutching & echo auditor.

Audits multi-unit corpora assembled in parallel for over-repeated mood tokens
exceeding corpus-wide occurrence caps and unintended cross-register lexical
echoes.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence

from lex_bench.lexicon import DeCrutchReport, DeCrutchRule


class ThirdOrderDeCrutcher:
    """Auditor detecting cross-unit mood-token repetition and cross-register lexical echoes."""

    @staticmethod
    def audit_corpus(
        units: Mapping[str, str],
        rules: Sequence[DeCrutchRule],
        *,
        echo_regex: re.Pattern[str] | None = None,
        exempt_echo_units: frozenset[str] = frozenset(),
    ) -> DeCrutchReport:
        """Audit corpus units for mood-token repetition caps and cross-register echoes.

        Args:
            units (Mapping[str, str]): Mapping from unit identifier to rendered
                unit text across the corpus.
            rules (Sequence[DeCrutchRule]): Corpus-wide occurrence-cap rules to
                evaluate case-insensitively across non-exempt units.
            echo_regex (re.Pattern[str] | None): Optional compiled regular
                expression flagging cross-register lexical echoes.
            exempt_echo_units (frozenset[str]): Unit identifiers excluded from
                ``echo_regex`` checks.

        Returns:
            DeCrutchReport: Report summarizing total audited units, rule cap
            violations, cross-register echo counts, and aggregate pass status.
        """
        cap_violations: dict[str, tuple[str, ...]] = {}
        for rule in rules:
            pat = re.compile(rule.token_or_regex, flags=re.IGNORECASE)
            total = 0
            hitting_units: list[str] = []
            exempt = set(rule.exempt_unit_ids)
            for uid in sorted(units):
                if uid in exempt:
                    continue
                matches = pat.findall(units[uid])
                if matches:
                    total += len(matches)
                    hitting_units.append(f"{uid}:{len(matches)}")
            if total > rule.max_corpus_occurrences:
                cap_violations[rule.token_or_regex] = tuple(hitting_units)

        cross_echoes: dict[str, int] = {}
        if echo_regex is not None:
            for uid in sorted(units):
                if uid in exempt_echo_units:
                    continue
                count = len(echo_regex.findall(units[uid]))
                if count > 0:
                    cross_echoes[uid] = count

        return DeCrutchReport(
            total_units=len(units),
            cap_violations=cap_violations,
            cross_register_echoes=cross_echoes,
            passes=(not cap_violations and not cross_echoes),
        )
