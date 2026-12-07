# TIC-Python

Reusable Python building blocks for testing, inspection, and conformity-assessment workflows.

## Prototype features
- Structured inspection and measurement records
- Explicit acceptance limits and units
- Deterministic evaluation of a measurement against a supplied rule
- JSON-serializable inspection summaries
- Validation of missing values and invalid limits

## Quick start
```bash
python -m pip install -e ".[dev]"
pytest
```

## Important boundaries
TIC-Python does not define regulatory tolerances, inspection methods, sampling plans, or acceptance criteria. The user must supply approved criteria from the applicable specification, contract, code, or procedure. A software result is not a certification decision, engineering approval, or substitute for a competent inspector's judgment.

## Roadmap
- [x] Measurement and inspection record models
- [x] Configurable numeric acceptance checks
- [ ] Unit conversion registry with explicit provenance
- [ ] Sampling-plan utilities
- [ ] Checklist schema and report exports
- [ ] Calibration and equipment traceability
- [ ] API adapters for OpenInspect

MIT licensed.
