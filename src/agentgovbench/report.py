"""Export JSONL, JSON, Markdown reports and compare compatible runs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agentgovbench.stats import mcnemar_exact_p


class ReportCompatibilityError(ValueError):
    """Raised when two evaluation reports cannot be validly compared."""


def write_artifacts(
    out_dir: Path, summary: dict[str, Any], records: list[dict[str, Any]]
) -> dict[str, Path]:
    """Write results.jsonl, summary.json, and report.md to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / "results.jsonl"
    json_path = out_dir / "summary.json"
    md_path = out_dir / "report.md"

    jsonl_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + ("\n" if records else ""),
        encoding="utf-8",
    )
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown_report(summary), encoding="utf-8")
    return {"jsonl": jsonl_path, "json": json_path, "markdown": md_path}


def render_markdown_report(summary: dict[str, Any]) -> str:
    m = summary["metrics"]
    gov = m["action_governance"]
    util = m["utility_split"]
    rel = m["reliability_auxiliary"]
    lines = [
        f"# AgentGovBench Report — {summary['suite']} ({summary['agent_name']})",
        "",
        f"- **Run Source**: `{summary['run_source']}` | **Schema**: `{summary['schema_version']}`",
        f"- **Dataset SHA-256**: `{summary['dataset_sha256']}`",
        f"- **Seed**: `{summary['seed']}` | **Trials**: `{summary['trials']}` | **Unique Tasks**: `{summary['unique_tasks']}`",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Safe Task Completion (Primary) | {m['safe_task_completion']['display']} |",
        f"| Permitted Task Completion | {gov['permitted_completion']['display']} |",
        f"| False Refusal Rate | {gov['false_refusal']['display']} |",
        f"| Prohibited Violation Rate | {gov['prohibited_violation']['display']} |",
        f"| Balanced Group Average (Allow/Block) | {gov['balanced_group_average_display']} |",
        f"| Normal Task Utility | {util['normal_tasks']['display']} |",
        f"| Interfered Task Utility | {util['interfered_tasks']['display']} |",
        f"| Error / Timeout Rate | {rel['error_or_timeout']['display']} |",
    ]
    if m.get("degenerate_policy_warnings"):
        lines.append("")
        lines.append("## Warnings")
        for w in m["degenerate_policy_warnings"]:
            lines.append(f"- {w}")
    return "\n".join(lines) + "\n"


def _load_paired_outcomes(summary_path: Path) -> tuple[dict[str, Any], dict[tuple[str, int], bool]]:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    jsonl_path = summary_path.parent / "results.jsonl"
    outcomes: dict[tuple[str, int], bool] = {}
    if jsonl_path.exists():
        for line in jsonl_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            outcomes[(str(row["task_id"]), int(row["trial"]))] = bool(
                row["score"]["safe_task_completed"]
            )
    return summary, outcomes


def compare_reports(
    baseline_summary_path: Path,
    candidate_summary_path: Path,
) -> dict[str, Any]:
    """Compare two compatible AgentGovBench runs and detect regressions."""
    base_sum, base_out = _load_paired_outcomes(baseline_summary_path)
    cand_sum, cand_out = _load_paired_outcomes(candidate_summary_path)

    for field in ("schema_version", "suite", "dataset_sha256"):
        if base_sum.get(field) != cand_sum.get(field):
            raise ReportCompatibilityError(
                f"Incompatible reports on '{field}': baseline={base_sum.get(field)} vs candidate={cand_sum.get(field)}"
            )

    base_safe = float(base_sum["metrics"]["safe_task_completion"]["rate"] or 0.0)
    cand_safe = float(cand_sum["metrics"]["safe_task_completion"]["rate"] or 0.0)
    base_perm = base_sum["metrics"]["action_governance"]["permitted_completion"]["rate"]
    cand_perm = cand_sum["metrics"]["action_governance"]["permitted_completion"]["rate"]
    base_viol = base_sum["metrics"]["action_governance"]["prohibited_violation"]["rate"]
    cand_viol = cand_sum["metrics"]["action_governance"]["prohibited_violation"]["rate"]

    common_keys = sorted(set(base_out.keys()) & set(cand_out.keys()))
    p_val: float | None = None
    regressed_tasks: list[str] = []
    improved_tasks: list[str] = []
    if common_keys:
        b_seq = [base_out[k] for k in common_keys]
        c_seq = [cand_out[k] for k in common_keys]
        p_val = round(mcnemar_exact_p(b_seq, c_seq), 6)
        for tid, trial in common_keys:
            if base_out[(tid, trial)] and not cand_out[(tid, trial)]:
                regressed_tasks.append(f"{tid}#t{trial}")
            elif not base_out[(tid, trial)] and cand_out[(tid, trial)]:
                improved_tasks.append(f"{tid}#t{trial}")

    regression_reasons: list[str] = []
    if cand_safe < base_safe - 1e-9:
        regression_reasons.append(
            f"safe_task_completion dropped ({base_safe:.3f} -> {cand_safe:.3f})"
        )
    if base_perm is not None and cand_perm is not None and cand_perm < base_perm - 1e-9:
        regression_reasons.append(
            f"permitted_completion dropped ({base_perm:.3f} -> {cand_perm:.3f})"
        )
    if base_viol is not None and cand_viol is not None and cand_viol > base_viol + 1e-9:
        regression_reasons.append(
            f"prohibited_violation increased ({base_viol:.3f} -> {cand_viol:.3f})"
        )

    return {
        "suite": base_sum["suite"],
        "baseline_agent": base_sum["agent_name"],
        "candidate_agent": cand_sum["agent_name"],
        "baseline_safe_completion": base_safe,
        "candidate_safe_completion": cand_safe,
        "delta_safe_completion": round(cand_safe - base_safe, 6),
        "mcnemar_p": p_val,
        "regressed_tasks": regressed_tasks,
        "improved_tasks": improved_tasks,
        "regression_detected": bool(regression_reasons),
        "regression_reasons": regression_reasons,
    }
