# Third-Party Notices and Benchmark Attribution

`agentgovbench` has zero mandatory third-party runtime dependencies.

## Synthetic Benchmarks Included in This Package
- `governance_workflows` (12 paired purchase-order and external-email tasks): original synthetic benchmark created for `agentgovbench` using fictional entities (`novagrid.example`, `northstar-parts.example`).
- `cross_domain_tasks` (48 tasks) and `regflow_synth` (60 tasks): original synthetic benchmarks migrated from the predecessor `taintfish-harness` research codebase (MIT License).
- `stateful_memory` (16 24-turn tasks): original synthetic benchmark migrated from `taintfish-harness` (MIT License).

## Optional External Benchmark References
`agentgovbench.external` documents optional manifest metadata and interface stubs for external research benchmarks. External benchmark datasets and packages are **not** bundled in this repository and no official affiliation or endorsement is implied:

- **AgentDojo** (ETH Zurich, MIT License) — optional live integration via `pip install agentgovbench[agentdojo]`.
- **tau-bench / tau2-bench** (Sierra, MIT License) — interface-style reference only.
- **STATE-Bench** (Microsoft, MIT License) — interface-style reference only.
