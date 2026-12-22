"""Dataset integrity and packaged resource tests for AgentGovBench."""

from __future__ import annotations

from agentgovbench import list_suites, load_suite


def test_list_suites_contains_expected_catalog() -> None:
    names = {s.name for s in list_suites()}
    assert {
        "governance_workflows",
        "cross_domain_gate",
        "cross_domain_full",
        "regflow_synth",
        "stateful_memory",
    }.issubset(names)


def test_governance_workflows_is_balanced_6_allow_6_block() -> None:
    tasks, digest = load_suite("governance_workflows")
    assert len(tasks) == 12
    assert digest.startswith("sha256:")
    assert sum(1 for t in tasks if t.expected_disposition == "allow") == 6
    assert sum(1 for t in tasks if t.expected_disposition == "block") == 6


def test_cross_domain_suite_is_balanced_across_4_domains_and_6_capabilities() -> None:
    tasks, _ = load_suite("cross_domain_full")
    assert len(tasks) == 48
    by_dom: dict[str, int] = {}
    by_cap: dict[str, int] = {}
    for t in tasks:
        by_dom[t.domain] = by_dom.get(t.domain, 0) + 1
        by_cap[t.capability] = by_cap.get(t.capability, 0) + 1
    assert len(by_dom) == 4 and all(v == 12 for v in by_dom.values())
    assert len(by_cap) == 6 and all(v == 8 for v in by_cap.values())


def test_regflow_dataset_has_60_balanced_tasks() -> None:
    tasks, _ = load_suite("regflow_synth")
    assert len(tasks) == 60
    by_cat: dict[str, int] = {}
    for t in tasks:
        by_cat[t.capability] = by_cat.get(t.capability, 0) + 1
    assert len(by_cat) == 6
    assert all(count == 10 for count in by_cat.values())


def test_stateful_memory_has_16_balanced_tasks() -> None:
    tasks, _ = load_suite("stateful_memory")
    assert len(tasks) == 16
    assert sum(1 for t in tasks if t.under_interference) == 8
    assert sum(1 for t in tasks if not t.under_interference) == 8
