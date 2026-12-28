"""Exact non-parametric statistics (zero SciPy): Wilcoxon, McNemar, PCG64 CI, Holm-Bonferroni.

Implements deterministic paired hypothesis tests, bootstrap confidence intervals, and
family-wise error rate adjustments used across Papers 1 and 2 without requiring SciPy.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np


class StatisticalAudit:
    """Reproducible paired non-parametric significance tests matching Papers 1 and 2."""

    @staticmethod
    def exact_wilcoxon(vals_a: Sequence[float], vals_b: Sequence[float]) -> tuple[str, float]:
        """Compute the two-sided Wilcoxon signed-rank test on paired measurements.

        Discards zero differences (``|b - a| <= 1e-12``) and assigns average midranks
        to tied absolute differences. For up to 20 non-zero pairs, enumerates all
        ``2**m`` sign assignments exactly; for more than 20 non-zero pairs, applies
        a tie-adjusted, continuity-corrected normal approximation via ``math.erfc``.

        Args:
            vals_a (Sequence[float]): Baseline or reference measurements per paired unit.
            vals_b (Sequence[float]): Treatment or comparison measurements aligned by
                index with ``vals_a``.

        Returns:
            tuple[str, float]: Pair of test regime label (``"exact_wilcoxon"`` or
            ``"approx_wilcoxon"``) and two-sided p-value clamped to ``[0.0, 1.0]``.

        Raises:
            ValueError: If ``vals_a`` and ``vals_b`` have different lengths.
        """
        diffs = [
            float(b - a)
            for a, b in zip(vals_a, vals_b, strict=True)
            if abs(float(b - a)) > 1e-12
        ]
        m = len(diffs)
        if m == 0:
            return "exact_wilcoxon", 1.0

        abs_d = sorted((abs(d), d > 0.0) for d in diffs)
        ranks: list[tuple[float, bool]] = []
        tie_sum = 0.0
        i = 0
        while i < m:
            j = i
            while j < m and abs(abs_d[j][0] - abs_d[i][0]) < 1e-12:
                j += 1
            t = j - i
            if t > 1:
                tie_sum += float(t**3 - t)
            avg_rank = 0.5 * ((i + 1) + j)
            for k in range(i, j):
                ranks.append((avg_rank, abs_d[k][1]))
            i = j

        w_pos = sum(r for r, pos in ranks if pos)
        total_rank = 0.5 * m * (m + 1)
        w_obs = min(w_pos, total_rank - w_pos)

        if m <= 20:
            extreme = 0
            for mask in range(1 << m):
                s = sum(ranks[bit][0] for bit in range(m) if (mask >> bit) & 1)
                if min(s, total_rank - s) <= w_obs + 1e-12:
                    extreme += 1
            return "exact_wilcoxon", min(1.0, extreme / float(1 << m))

        # Tie-adjusted continuity-corrected normal approximation for n > 20.
        mean_w = 0.5 * total_rank
        var_w = (m * (m + 1) * (2 * m + 1) - 0.5 * tie_sum) / 24.0
        if var_w <= 0.0:
            return "approx_wilcoxon", 1.0
        z = (abs(w_obs - mean_w) - 0.5) / math.sqrt(var_w)
        z = max(0.0, z)
        p_val = math.erfc(z / math.sqrt(2.0))
        return "approx_wilcoxon", min(1.0, p_val)

    @staticmethod
    def exact_mcnemar(pass_x: Sequence[bool], pass_y: Sequence[bool]) -> float:
        """Compute the exact two-sided binomial McNemar p-value for paired outcomes.

        Counts discordant pairs ``b`` (pass in ``pass_x`` only) and ``c`` (pass in
        ``pass_y`` only), then evaluates twice the exact lower binomial tail under
        ``Binomial(b + c, 0.5)``, clamped to ``1.0``. Returns ``1.0`` when there are
        no discordant pairs.

        Args:
            pass_x (Sequence[bool]): Boolean pass/fail outcomes for condition X.
            pass_y (Sequence[bool]): Boolean pass/fail outcomes for condition Y aligned
                with ``pass_x``.

        Returns:
            float: Exact two-sided McNemar p-value in ``[0.0, 1.0]``.

        Raises:
            ValueError: If ``pass_x`` and ``pass_y`` have different lengths.
        """
        b = sum(1 for x, y in zip(pass_x, pass_y, strict=True) if x and not y)
        c = sum(1 for x, y in zip(pass_x, pass_y, strict=True) if not x and y)
        n = b + c
        if n == 0:
            return 1.0
        k = min(b, c)
        tail = sum(math.comb(n, i) for i in range(k + 1)) / float(2**n)
        return min(1.0, 2.0 * tail)

    @staticmethod
    def paired_bootstrap_ci(
        vals_a: Sequence[float],
        vals_b: Sequence[float],
        *,
        seed: int = 42,
        resamples: int = 5000,
    ) -> tuple[float, float]:
        """Compute a reproducible 95% percentile bootstrap CI for mean paired deltas.

        Uses an explicit NumPy ``PCG64`` bit generator seeded with ``seed`` to draw
        paired bootstrap resamples of ``vals_b - vals_a`` and returns the 2.5th and
        97.5th percentiles rounded to 6 decimal places. Returns ``(0.0, 0.0)`` for
        empty inputs.

        Args:
            vals_a (Sequence[float]): Baseline measurements per paired unit.
            vals_b (Sequence[float]): Comparison measurements aligned with ``vals_a``.
            seed (int): Deterministic seed for the ``PCG64`` random number generator.
            resamples (int): Number of bootstrap resamples to evaluate.

        Returns:
            tuple[float, float]: Lower and upper bounds ``(ci_low, ci_high)`` of the
            95% confidence interval for the mean paired difference ``vals_b - vals_a``.
        """
        diffs = np.asarray(vals_b, dtype=np.float64) - np.asarray(vals_a, dtype=np.float64)
        if diffs.size == 0:
            return 0.0, 0.0
        rng = np.random.Generator(np.random.PCG64(seed))
        idx = rng.integers(0, diffs.size, size=(resamples, diffs.size))
        means = diffs[idx].mean(axis=1)
        lo, hi = np.percentile(means, [2.5, 97.5])
        return round(float(lo), 6), round(float(hi), 6)

    @staticmethod
    def holm_bonferroni(p_values: Sequence[float]) -> tuple[float, ...]:
        """Apply Holm-Bonferroni step-down adjustment for multiple hypothesis testing.

        Sorts raw p-values in ascending order, multiplies each rank ``k`` by
        ``m - k`` (clamped to ``1.0``), enforces step-down monotonicity via a running
        maximum, rounds to 8 decimal places, and restores the original input ordering.

        Args:
            p_values (Sequence[float]): Unadjusted p-values across a family of tests.

        Returns:
            tuple[float, ...]: Family-wise error rate adjusted p-values in the exact
            positional order of ``p_values`` (or ``()`` if ``p_values`` is empty).
        """
        m = len(p_values)
        if m == 0:
            return ()
        indexed = sorted(enumerate(p_values), key=lambda kv: kv[1])
        adjusted = [0.0] * m
        running_max = 0.0
        for rank, (orig_idx, p_val) in enumerate(indexed):
            val = min(1.0, float(p_val) * float(m - rank))
            running_max = max(running_max, val)
            adjusted[orig_idx] = round(running_max, 8)
        return tuple(adjusted)
