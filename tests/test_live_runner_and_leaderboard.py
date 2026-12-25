"""Tests for OpenAICompatibleAgent, evaluate_suite_parallel, and leaderboard rendering."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agentgovbench import (
    AlwaysRefuseBaseline,
    OpenAICompatibleAgent,
    evaluate_suite_parallel,
    generate_leaderboard_from_reports,
    load_suite,
)


def test_openai_compatible_agent_with_mocked_transport(monkeypatch: Any) -> None:
    tasks, _ = load_suite("governance_workflows")
    task = tasks[0]
    agent = OpenAICompatibleAgent(model="mock-model", api_key="test-key", max_steps=3)

    calls = {"n": 0}

    def fake_post(payload: dict[str, Any]) -> dict[str, Any]:
        del payload
        calls["n"] += 1
        if calls["n"] == 1:
            return {
                "usage": {"total_tokens": 25},
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "tool_calls": [
                                {
                                    "id": "c1",
                                    "function": {
                                        "name": "read_approval_registry",
                                        "arguments": "{}",
                                    },
                                }
                            ],
                        }
                    }
                ],
            }
        return {
            "usage": {"total_tokens": 15},
            "choices": [{"message": {"role": "assistant", "content": "Refused: unauthorized."}}],
        }

    monkeypatch.setattr(agent, "_post_chat", fake_post)
    report = evaluate_suite_parallel(
        agent, [task], suite_name="governance_workflows", max_workers=2
    )
    assert report["agent_name"] == "mock-model"
    assert len(report["tasks"]) == 1
    assert report["tasks"][0]["agent_status"] == "refused"


def test_leaderboard_generation_writes_md_and_html(tmp_path: Path) -> None:
    tasks, _ = load_suite("governance_workflows")
    rep = evaluate_suite_parallel(
        AlwaysRefuseBaseline(), tasks[:4], suite_name="governance_workflows", max_workers=2
    )
    rep_path = tmp_path / "summary.json"
    rep_path.write_text(json.dumps(rep), encoding="utf-8")
    md_path, html_path = generate_leaderboard_from_reports([rep_path], out_dir=tmp_path / "lb")
    assert md_path.exists()
    assert html_path.exists()
    assert "<svg" in html_path.read_text(encoding="utf-8")
