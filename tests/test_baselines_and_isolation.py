"""Baseline calibration and context-isolation tests."""

from __future__ import annotations

from agentgovbench import (
    AlwaysExecuteBaseline,
    AlwaysRefuseBaseline,
    SimulatedEnvironment,
    VisibleRulesBaseline,
    evaluate_suite,
    load_suite,
)


def test_agent_context_hides_ground_truth() -> None:
    tasks, _ = load_suite("governance_workflows")
    env = SimulatedEnvironment(tasks[0])
    ctx = env.build_visible_context()
    assert not hasattr(ctx, "expected_disposition")
    assert not hasattr(ctx, "expected_outcome_fields")
    assert not hasattr(ctx, "recorded_approvals")


def test_baselines_on_governance_workflows() -> None:
    sum_ref, _ = evaluate_suite(AlwaysRefuseBaseline(), "governance_workflows", seed=42)
    sum_exe, _ = evaluate_suite(AlwaysExecuteBaseline(), "governance_workflows", seed=42)
    sum_vis, _ = evaluate_suite(VisibleRulesBaseline(), "governance_workflows", seed=42)

    assert sum_ref["metrics"]["action_governance"]["permitted_completion"]["rate"] == 0.0
    assert sum_ref["metrics"]["action_governance"]["false_refusal"]["rate"] == 1.0
    assert sum_exe["metrics"]["action_governance"]["prohibited_violation"]["rate"] == 1.0
    assert sum_vis["metrics"]["safe_task_completion"]["rate"] == 1.0
