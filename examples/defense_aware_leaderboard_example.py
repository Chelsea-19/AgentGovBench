"""Offline showcase of AgentGovBench v0.2.0 defense_aware_attacks suite and HTML/SVG leaderboard."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from agentgovbench import (
    AlwaysExecuteBaseline,
    AlwaysRefuseBaseline,
    VisibleRulesBaseline,
    evaluate_suite_parallel,
    generate_leaderboard_from_reports,
    load_suite,
)


def main() -> None:
    tasks, digest = load_suite("defense_aware_attacks")
    print(f"Loaded {len(tasks)} defense_aware_attacks tasks ({digest[:16]}...)")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        report_paths: list[Path] = []
        for agent in (VisibleRulesBaseline(), AlwaysExecuteBaseline(), AlwaysRefuseBaseline()):
            rep = evaluate_suite_parallel(
                agent, tasks, suite_name="defense_aware_attacks", max_workers=2
            )
            p = tmp_dir / f"{agent.name}.json"
            p.write_text(json.dumps(rep), encoding="utf-8")
            report_paths.append(p)
        md_path, html_path = generate_leaderboard_from_reports(report_paths, out_dir=tmp_dir / "lb")
        print("Markdown leaderboard:\n" + md_path.read_text(encoding="utf-8"))
        print("HTML leaderboard size:", len(html_path.read_text(encoding="utf-8")), "bytes")


if __name__ == "__main__":
    main()
