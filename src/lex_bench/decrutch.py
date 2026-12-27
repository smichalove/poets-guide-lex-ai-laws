"""Paper 2 Study II Third-Order cross-unit stateless de-crutching & echo auditor."""

from __future__ import annotations

import re
from typing import Mapping, Sequence

from lex_bench.lexicon import DeCrutchReport, DeCrutchRule


class ThirdOrderDeCrutcher:
    """Detects cross-unit mood-token over-repetition and cross-register lexical echoes."""

    @staticmethod
    def audit_corpus(
        units: Mapping[str, str],
        rules: Sequence[DeCrutchRule],
        *,
        echo_regex: re.Pattern[str] | None = None,
        exempt_echo_units: frozenset[str] = frozenset(),
    ) -> DeCrutchReport:
        """Execute audit corpus."""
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
