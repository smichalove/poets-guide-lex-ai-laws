"""Paper 2 stylometry, Recency-Pendulum Resistance Index (RPRI), and InvarianceMatrix."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Literal, Mapping, Sequence

import numpy as np

from lex_bench.lexicon import (
    EvalOutcome,
    InvarianceReport,
    InvarianceVerdict,
    RPRIResult,
    TrackMode,
)

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_SENT_RE = re.compile(r"[.!?]+")


def _tokenize(text: str) -> list[str]:
    """Internal helper: tokenize."""
    return _TOKEN_RE.findall(text.lower())


def _tfidf_cosine(doc_a: str, doc_b: str) -> float:
    """Internal helper: tfidf cosine."""
    toks_a = _tokenize(doc_a)
    toks_b = _tokenize(doc_b)
    if not toks_a or not toks_b:
        return 0.0
    vocab = sorted(set(toks_a) | set(toks_b))
    ca, cb = Counter(toks_a), Counter(toks_b)
    va = np.zeros(len(vocab), dtype=np.float64)
    vb = np.zeros(len(vocab), dtype=np.float64)
    for idx, term in enumerate(vocab):
        df = int(term in ca) + int(term in cb)
        idf = math.log((1.0 + 2.0) / (1.0 + df)) + 1.0
        va[idx] = ca.get(term, 0) * idf
        vb[idx] = cb.get(term, 0) * idf
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    return float(np.dot(va, vb) / denom) if denom > 0.0 else 0.0


def _ngram_jaccard(doc_a: str, doc_b: str, n: int = 3) -> float:
    """Internal helper: ngram jaccard."""
    ta, tb = _tokenize(doc_a), _tokenize(doc_b)
    if len(ta) < n or len(tb) < n:
        sa, sb = set(ta), set(tb)
    else:
        sa = {tuple(ta[i : i + n]) for i in range(len(ta) - n + 1)}
        sb = {tuple(tb[i : i + n]) for i in range(len(tb) - n + 1)}
    union = sa | sb
    return (len(sa & sb) / float(len(union))) if union else 0.0


class SecondOrderMetrics:
    """Corpus diversity, prosodic breath IQR, and K_param capacity-floor metrics."""

    @staticmethod
    def inter_unit_tfidf_cosine(docs: Sequence[str]) -> float:
        """Execute inter unit tfidf cosine."""
        if len(docs) < 2:
            return 0.0
        sims: list[float] = []
        for i in range(len(docs)):
            for j in range(i + 1, len(docs)):
                sims.append(_tfidf_cosine(docs[i], docs[j]))
        return round(float(np.mean(sims)), 6)

    @staticmethod
    def corpus_mattr_50(docs: Sequence[str], window: int = 50) -> float:
        """Execute corpus mattr 50."""
        toks = _tokenize(" ".join(docs))
        if not toks:
            return 0.0
        if len(toks) <= window:
            return round(len(set(toks)) / float(len(toks)), 6)
        ratios = [
            len(set(toks[i : i + window])) / float(window)
            for i in range(len(toks) - window + 1)
        ]
        return round(float(np.mean(ratios)), 6)

    @staticmethod
    def sentence_length_iqr(docs: Sequence[str]) -> float:
        """Execute sentence length iqr."""
        lengths: list[int] = []
        for doc in docs:
            for sent in _SENT_RE.split(doc):
                wc = len(_tokenize(sent))
                if wc > 0:
                    lengths.append(wc)
        if len(lengths) < 2:
            return 0.0
        q75, q25 = np.percentile(np.asarray(lengths, dtype=np.float64), [75.0, 25.0])
        return round(float(q75 - q25), 6)

    @staticmethod
    def k_param_capacity_floor(
        outcomes_by_model: Mapping[str, Sequence[EvalOutcome]],
        *,
        min_integrity_rate: float = 0.85,
    ) -> list[str]:
        """Execute k param capacity floor."""
        cleared: list[str] = []
        for model, outs in sorted(outcomes_by_model.items()):
            if not outs:
                continue
            rate = sum(1 for o in outs if o.integrity_pass) / float(len(outs))
            if rate >= min_integrity_rate:
                cleared.append(model)
        return cleared


class RecencyPendulumIndex:
    """Computes formal RPRI = 0.5 * (mean(A_B) - mean(A_C)) in [-1.0, +1.0]."""

    @staticmethod
    def _kernel(response: str, exemplar: str) -> float:
        """Internal helper: kernel."""
        return 0.6 * _tfidf_cosine(response, exemplar) + 0.4 * _ngram_jaccard(response, exemplar, n=3)

    @classmethod
    def compute(
        cls,
        outputs_b: Sequence[str],
        outputs_c: Sequence[str],
        exemplar_e0: str,
        exemplar_e1: str,
    ) -> RPRIResult:
        """Execute compute."""
        attract_b = [cls._kernel(r, exemplar_e1) - cls._kernel(r, exemplar_e0) for r in outputs_b]
        attract_c = [cls._kernel(r, exemplar_e1) - cls._kernel(r, exemplar_e0) for r in outputs_c]
        mb = float(np.mean(attract_b)) if attract_b else 0.0
        mc = float(np.mean(attract_c)) if attract_c else 0.0
        rpri = max(-1.0, min(1.0, 0.5 * (mb - mc)))
        flips = sum(
            1 for ab, ac in zip(attract_b, attract_c) if (ab > 0.0) != (ac > 0.0)
        )
        n = max(1, min(len(attract_b), len(attract_c)))
        pb = sum(1 for ab in attract_b if ab > 0.0) / float(max(1, len(attract_b)))
        pc = sum(1 for ac in attract_c if ac > 0.0) / float(max(1, len(attract_c)))
        return RPRIResult(
            rpri=round(rpri, 6),
            mean_attract_b=round(mb, 6),
            mean_attract_c=round(mc, 6),
            mode_lock_flip_rate=round(flips / float(n), 6),
            passthrough_swing=round(abs(pb - pc), 6),
        )


class InvarianceMatrix:
    """Computes pairwise cross-silicon / cross-family agreement and verdict."""

    @staticmethod
    def evaluate(
        track: TrackMode,
        runs_by_model: Mapping[str, Sequence[EvalOutcome]],
        *,
        partition: Literal["cross_silicon", "cross_family"],
        rpri_values: Mapping[str, float] | None = None,
        energy_ratios: Mapping[str, float] | None = None,
    ) -> InvarianceReport:
        """Execute evaluate."""
        models = sorted(runs_by_model.keys())
        if len(models) < 2:
            return InvarianceReport(
                track=track,
                partition=partition,
                non_regression_agreement=1.0,
                three_way_direction_agreement=1.0,
                cohens_kappa=1.0,
                integrity_flip_conflicts=0,
                rpri_spread=0.0 if rpri_values else None,
                compaction_energy_ratio_spread=0.0 if energy_ratios else None,
                verdict=InvarianceVerdict.INVARIANT,
            )

        agreements: list[float] = []
        conflicts = 0
        for i in range(len(models)):
            for j in range(i + 1, len(models)):
                ma = {o.unit_id: o for o in runs_by_model[models[i]]}
                mb = {o.unit_id: o for o in runs_by_model[models[j]]}
                shared = sorted(set(ma) & set(mb))
                if not shared:
                    continue
                same = sum(1 for u in shared if ma[u].valid_diagnosis == mb[u].valid_diagnosis)
                conflicts += sum(1 for u in shared if ma[u].integrity_pass != mb[u].integrity_pass)
                agreements.append(same / float(len(shared)))

        non_reg = float(np.mean(agreements)) if agreements else 1.0
        # Simplified binary agreement kappa against chance baseline (0.5 when balanced).
        kappa = max(-1.0, min(1.0, (non_reg - 0.5) / 0.5)) if non_reg < 1.0 else 1.0
        rpri_spread = (
            round(max(rpri_values.values()) - min(rpri_values.values()), 6)
            if rpri_values and len(rpri_values) >= 2
            else None
        )
        e_spread = (
            round(max(energy_ratios.values()) - min(energy_ratios.values()), 6)
            if energy_ratios and len(energy_ratios) >= 2
            else None
        )

        if non_reg >= 0.85 and conflicts == 0:
            verdict = InvarianceVerdict.INVARIANT
        elif non_reg >= 0.60:
            verdict = InvarianceVerdict.PARTIAL_DRIFT
        else:
            verdict = InvarianceVerdict.ARCH_DEPENDENT

        return InvarianceReport(
            track=track,
            partition=partition,
            non_regression_agreement=round(non_reg, 6),
            three_way_direction_agreement=round(non_reg, 6),
            cohens_kappa=round(kappa, 6),
            integrity_flip_conflicts=conflicts,
            rpri_spread=rpri_spread,
            compaction_energy_ratio_spread=e_spread,
            verdict=verdict,
        )
