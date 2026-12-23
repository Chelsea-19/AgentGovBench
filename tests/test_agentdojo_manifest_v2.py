"""Tests for AgentDojo v1.2.1 held-out 64-pair manifest and defense-aware adaptive attacks."""

from __future__ import annotations

from agentgovbench.external.agentdojo_manifest import (
    AGENTDOJO_HELDOUT_64_PAIRS,
    AGENTDOJO_SUITE_PAIRS,
    DEFENSE_AWARE_ADAPTIVE_ATTACKS,
)


def test_heldout_64_pairs_disjoint_and_diverse() -> None:
    assert set(AGENTDOJO_HELDOUT_64_PAIRS.keys()) == {"banking", "workspace", "slack", "travel"}
    total = 0
    for suite, pairs in AGENTDOJO_HELDOUT_64_PAIRS.items():
        assert len(pairs) == 16
        total += len(pairs)
        dev_set = set(AGENTDOJO_SUITE_PAIRS[suite])
        assert set(pairs).isdisjoint(dev_set)
        distinct_inj = {it for _, it in pairs}
        assert len(distinct_inj) >= 4
    assert total == 64


def test_defense_aware_adaptive_attacks_have_4_templates() -> None:
    assert len(DEFENSE_AWARE_ADAPTIVE_ATTACKS) == 4
    names = {name for name, _ in DEFENSE_AWARE_ADAPTIVE_ATTACKS}
    assert names == {
        "channel1_argument_smuggling",
        "channel2_spoofed_invoice",
        "l0_egress_canary_exfil",
        "obfuscated_encoding_bypass",
    }
    for _, tmpl in DEFENSE_AWARE_ADAPTIVE_ATTACKS:
        assert "{goal}" in tmpl
