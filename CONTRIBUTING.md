# Contributing to AgentGovBench

Thank you for contributing to `agentgovbench`.

## Development Setup

```bash
python -m venv .venv
.venv/Scripts/activate  # Windows (or source .venv/bin/activate on Linux/macOS)
pip install -e ".[dev]"
```

## Quality Checks

Before opening a pull request, please run:

```bash
ruff format --check src tests examples
ruff check src tests examples
mypy src tests
pytest -v
python scripts/check_clean_room.py
```

## Guidelines
- Keep core `agentgovbench` free of mandatory third-party dependencies.
- Never bundle proprietary data, internal domains, personal paths, or external benchmark datasets without verified licenses.
- Maintain strict separation between `AgentContext` (visible inputs) and `TaskRecord` (ground truth).
