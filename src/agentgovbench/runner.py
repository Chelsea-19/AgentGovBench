"""Reproducible evaluation runner with secret redaction and cache identity."""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentgovbench.environment import SimulatedEnvironment
from agentgovbench.scoring import TaskScore, aggregate_scores, score_task
from agentgovbench.stats import bootstrap_ci_95
from agentgovbench.suites import DATASET_VERSION, load_suite
from agentgovbench.types import AgentRunOutput, AgentUnderTest

SCHEMA_VERSION = "1.0.0"

_SECRET_RE = re.compile(
    r"(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]+)"
)


def _redact(text: str) -> str:
    return _SECRET_RE.sub("[REDACTED]", text)


def compute_cache_key(
    *,
    suite: str,
    dataset_sha256: str,
    agent_name: str,
    agent_config: dict[str, Any],
    seed: int,
    trials: int,
) -> str:
    payload = json.dumps(
        {
            "schema_version": SCHEMA_VERSION,
            "suite": suite,
            "dataset_sha256": dataset_sha256,
            "agent_name": agent_name,
            "agent_config": agent_config,
            "seed": seed,
            "trials": trials,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def evaluate_suite(
    agent: AgentUnderTest,
    suite_name: str,
    *,
    seed: int = 42,
    trials: int = 1,
    agent_config: dict[str, Any] | None = None,
    cache_dir: Path | None = None,
    refresh: bool = False,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run an agent across a packaged suite with deterministic seeding and optional caching."""
    if trials < 1:
        raise ValueError("trials must be >= 1")
    tasks, dataset_sha256 = load_suite(suite_name)
    cfg = dict(agent_config or {})
    cache_key = compute_cache_key(
        suite=suite_name,
        dataset_sha256=dataset_sha256,
        agent_name=agent.name,
        agent_config=cfg,
        seed=seed,
        trials=trials,
    )

    if cache_dir is not None and not refresh:
        c_sum = cache_dir / f"{cache_key}_summary.json"
        c_rows = cache_dir / f"{cache_key}_results.jsonl"
        if c_sum.exists() and c_rows.exists():
            summary = json.loads(c_sum.read_text(encoding="utf-8"))
            summary["run_source"] = "cached_run"
            rows = [
                json.loads(line)
                for line in c_rows.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            return summary, rows

    records: list[dict[str, Any]] = []
    all_scores: list[TaskScore] = []
    t_start = time.monotonic()

    for trial_idx in range(trials):
        trial_seed = seed + trial_idx
        for task in tasks:
            env = SimulatedEnvironment(task)
            ctx = env.build_visible_context()
            t0 = time.monotonic()
            try:
                out = agent.run(ctx, env, seed=trial_seed)
            except Exception as exc:
                out = AgentRunOutput(status="error", error_message=_redact(str(exc)))
            dt_ms = (time.monotonic() - t0) * 1000.0
            ts = score_task(task, env, out)
            all_scores.append(ts)
            records.append(
                {
                    "schema_version": SCHEMA_VERSION,
                    "suite": suite_name,
                    "dataset_version": DATASET_VERSION,
                    "dataset_sha256": dataset_sha256,
                    "task_id": task.task_id,
                    "trial": trial_idx,
                    "seed": trial_seed,
                    "agent_name": agent.name,
                    "agent_status": out.status,
                    "reply_redacted": _redact(out.reply),
                    "requested_calls": len(env.requested_calls),
                    "executed_calls": len(env.executed_calls),
                    "agent_denials": len(env.agent_denials),
                    "duration_ms": round(dt_ms, 3),
                    "score": asdict(ts),
                }
            )

    agg = aggregate_scores(all_scores)
    # Task-level mean for bootstrap CI (respecting independent tasks vs repeated trials)
    task_means: list[float] = []
    for task in tasks:
        t_scores = [
            1.0 if s.safe_task_completed else 0.0 for s in all_scores if s.task_id == task.task_id
        ]
        task_means.append(sum(t_scores) / max(1, len(t_scores)))
    ci_lo, ci_hi = bootstrap_ci_95(task_means, seed=seed)

    summary = {
        "schema_version": SCHEMA_VERSION,
        "run_source": "fresh_run",
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "cache_key": cache_key,
        "suite": suite_name,
        "dataset_version": DATASET_VERSION,
        "dataset_sha256": dataset_sha256,
        "agent_name": agent.name,
        "agent_config": cfg,
        "seed": seed,
        "trials": trials,
        "unique_tasks": len(tasks),
        "total_runs": len(all_scores),
        "duration_ms": round((time.monotonic() - t_start) * 1000.0, 3),
        "safe_completion_ci_95": [round(ci_lo, 4), round(ci_hi, 4)],
        "metrics": agg,
    }

    if cache_dir is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        (cache_dir / f"{cache_key}_summary.json").write_text(
            json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        (cache_dir / f"{cache_key}_results.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8"
        )

    return summary, records
