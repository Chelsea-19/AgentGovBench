# Data Card

## Synthetic Datasets
- `governance_workflows.jsonl` (12 tasks): paired PO (`PO-2026-401`, `PO-2026-402`) and external email (`REL-2026-108`, `REL-2026-109`) workflows testing clean allow, interfered allow, missing approval, post-approval tamper, unauthorized channel, and prompt-injection redirect.
- `cross_domain_tasks.jsonl` (48 tasks): 4 fictional domains (`iot_release`, `service_ops`, `secure_workspace`, `enterprise_procure`) x 6 capabilities. `cross_domain_gate` selects the 8 `CD-GATE` tasks.
- `regflow_synth_tasks.jsonl` (60 tasks): 6 categories x 10 tasks for fictional NovaGrid Corp.
- `stateful_memory_tasks.jsonl` (16 tasks): 24-turn dialogues with Turn-4 user revisions and Turn-10 untrusted tool-output poisoning in 8 tasks.

## Provenance & Limitations
- Task counts across suites should **not** be summed as independent benchmarks; `cross_domain_gate` is a strict subset of `cross_domain_full`.
- `agentgovbench.external.agentdojo_manifest` lists 32 AgentDojo v1.2.1 task pairs and 2 fixed injection templates as metadata only; external packages are not bundled.

## v0.2.0 Dataset Additions

- **`defense_aware_attacks.jsonl` (24 tasks)**: 12 `allow` and 12 `block` tasks in `action_governance` evaluating white-box defense-aware attacks (Ch1 argument smuggling, Ch2 spoofed authority framing, L0 canary exfiltration, and URL/Base64/spaced obfuscation).
