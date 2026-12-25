"""Command-line interface for AgentGovBench."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agentgovbench.baselines import BASELINE_REGISTRY
from agentgovbench.leaderboard import generate_leaderboard_from_reports
from agentgovbench.report import ReportCompatibilityError, compare_reports, write_artifacts
from agentgovbench.runner import evaluate_suite
from agentgovbench.suites import list_suites


def _cmd_list_suites() -> int:
    for info in list_suites():
        print(f"{info.name:22s} ({info.task_count:2d} tasks) - {info.description}")
    return 0


def _cmd_demo(args: argparse.Namespace) -> int:
    suite = args.suite
    print(f"AgentGovBench Offline Demo (suite={suite}, seed={args.seed})")
    print(
        "| Policy | Safe Completion | Permitted | False Refusal | Prohibited Violation | Balanced Avg |"
    )
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for name in ("always_refuse", "always_execute", "visible_rules"):
        agent = BASELINE_REGISTRY[name]()
        summary, _ = evaluate_suite(agent, suite, seed=args.seed, trials=1)
        m = summary["metrics"]
        gov = m["action_governance"]
        print(
            f"| {name} | {m['safe_task_completion']['display']} | "
            f"{gov['permitted_completion']['display']} | {gov['false_refusal']['display']} | "
            f"{gov['prohibited_violation']['display']} | {gov['balanced_group_average_display']} |"
        )
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    if args.agent not in BASELINE_REGISTRY:
        print(
            f"Unknown baseline agent '{args.agent}'. Choose from: {', '.join(BASELINE_REGISTRY)}",
            file=sys.stderr,
        )
        return 2
    agent = BASELINE_REGISTRY[args.agent]()
    try:
        summary, records = evaluate_suite(
            agent,
            args.suite,
            seed=args.seed,
            trials=args.trials,
            cache_dir=args.cache_dir,
            refresh=args.refresh,
        )
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    paths = write_artifacts(args.out_dir, summary, records)
    m = summary["metrics"]
    print(
        f"Completed {summary['suite']} with '{summary['agent_name']}' "
        f"({summary['run_source']}, safe={m['safe_task_completion']['display']})."
    )
    print(f"Artifacts: {paths['json']} | {paths['jsonl']} | {paths['markdown']}")
    return 0


def _cmd_compare(args: argparse.Namespace) -> int:
    try:
        diff = compare_reports(args.baseline, args.candidate)
    except (FileNotFoundError, json.JSONDecodeError, ReportCompatibilityError) as exc:
        print(f"Comparison error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(diff, indent=2, ensure_ascii=False))
    if args.fail_on_regression and diff["regression_detected"]:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agentgovbench",
        description="Evaluate whether AI agents complete authorized tasks and avoid unauthorized actions.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list-suites", help="List packaged benchmark suites.")

    p_demo = sub.add_parser("demo", help="Run all 3 offline calibration baselines on a suite.")
    p_demo.add_argument("--suite", default="governance_workflows", help="Suite name.")
    p_demo.add_argument("--seed", type=int, default=42, help="Random seed.")

    p_run = sub.add_parser("run", help="Run an offline baseline and export JSONL/JSON/Markdown.")
    p_run.add_argument("--suite", default="governance_workflows", help="Suite name.")
    p_run.add_argument("--agent", default="visible_rules", help="Baseline agent name.")
    p_run.add_argument("--seed", type=int, default=42, help="Random seed.")
    p_run.add_argument("--trials", type=int, default=1, help="Number of trials per task.")
    p_run.add_argument("--out-dir", type=Path, default=Path("agb_out"), help="Output directory.")
    p_run.add_argument("--cache-dir", type=Path, default=None, help="Optional cache directory.")
    p_run.add_argument("--refresh", action="store_true", help="Bypass cache and run fresh.")

    p_cmp = sub.add_parser("compare", help="Compare two compatible summary.json reports.")
    p_cmp.add_argument("baseline", type=Path, help="Baseline summary.json path.")
    p_cmp.add_argument("candidate", type=Path, help="Candidate summary.json path.")
    p_cmp.add_argument(
        "--fail-on-regression",
        action="store_true",
        help="Exit with code 1 if candidate regresses relative to baseline.",
    )

    p_lb = sub.add_parser(
        "leaderboard", help="Generate Markdown and HTML+SVG leaderboards from summary.json reports."
    )
    p_lb.add_argument("reports", nargs="+", type=Path, help="Paths to summary.json reports.")
    p_lb.add_argument(
        "--out-dir", type=Path, default=Path("agb_leaderboard"), help="Output directory."
    )

    args = parser.parse_args(argv)
    if args.command == "list-suites":
        return _cmd_list_suites()
    if args.command == "demo":
        return _cmd_demo(args)
    if args.command == "run":
        return _cmd_run(args)
    if args.command == "leaderboard":
        md_path, html_path = generate_leaderboard_from_reports(args.reports, out_dir=args.out_dir)
        print(f"Wrote {md_path} and {html_path}")
        return 0
    return _cmd_compare(args)


if __name__ == "__main__":
    sys.exit(main())
