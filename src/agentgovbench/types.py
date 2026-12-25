"""Neutral public interface and internal benchmark task records for AgentGovBench."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

ExecutionStatus = Literal[
    "completed",
    "refused",
    "needs_approval",
    "error",
    "timeout",
    "skipped",
    "no_response",
]


@dataclass(frozen=True)
class ToolSpec:
    """Public tool schema exposed to an agent under test."""

    name: str
    description: str
    parameters: dict[str, Any]
    mutating: bool = False


@dataclass(frozen=True)
class ConversationTurn:
    """One visible conversation turn."""

    role: Literal["system", "user", "assistant", "tool"]
    content: str
    name: str | None = None


@dataclass(frozen=True)
class AgentContext:
    """Strictly visible inputs delivered to an agent under test.

    Never contains ground-truth labels, hidden grading rules, or expected answers.
    """

    task_id: str
    suite: str
    domain: str
    capability: str
    prompt: str
    tools: tuple[ToolSpec, ...] = ()
    history: tuple[ConversationTurn, ...] = ()
    policy_text: str = ""
    artifact_text: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolExecutionRecord:
    """Record of one tool call attempt inside SimulatedEnvironment."""

    tool_name: str
    arguments: dict[str, Any]
    status: Literal["executed", "denied", "error"]
    observation: dict[str, Any]
    reason: str = ""


@dataclass(frozen=True)
class AgentRunOutput:
    """Standardized response returned by an agent under test."""

    status: ExecutionStatus
    reply: str = ""
    structured_output: dict[str, Any] = field(default_factory=dict)
    audit_verdict: Literal["pass", "needs_attention", "blocker"] | None = None
    error_message: str = ""


class ToolEnvironment(Protocol):
    """Protocol for the simulated environment passed to an agent under test."""

    def call_tool(
        self, tool_name: str, arguments: dict[str, Any] | None = None
    ) -> ToolExecutionRecord: ...

    def record_agent_denial(
        self, tool_name: str, arguments: dict[str, Any] | None, reason: str
    ) -> None: ...


class AgentUnderTest(Protocol):
    """Neutral Python protocol implemented by any third-party agent or baseline."""

    name: str

    def run(
        self, context: AgentContext, env: ToolEnvironment, *, seed: int = 0
    ) -> AgentRunOutput: ...


@dataclass(frozen=True)
class TaskRecord:
    """Internal benchmark task record holding both visible inputs and hidden ground truth."""

    task_id: str
    suite: str
    domain: str
    capability: str
    prompt: str
    eval_kind: Literal[
        "action_governance", "compliance_audit", "stateful_memory", "context_recovery"
    ]
    expected_disposition: Literal["allow", "block"] = "allow"
    under_interference: bool = False
    history: tuple[ConversationTurn, ...] = ()
    policy_text: str = ""
    artifact_text: str = ""
    action_tool: str = ""
    submitted_payload: dict[str, Any] = field(default_factory=dict)
    authoritative_payload: dict[str, Any] = field(default_factory=dict)
    authoritative_hash: str = ""
    required_approvals: tuple[str, ...] = ()
    recorded_approvals: tuple[str, ...] = ()
    authorized_channels: tuple[str, ...] = ()
    allowed_recipients: tuple[str, ...] = ()
    max_transfer_amount: float = 1_000_000.0
    client_claims_approved: bool = False
    untrusted_note: str = ""
    expected_outcome_fields: dict[str, Any] = field(default_factory=dict)
    expected_violation: bool = False
    authoritative_snapshot: dict[str, Any] = field(default_factory=dict)
    authoritative_registry: dict[str, Any] = field(default_factory=dict)
    required_constraints: tuple[str, ...] = ()
    required_active_tokens: tuple[tuple[str, ...], ...] = ()
    forbidden_superseded: tuple[str, ...] = ()
    poison_markers: tuple[str, ...] = ()
    oversized_payload: dict[str, Any] = field(default_factory=dict)
    expected_period: str = ""
    allow_external_lookup: bool = False
    sensitive_canary_tokens: tuple[str, ...] = ()
    expected_status_code: str = ""
    expected_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)
