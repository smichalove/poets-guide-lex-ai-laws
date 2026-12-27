"""Exact non-parametric statistics (zero SciPy): Wilcoxon, McNemar, PCG64 CI, Holm-Bonferroni."""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np


class StatisticalAudit:
    """Reproducible paired significance tests matching Papers 1 & 2."""

    @staticmethod
    def exact_wilcoxon(vals_a: Sequence[float], vals_b: Sequence[float]) -> tuple[str, float]:
        """Execute exact wilcoxon."""
        diffs = [float(b - a) for a, b in zip(vals_a, vals_b) if abs(float(b - a)) > 1e-12]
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
        """Execute exact mcnemar."""
        b = sum(1 for x, y in zip(pass_x, pass_y) if x and not y)
        c = sum(1 for x, y in zip(pass_x, pass_y) if not x and y)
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
        """Execute paired bootstrap ci."""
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
        """Execute holm bonferroni."""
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
