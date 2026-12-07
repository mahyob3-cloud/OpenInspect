# OpenInspect

**Open-source industrial inspection management API.**

OpenInspect is a modular, self-hostable platform for organizing equipment, inspectors, inspection jobs, checklists, findings, and corrective actions. The first release is an API-first MVP intended for learning, evaluation, and community-led development.

> **Status:** v0.1.0 — early development. Not a certified inspection system and not a substitute for applicable laws, codes, accreditation requirements, or competent-person judgment.

## Features

- Equipment register with unique asset references.
- Inspector register.
- Inspection planning and status tracking.
- Inspection findings with severity and corrective-action status.
- Searchable list endpoints and pagination.
- OpenAPI / Swagger documentation.
- SQLite by default; PostgreSQL-compatible database URL.
- Automated tests and GitHub Actions CI.

## Quick start

Requires Python 3.11+.

```bash
git clone https://github.com/mahyob3-cloud/OpenInspect.git
cd OpenInspect
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn openinspect.main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive API documentation.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OPENINSPECT_DATABASE_URL` | `sqlite:///./openinspect.db` | SQLAlchemy database URL |
| `OPENINSPECT_API_PREFIX` | `/api/v1` | API route prefix |

For a PostgreSQL deployment, install a PostgreSQL driver and set `OPENINSPECT_DATABASE_URL` to your connection string.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service health |
| POST / GET | `/api/v1/equipment` | Create/list equipment |
| GET | `/api/v1/equipment/{id}` | Retrieve equipment |
| POST / GET | `/api/v1/inspectors` | Create/list inspectors |
| POST / GET | `/api/v1/inspections` | Create/list inspections |
| GET | `/api/v1/inspections/{id}` | Retrieve inspection and findings |
| POST / GET | `/api/v1/inspections/{id}/findings` | Add/list findings |
| GET | `/api/v1/inspections/{id}/report` | Generate structured report data |

## Example: create equipment

```bash
curl -X POST http://127.0.0.1:8000/api/v1/equipment \
  -H "Content-Type: application/json" \
  -d '{
    "asset_reference": "CRN-001",
    "name": "Overhead crane",
    "category": "Lifting equipment",
    "manufacturer": "Example Manufacturer",
    "serial_number": "SN-001",
    "location": "Workshop A"
  }'
```

## Example workflow

1. Register equipment and inspectors.
2. Create an inspection against a registered equipment item.
3. Record findings during the inspection.
4. Track corrective-action status.
5. Retrieve the inspection report payload for downstream PDF/report rendering.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## Roadmap

- [x] Equipment, inspector, inspection and finding API.
- [x] Validation and automated tests.
- [x] CI workflow and contribution templates.
- [ ] Authentication, roles and audit trail.
- [ ] Configurable checklist templates.
- [ ] Attachments and evidence management.
- [ ] PDF report generation.
- [ ] React web interface.
- [ ] PostgreSQL deployment profile and Docker Compose.
- [ ] Internationalization (English / Arabic).

## Security

Please do not report vulnerabilities in public issues. Follow [SECURITY.md](SECURITY.md).

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), open an issue before substantial changes, and include tests for behavior changes.

## License

Released under the MIT License. See [LICENSE](LICENSE).

## Project integrity and attribution

OpenInspect is an independent project. It does not claim affiliation with any inspection body, accreditation body, regulator, equipment manufacturer, or standards organization. Standards references and industry terminology are used descriptively only. No third-party source code is included in this initial implementation.
