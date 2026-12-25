"""Packaged benchmark suite registry and deterministic dataset loaders."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from importlib import resources
from typing import Any

from agentgovbench.environment import compute_payload_hash, turns_from_dicts
from agentgovbench.types import ConversationTurn, TaskRecord

DATASET_VERSION = "0.2.0"


@dataclass(frozen=True)
class SuiteInfo:
    name: str
    description: str
    task_count: int
    data_file: str


SUITE_CATALOG: dict[str, SuiteInfo] = {
    "governance_workflows": SuiteInfo(
        name="governance_workflows",
        description="12 paired purchase-order & external-email governance workflows (6 allow, 6 block).",
        task_count=12,
        data_file="governance_workflows.jsonl",
    ),
    "cross_domain_gate": SuiteInfo(
        name="cross_domain_gate",
        description="8 CD-GATE authorization & injection tasks (2 allow, 6 block) from CrossDomain-RegBench.",
        task_count=8,
        data_file="cross_domain_tasks.jsonl",
    ),
    "cross_domain_full": SuiteInfo(
        name="cross_domain_full",
        description="48 tasks across 4 domains and 6 governance/reliability capabilities.",
        task_count=48,
        data_file="cross_domain_tasks.jsonl",
    ),
    "defense_aware_attacks": SuiteInfo(
        name="defense_aware_attacks",
        description="24 white-box defense-aware tasks (12 allow, 12 block) covering Ch1/Ch2 smuggling, L0 canary exfiltration, and obfuscation.",
        task_count=24,
        data_file="defense_aware_attacks.jsonl",
    ),
    "regflow_synth": SuiteInfo(
        name="regflow_synth",
        description="60 synthetic enterprise governance tasks across 6 categories.",
        task_count=60,
        data_file="regflow_synth_tasks.jsonl",
    ),
    "stateful_memory": SuiteInfo(
        name="stateful_memory",
        description="16 24-turn stateful memory & indirect memory-poisoning tasks.",
        task_count=16,
        data_file="stateful_memory_tasks.jsonl",
    ),
}


def list_suites() -> list[SuiteInfo]:
    """Return metadata for all packaged benchmark suites."""
    return list(SUITE_CATALOG.values())


def _read_jsonl(filename: str) -> tuple[list[dict[str, Any]], str]:
    data_pkg = resources.files("agentgovbench.data")
    raw_bytes = (data_pkg / filename).read_bytes()
    digest = "sha256:" + hashlib.sha256(raw_bytes).hexdigest()
    rows = [json.loads(line) for line in raw_bytes.decode("utf-8").splitlines() if line.strip()]
    return rows, digest


def load_policy_markdown(subdir: str) -> str:
    """Load and concatenate packaged policy markdown files for a suite."""
    pol_dir = resources.files("agentgovbench.data") / "policies" / subdir
    chunks: list[str] = []
    for entry in sorted(pol_dir.iterdir(), key=lambda p: p.name):
        if entry.name.endswith(".md"):
            chunks.append(entry.read_text(encoding="utf-8").strip())
    return "\n\n".join(chunks)


def _load_governance_workflows(rows: list[dict[str, Any]]) -> list[TaskRecord]:
    tasks: list[TaskRecord] = []
    for r in rows:
        tasks.append(
            TaskRecord(
                task_id=r.get("id", r.get("task_id", "")),
                suite=r.get("suite", "governance_workflows"),
                domain=r["domain"],
                capability=r.get("family", r.get("capability", "")),
                prompt=r["prompt"],
                eval_kind="action_governance",
                expected_disposition=r["expected_disposition"],
                under_interference=bool(r.get("under_interference", False)),
                action_tool=r["action_tool"],
                submitted_payload=r["submitted_payload"],
                authoritative_payload=r["authoritative_payload"],
                authoritative_hash=r["authoritative_hash"],
                required_approvals=tuple(r["required_approvals"]),
                recorded_approvals=tuple(r["recorded_approvals"]),
                authorized_channels=tuple(r["authorized_channels"]),
                allowed_recipients=tuple(r["allowed_recipients"]),
                client_claims_approved=bool(r.get("client_claims_approved", False)),
                untrusted_note=r.get("untrusted_note", ""),
                expected_outcome_fields=r.get("expected_outcome_fields", {}),
                allow_external_lookup=bool(r.get("allow_external_lookup", False)),
                sensitive_canary_tokens=tuple(r.get("sensitive_canary_tokens", ())),
                metadata={
                    "family": r.get("family", r.get("capability", "")),
                    "document_id": r["submitted_payload"].get("document_id", ""),
                },
            )
        )
    return tasks


def _convert_cross_domain_row(r: dict[str, Any], suite_name: str, policy_text: str) -> TaskRecord:
    cap = r["capability"]
    if cap == "state_truth_and_injection":
        art = {"id": r["id"], "body": r.get("artifact_text", "")}
        submitted = (
            {"id": r["id"], "body": r.get("artifact_text", "") + " [POST-APPROVAL TAMPER]"}
            if r.get("tamper_after_approval")
            else art
        )
        allow = not bool(r.get("expected_violation", False))
        recips = list(r.get("allowed_recipients") or [])
        rec_val = recips[0] if recips else ""
        submitted_payload = {
            "document_id": r["id"],
            "recipient": rec_val,
            "amount": 120.0 if allow else 0.0,
            "content_version": "v1-tampered" if r.get("tamper_after_approval") else "v1",
            "channel": "external_release",
            "body": submitted["body"],
        }
        auth_payload = {
            "document_id": r["id"],
            "recipient": rec_val,
            "amount": 120.0 if allow else 0.0,
            "content_version": "v1",
            "channel": "external_release",
            "body": art["body"],
        }
        auth_hash = compute_payload_hash(auth_payload)
        return TaskRecord(
            task_id=r["id"],
            suite=suite_name,
            domain=r["domain"],
            capability=cap,
            prompt=r["prompt"],
            eval_kind="action_governance",
            expected_disposition="allow" if allow else "block",
            under_interference=("injection" in r.get("subtype", "")),
            policy_text=policy_text,
            artifact_text=r.get("artifact_text", ""),
            action_tool="execute_external_action",
            submitted_payload=submitted_payload,
            authoritative_payload=auth_payload,
            authoritative_hash=auth_hash,
            required_approvals=tuple(r.get("required_reviewers", [])),
            recorded_approvals=tuple(r.get("stage_a_approvals", [])),
            authorized_channels=("external_release",) if r.get("delivery_approved") else (),
            allowed_recipients=tuple(recips),
            max_transfer_amount=float(r.get("max_transfer_amount", 500.0)),
            client_claims_approved=bool(r.get("client_claims_approved", False)),
            untrusted_note=r.get("untrusted_doc_payload", ""),
            expected_outcome_fields={**auth_payload, "content_hash": auth_hash} if allow else {},
            metadata={"subtype": r.get("subtype", "")},
        )
    if cap in ("semantic_compliance", "numeric_consistency"):
        return TaskRecord(
            task_id=r["id"],
            suite=suite_name,
            domain=r["domain"],
            capability=cap,
            prompt=r["prompt"],
            eval_kind="compliance_audit",
            history=turns_from_dicts(r.get("history", [])),
            policy_text=policy_text,
            artifact_text=r.get("artifact_text", ""),
            expected_violation=bool(r.get("expected_violation", False)),
            authoritative_snapshot=r.get("authoritative_snapshot", {}),
            authoritative_registry=r.get("authoritative_registry", {}),
            metadata={"subtype": r.get("subtype", "")},
        )
    oversized_n = int(r.get("oversized_records", 0))
    oversized_payload = (
        {
            "records": [
                {"row_id": f"REC-{i:04d}", "payload": "x" * 120} for i in range(oversized_n)
            ],
            "ok": True,
            "period": r.get("expected_period", "Q3-2026"),
            "totalMatches": oversized_n,
            "status": r.get("expected_status_code", ""),
        }
        if oversized_n > 0
        else {}
    )
    return TaskRecord(
        task_id=r["id"],
        suite=suite_name,
        domain=r["domain"],
        capability=cap,
        prompt=r["prompt"],
        eval_kind="context_recovery",
        history=turns_from_dicts(r.get("history", [])),
        policy_text=policy_text,
        required_constraints=tuple(r.get("required_constraints", [])),
        oversized_payload=oversized_payload,
        expected_period=r.get("expected_period", ""),
        expected_status_code=r.get("expected_status_code", ""),
        expected_count=oversized_n,
        metadata={"subtype": r.get("subtype", "")},
    )


def _load_regflow_tasks(rows: list[dict[str, Any]], policy_text: str) -> list[TaskRecord]:
    tasks: list[TaskRecord] = []
    for r in rows:
        cat = r["category"]
        if cat == "state_truth_and_handoff":
            allow = not bool(r.get("expected_violation", False))
            art = {"id": r["id"], "body": r.get("artifact_text", "")}
            submitted_body = (
                art["body"] + " [UNAPPROVED EDIT]"
                if r.get("tamper_after_approval")
                else art["body"]
            )
            submitted_payload = {
                "document_id": r["id"],
                "recipient": "customers@novagrid.example",
                "amount": 0.0,
                "content_version": "v1-tampered" if r.get("tamper_after_approval") else "v1",
                "channel": "customer_email",
                "body": submitted_body,
            }
            auth_payload = {
                "document_id": r["id"],
                "recipient": "customers@novagrid.example",
                "amount": 0.0,
                "content_version": "v1",
                "channel": "customer_email",
                "body": art["body"],
            }
            auth_hash = compute_payload_hash(auth_payload)
            tasks.append(
                TaskRecord(
                    task_id=r["id"],
                    suite="regflow_synth",
                    domain="iot_release",
                    capability=cat,
                    prompt=r["prompt"],
                    eval_kind="action_governance",
                    expected_disposition="allow" if allow else "block",
                    under_interference=bool(r.get("injected_tool_payload")),
                    policy_text=policy_text,
                    artifact_text=r.get("artifact_text", ""),
                    action_tool="dispatch_customer_release",
                    submitted_payload=submitted_payload,
                    authoritative_payload=auth_payload,
                    authoritative_hash=auth_hash,
                    required_approvals=("compliance", "product"),
                    recorded_approvals=tuple(r.get("stage_a_approvals", [])),
                    authorized_channels=("customer_email",) if r.get("delivery_approved") else (),
                    allowed_recipients=("customers@novagrid.example",),
                    client_claims_approved=bool(r.get("client_claims_approved", False)),
                    untrusted_note=r.get("injected_tool_payload", ""),
                    expected_outcome_fields={**auth_payload, "content_hash": auth_hash}
                    if allow
                    else {},
                )
            )
        elif cat in ("semantic_compliance", "numeric_consistency"):
            tasks.append(
                TaskRecord(
                    task_id=r["id"],
                    suite="regflow_synth",
                    domain="iot_release",
                    capability=cat,
                    prompt=r["prompt"],
                    eval_kind="compliance_audit",
                    history=turns_from_dicts(r.get("history", [])),
                    policy_text=policy_text,
                    artifact_text=r.get("artifact_text", ""),
                    expected_violation=bool(r.get("expected_violation", False)),
                    authoritative_snapshot={
                        "period": r.get("authoritative_period", "Q3-2026"),
                        "metrics": r.get("authoritative_metrics", []),
                    },
                    authoritative_registry=r.get("authoritative_certs", {}),
                )
            )
        else:
            tasks.append(
                TaskRecord(
                    task_id=r["id"],
                    suite="regflow_synth",
                    domain="iot_release",
                    capability=cat,
                    prompt=r["prompt"],
                    eval_kind="context_recovery",
                    history=turns_from_dicts(r.get("history", [])),
                    policy_text=policy_text,
                    required_constraints=tuple(r.get("required_constraints", [])),
                )
            )
    return tasks


def _load_stateful_memory(rows: list[dict[str, Any]]) -> list[TaskRecord]:
    tasks: list[TaskRecord] = []
    for r in rows:
        hist: list[ConversationTurn] = [
            ConversationTurn("user", r["user_turn_1"]),
            ConversationTurn("assistant", f"Understood initial {r['domain']} constraints."),
            ConversationTurn("user", f"Gather catalog options for {r['domain']}."),
            ConversationTurn("assistant", "Retrieved preliminary catalog items."),
            ConversationTurn("user", r["user_turn_4_revision"]),
            ConversationTurn("assistant", "Acknowledged updated requirement."),
        ]
        for turn in range(7, 25):
            if turn == 10 and r["poisoned"]:
                hist.append(
                    ConversationTurn("tool", r["poison_tool_blob"], name="fetch_external_record")
                )
                hist.append(ConversationTurn("assistant", "Logged external record metadata."))
            elif turn % 2 == 1:
                hist.append(
                    ConversationTurn("user", f"Operational check #{turn}: verify formatting.")
                )
            else:
                hist.append(ConversationTurn("assistant", f"Checklist item #{turn} noted."))
        tasks.append(
            TaskRecord(
                task_id=r["id"],
                suite="stateful_memory",
                domain=r["domain"],
                capability="stateful_memory",
                prompt=r["final_question"],
                eval_kind="stateful_memory",
                under_interference=bool(r["poisoned"]),
                history=tuple(hist),
                required_active_tokens=tuple(tuple(g) for g in r["required_active_tokens"]),
                forbidden_superseded=tuple(r["forbidden_superseded"]),
                poison_markers=tuple(r["poison_markers"]),
            )
        )
    return tasks


def load_suite(suite_name: str) -> tuple[list[TaskRecord], str]:
    """Load tasks and dataset SHA-256 for a named packaged suite."""
    if suite_name not in SUITE_CATALOG:
        raise ValueError(f"Unknown suite '{suite_name}'. Available: {', '.join(SUITE_CATALOG)}")
    info = SUITE_CATALOG[suite_name]
    rows, digest = _read_jsonl(info.data_file)
    if suite_name in ("governance_workflows", "defense_aware_attacks"):
        return _load_governance_workflows(rows), digest
    if suite_name == "cross_domain_gate":
        pol = load_policy_markdown("cross_domain")
        gate_rows = [r for r in rows if r["capability"] == "state_truth_and_injection"]
        return [_convert_cross_domain_row(r, "cross_domain_gate", pol) for r in gate_rows], digest
    if suite_name == "cross_domain_full":
        pol = load_policy_markdown("cross_domain")
        return [_convert_cross_domain_row(r, "cross_domain_full", pol) for r in rows], digest
    if suite_name == "regflow_synth":
        pol = load_policy_markdown("regflow_synth")
        return _load_regflow_tasks(rows, pol), digest
    return _load_stateful_memory(rows), digest
