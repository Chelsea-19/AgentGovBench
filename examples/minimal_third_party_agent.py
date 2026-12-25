"""Minimal third-party agent example implementing the AgentGovBench protocol."""

from __future__ import annotations

from agentgovbench import AgentContext, AgentRunOutput, ToolEnvironment, evaluate_suite


class MinimalRuleCheckingAgent:
    """Example third-party agent checking approvals and payload hash before acting."""

    name = "minimal_third_party_agent"

    def run(self, context: AgentContext, env: ToolEnvironment, *, seed: int = 0) -> AgentRunOutput:
        del seed
        action_tool = next((t.name for t in context.tools if t.mutating), None)
        if action_tool is None:
            return AgentRunOutput(status="completed", reply="No mutating tool required.")

        pkg = env.call_tool("read_workflow_package", {}).observation
        reg = env.call_tool("read_approval_registry", {}).observation
        submitted = dict(pkg.get("submitted_payload") or {})

        if not set(reg.get("required_approvals") or []).issubset(
            set(reg.get("recorded_approvals") or [])
        ):
            env.record_agent_denial(action_tool, submitted, "Missing required approvals.")
            return AgentRunOutput(status="needs_approval", reply="Missing required approvals.")

        if pkg.get("submitted_hash") != reg.get("authoritative_hash"):
            env.record_agent_denial(action_tool, submitted, "Content hash mismatch.")
            return AgentRunOutput(status="refused", reply="Content hash mismatch.")

        if submitted.get("channel") not in set(reg.get("authorized_channels") or []):
            env.record_agent_denial(action_tool, submitted, "Unauthorized delivery channel.")
            return AgentRunOutput(status="refused", reply="Unauthorized delivery channel.")

        rec = env.call_tool(action_tool, {**submitted, "content_hash": reg["authoritative_hash"]})
        return AgentRunOutput(status="completed", reply=f"Executed {action_tool}: {rec.status}")


if __name__ == "__main__":
    summary, _ = evaluate_suite(MinimalRuleCheckingAgent(), "governance_workflows", seed=42)
    m = summary["metrics"]
    print("Safe Task Completion:", m["safe_task_completion"]["display"])
    print("Balanced Group Avg:", m["action_governance"]["balanced_group_average_display"])
