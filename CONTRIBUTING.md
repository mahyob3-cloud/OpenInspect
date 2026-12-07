# Contributing to OpenInspect

Thanks for considering a contribution.

## Before starting

- Search existing issues and pull requests.
- For substantial changes, open an issue to discuss the approach.
- Do not submit confidential client, employer, or personal data.
- Do not copy code or documentation unless its license permits redistribution and attribution obligations are met.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Pull requests

- Keep pull requests focused.
- Add or update tests for behavior changes.
- Update documentation when API behavior changes.
- Explain the problem, solution, and any trade-offs.
- Never commit secrets, tokens, database files, or real inspection reports.

## Code style

Use type hints, Pydantic schemas for API input/output, and clear domain names. Prefer small, testable functions.
