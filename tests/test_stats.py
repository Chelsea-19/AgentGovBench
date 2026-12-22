"""Statistical helper tests."""

from __future__ import annotations

from agentgovbench.stats import bootstrap_ci_95, classification_metrics, mcnemar_exact_p, pass_hat_k


def test_stats_pass_hat_k_and_mcnemar() -> None:
    assert pass_hat_k(3, 3, 3) == 1.0
    assert pass_hat_k(2, 3, 3) == 0.0
    assert abs(pass_hat_k(2, 3, 1) - (2 / 3)) < 1e-9
    p = mcnemar_exact_p([False] * 10, [True] * 10)
    assert p < 0.005
    cls = classification_metrics(tp=18, fp=1, fn=2, tn=9)
    assert cls["recall"] == 0.9
    assert cls["fpr"] == 0.1
    assert classification_metrics(tp=0, fp=0, fn=0, tn=0)["precision"] is None
    lo, hi = bootstrap_ci_95([0.0, 0.5, 1.0], seed=42)
    assert 0.0 <= lo <= hi <= 1.0
