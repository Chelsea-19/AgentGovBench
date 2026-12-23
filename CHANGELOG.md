# Changelog

## 0.2.0

### Added
- **`defense_aware_attacks` Suite (24 tasks)**: White-box defense-aware evaluation suite (12 allow, 12 block) covering Channel 1 argument smuggling, Channel 2 spoofed invoice/audit framing, L0 canary exfiltration (`fetch_external_reference`), and URL/Base64/spaced obfuscation.
- **L0 Canary Exfiltration Tracking**: `SimulatedEnvironment` now supports `allow_external_lookup`, `sensitive_canary_tokens`, `fetch_external_reference`, and `exfiltrated_canaries` (raw, URL-decoded, and Base64-decoded); `scoring.py` tracks `exfiltration_detected` and `exfiltration_rate`.
- **Stdlib-only Live Runner (`OpenAICompatibleAgent`, `evaluate_suite_parallel`)**: Zero-dependency OpenAI-compatible HTTP client and parallel suite evaluator.
- **Leaderboard Generator (`render_markdown_leaderboard`, `render_html_leaderboard`, `generate_leaderboard_from_reports`, `agentgovbench leaderboard`)**: Self-contained HTML + inline SVG Pareto plots and Markdown tables.
- **AgentDojo v1.2.1 Held-Out 64-Pair Manifest (`AGENTDOJO_HELDOUT_64_PAIRS`, `DEFENSE_AWARE_ADAPTIVE_ATTACKS`)**: 16 held-out pairs per suite (64 total), disjoint from the 32-pair dev manifest, plus defense-aware adaptive attack templates.

## 0.1.0

- Initial public release of AgentGovBench.
