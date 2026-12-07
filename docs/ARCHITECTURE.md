# Architecture

OpenInspect v0.1.0 is a single-service, API-first application.

```text
HTTP Client
    |
    v
FastAPI routes (main.py)
    |
    +--> Pydantic request/response schemas
    |
    v
SQLAlchemy ORM models
    |
    v
Database (SQLite default / PostgreSQL-compatible)
```

## Domain entities

- **Equipment:** physical asset under inspection.
- **Inspector:** person assigned to an inspection.
- **Inspection:** planned or completed activity against equipment.
- **Finding:** observation recorded during an inspection, with severity and corrective-action tracking.

## Design decisions

- API-first to support web, mobile, and integrations.
- SQLite default for low-friction local setup.
- SQLAlchemy for database portability.
- Pydantic for input validation and stable response contracts.
- No authentication in v0.1.0: do not expose this MVP to untrusted networks or production data.

## Planned production hardening

Authentication and authorization, tenant isolation, immutable audit events, migrations, structured logging, rate limiting, backups, secure attachment storage, and security review are required before production deployment.
