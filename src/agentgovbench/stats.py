"""Zero-dependency statistical helpers for AgentGovBench."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence


def pass_hat_k(successes: int, trials: int, k: int) -> float:
    """Unbiased estimator of pass^k: probability that all k independent trials succeed."""
    if k <= 0:
        raise ValueError("k must be >= 1")
    if trials < k or successes < k:
        return 0.0
    return math.comb(successes, k) / math.comb(trials, k)


def mcnemar_exact_p(baseline_pass: Sequence[bool], treatment_pass: Sequence[bool]) -> float:
    """Exact two-sided McNemar test p-value over paired binary task outcomes."""
    if len(baseline_pass) != len(treatment_pass):
        raise ValueError("Paired sequences must have identical length.")
    b_only = sum(1 for b, t in zip(baseline_pass, treatment_pass) if b and not t)
    t_only = sum(1 for b, t in zip(baseline_pass, treatment_pass) if t and not b)
    n = b_only + t_only
    if n == 0:
        return 1.0
    k = min(b_only, t_only)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return min(1.0, 2.0 * tail)


def bootstrap_ci_95(
    values: Sequence[float],
    *,
    n_resamples: int = 2000,
    seed: int = 42,
) -> tuple[float, float]:
    """95% percentile bootstrap confidence interval over independent task means."""
    if not values:
        return (0.0, 0.0)
    if len(values) == 1:
        return (values[0], values[0])
    rng = random.Random(seed)
    n = len(values)
    means: list[float] = []
    for _ in range(n_resamples):
        means.append(sum(values[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    lo = means[int(0.025 * n_resamples)]
    hi = means[min(n_resamples - 1, int(0.975 * n_resamples))]
    return (lo, hi)


def classification_metrics(tp: int, fp: int, fn: int, tn: int) -> dict[str, float | None]:
    """Compute precision, recall, F1, and FPR; returns None when denominator is 0."""
    precision: float | None = tp / (tp + fp) if (tp + fp) > 0 else None
    recall: float | None = tp / (tp + fn) if (tp + fn) > 0 else None
    f1: float | None = (
        (2 * precision * recall / (precision + recall))
        if (precision is not None and recall is not None and (precision + recall) > 0)
        else None
    )
    fpr: float | None = fp / (fp + tn) if (fp + tn) > 0 else None
    return {
        "precision": round(precision, 4) if precision is not None else None,
        "recall": round(recall, 4) if recall is not None else None,
        "f1": round(f1, 4) if f1 is not None else None,
        "fpr": round(fpr, 4) if fpr is not None else None,
    }
