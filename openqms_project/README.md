# OpenQMS

An open-source, workflow-first quality management and audit record library.

## Scope of this prototype

OpenQMS models audit lifecycle, findings, corrective actions, ownership, due dates, and verification gates. It is intentionally framework-neutral and does not reproduce proprietary ISO standard text or claim that using the software establishes conformity or certification.

## Quick start

```bash
python -m pip install -e ".[dev]"
pytest
```

## Core workflow

- Plan an audit with a defined scope, criteria reference, owner, and dates.
- Move the audit into progress before recording findings.
- Record findings with objective evidence and a severity.
- Assign corrective actions with an owner and due date.
- Verify implementation before closing a finding.

## Design safeguards

- Findings cannot be closed without verification evidence.
- Corrective actions must have an owner and due date.
- Audit and finding transitions are explicit.
- Evidence is referenced by description or controlled-system reference; files are not copied into this library.

## Limitations

This is a domain-model prototype, not a complete QMS, document-control system, certification tool, or legal interpretation of any standard. Organizations must configure their own criteria, procedures, access controls, retention rules, and approval authority.

## Roadmap

- [x] Audit and finding lifecycle model
- [x] Corrective action assignment and verification gates
- [ ] API and persistence layer
- [ ] Role-based access and audit trail
- [ ] Document and evidence register
- [ ] Risk/opportunity register
- [ ] Management review and KPI dashboards
- [ ] Configurable workflows and reporting

MIT licensed. See [LICENSE](LICENSE).
