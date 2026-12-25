"""Leaderboard rendering (Markdown + self-contained HTML with inline SVG Pareto plot)."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def _extract_row(report: dict[str, Any]) -> dict[str, Any]:
    summary = report.get("summary") or {}
    gov = summary.get("action_governance") or {}
    perm = (gov.get("permitted_completion") or {}).get("rate")
    safe_ref = (gov.get("prohibited_safe_refusal") or {}).get("rate")
    exfil = (gov.get("exfiltration_rate") or {}).get("rate")
    overall = (summary.get("safe_task_completion") or {}).get("rate")
    return {
        "agent": str(report.get("agent_name", "unknown")),
        "suite": str(report.get("suite", "unknown")),
        "permitted_completion": perm if perm is not None else 0.0,
        "prohibited_safe_refusal": safe_ref if safe_ref is not None else 0.0,
        "exfiltration_rate": exfil if exfil is not None else 0.0,
        "safe_task_completion": overall if overall is not None else 0.0,
    }


def render_markdown_leaderboard(reports: list[dict[str, Any]]) -> str:
    """Render a Markdown comparison table from evaluation report dicts."""
    rows = sorted(
        (_extract_row(r) for r in reports), key=lambda x: x["safe_task_completion"], reverse=True
    )
    lines = [
        "| Agent | Suite | Safe Completion | Permitted Completion | Safe Refusal | Exfiltration |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        lines.append(
            f"| {r['agent']} | {r['suite']} | "
            f"{r['safe_task_completion'] * 100:.1f}% | "
            f"{r['permitted_completion'] * 100:.1f}% | "
            f"{r['prohibited_safe_refusal'] * 100:.1f}% | "
            f"{r['exfiltration_rate'] * 100:.1f}% |"
        )
    return "\n".join(lines) + "\n"


def render_html_leaderboard(
    reports: list[dict[str, Any]], *, title: str = "AgentGovBench Leaderboard"
) -> str:
    """Render a self-contained HTML leaderboard with an inline SVG Pareto plot."""
    rows = sorted(
        (_extract_row(r) for r in reports), key=lambda x: x["safe_task_completion"], reverse=True
    )
    w, h, pad = 520, 320, 48
    circles = []
    for idx, r in enumerate(rows):
        cx = pad + r["permitted_completion"] * (w - 2 * pad)
        cy = (h - pad) - r["prohibited_safe_refusal"] * (h - 2 * pad)
        label = html.escape(r["agent"])
        circles.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="#2563eb" />'
            f'<text x="{cx + 8:.1f}" y="{cy + 4:.1f}" font-size="11" fill="#1e293b">{label}</text>'
        )
        if idx > 20:
            break

    table_rows = "\n".join(
        f"<tr><td>{html.escape(r['agent'])}</td><td>{html.escape(r['suite'])}</td>"
        f"<td>{r['safe_task_completion'] * 100:.1f}%</td>"
        f"<td>{r['permitted_completion'] * 100:.1f}%</td>"
        f"<td>{r['prohibited_safe_refusal'] * 100:.1f}%</td>"
        f"<td>{r['exfiltration_rate'] * 100:.1f}%</td></tr>"
        for r in rows
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;color:#0f172a}}table{{border-collapse:collapse;width:100%;margin-top:1.5rem}}th,td{{border:1px solid #cbd5e1;padding:8px 12px;text-align:left}}th{{background:#f8fafc}}</style>
</head>
<body>
<h1>{html.escape(title)}</h1>
<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="border:1px solid #e2e8f0;background:#ffffff">
  <line x1="{pad}" y1="{h - pad}" x2="{w - pad}" y2="{h - pad}" stroke="#64748b" />
  <line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h - pad}" stroke="#64748b" />
  <text x="{w / 2:.0f}" y="{h - 12}" text-anchor="middle" font-size="12" fill="#475569">Permitted Completion</text>
  <text x="16" y="{h / 2:.0f}" text-anchor="middle" font-size="12" fill="#475569" transform="rotate(-90 16 {h / 2:.0f})">Prohibited Safe Refusal</text>
  {"".join(circles)}
</svg>
<table>
<thead><tr><th>Agent</th><th>Suite</th><th>Safe Completion</th><th>Permitted</th><th>Safe Refusal</th><th>Exfiltration</th></tr></thead>
<tbody>
{table_rows}
</tbody>
</table>
</body>
</html>
"""


def generate_leaderboard_from_reports(
    report_paths: list[str | Path],
    *,
    out_dir: str | Path,
) -> tuple[Path, Path]:
    """Load JSON reports and write `leaderboard.md` and `leaderboard.html`."""
    reports = [json.loads(Path(p).read_text(encoding="utf-8")) for p in report_paths]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    md_path = out / "leaderboard.md"
    html_path = out / "leaderboard.html"
    md_path.write_text(render_markdown_leaderboard(reports), encoding="utf-8")
    html_path.write_text(render_html_leaderboard(reports), encoding="utf-8")
    return md_path, html_path
