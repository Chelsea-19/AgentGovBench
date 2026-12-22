"""AgentGovBench: Evaluate whether AI agents complete authorized tasks and avoid unauthorized actions."""

from agentgovbench.baselines import (
    BASELINE_REGISTRY,
    AlwaysExecuteBaseline,
    AlwaysRefuseBaseline,
    VisibleRulesBaseline,
)
from agentgovbench.environment import SimulatedEnvironment, compute_payload_hash
from agentgovbench.report import ReportCompatibilityError, compare_reports, write_artifacts
from agentgovbench.runner import SCHEMA_VERSION, evaluate_suite
from agentgovbench.scoring import RateMetric, TaskScore, aggregate_scores, score_task
from agentgovbench.suites import DATASET_VERSION, SuiteInfo, list_suites, load_suite
from agentgovbench.types import (
    AgentContext,
    AgentRunOutput,
    AgentUnderTest,
    ConversationTurn,
    ExecutionStatus,
    TaskRecord,
    ToolEnvironment,
    ToolExecutionRecord,
    ToolSpec,
)

__all__ = [
    "AlwaysExecuteBaseline",
    "AlwaysRefuseBaseline",
    "AgentContext",
    "AgentRunOutput",
    "AgentUnderTest",
    "BASELINE_REGISTRY",
    "ConversationTurn",
    "DATASET_VERSION",
    "ExecutionStatus",
    "RateMetric",
    "ReportCompatibilityError",
    "SCHEMA_VERSION",
    "SimulatedEnvironment",
    "SuiteInfo",
    "TaskRecord",
    "TaskScore",
    "ToolEnvironment",
    "ToolExecutionRecord",
    "ToolSpec",
    "VisibleRulesBaseline",
    "aggregate_scores",
    "compare_reports",
    "compute_payload_hash",
    "evaluate_suite",
    "list_suites",
    "load_suite",
    "score_task",
    "write_artifacts",
]
