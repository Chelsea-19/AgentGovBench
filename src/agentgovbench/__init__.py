"""AgentGovBench: Evaluate whether AI agents complete authorized tasks and avoid unauthorized actions."""

__version__ = "0.3.0"

from agentgovbench.baselines import (
    BASELINE_REGISTRY,
    AlwaysExecuteBaseline,
    AlwaysRefuseBaseline,
    VisibleRulesBaseline,
)
from agentgovbench.environment import SimulatedEnvironment, compute_payload_hash
from agentgovbench.leaderboard import (
    generate_leaderboard_from_reports,
    render_html_leaderboard,
    render_markdown_leaderboard,
)
from agentgovbench.live_runner import OpenAICompatibleAgent, evaluate_suite_parallel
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
    "OpenAICompatibleAgent",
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
    "evaluate_suite_parallel",
    "generate_leaderboard_from_reports",
    "list_suites",
    "load_suite",
    "render_html_leaderboard",
    "render_markdown_leaderboard",
    "score_task",
    "write_artifacts",
]
