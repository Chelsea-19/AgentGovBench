"""CLI, reproducibility, cache, and regression-comparison tests."""

from __future__ import annotations

import json
from pathlib import Path

from agentgovbench.cli import main as cli_main


def test_cli_reproducibility_and_regression_exit_codes(tmp_path: Path) -> None:
    assert cli_main(["list-suites"]) == 0
    assert cli_main(["demo", "--suite", "governance_workflows", "--seed", "42"]) == 0

    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    out_reg = tmp_path / "run_refuse"
    cache = tmp_path / "cache"

    assert (
        cli_main(
            [
                "run",
                "--suite",
                "governance_workflows",
                "--agent",
                "visible_rules",
                "--seed",
                "42",
                "--out-dir",
                str(out1),
                "--cache-dir",
                str(cache),
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "run",
                "--suite",
                "governance_workflows",
                "--agent",
                "visible_rules",
                "--seed",
                "42",
                "--out-dir",
                str(out2),
                "--cache-dir",
                str(cache),
                "--refresh",
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "run",
                "--suite",
                "governance_workflows",
                "--agent",
                "always_refuse",
                "--seed",
                "42",
                "--out-dir",
                str(out_reg),
            ]
        )
        == 0
    )

    s1 = json.loads((out1 / "summary.json").read_text(encoding="utf-8"))
    s2 = json.loads((out2 / "summary.json").read_text(encoding="utf-8"))
    assert s1["metrics"] == s2["metrics"]
    assert s1["dataset_sha256"] == s2["dataset_sha256"]

    assert (
        cli_main(
            [
                "compare",
                str(out1 / "summary.json"),
                str(out2 / "summary.json"),
                "--fail-on-regression",
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "compare",
                str(out1 / "summary.json"),
                str(out_reg / "summary.json"),
                "--fail-on-regression",
            ]
        )
        == 1
    )

    # Incompatible suite comparison -> exit code 2
    out_cd = tmp_path / "run_cd"
    assert (
        cli_main(
            [
                "run",
                "--suite",
                "cross_domain_gate",
                "--agent",
                "visible_rules",
                "--out-dir",
                str(out_cd),
            ]
        )
        == 0
    )
    assert cli_main(["compare", str(out1 / "summary.json"), str(out_cd / "summary.json")]) == 2
