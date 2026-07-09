# LogWächter Lite

LogWächter Lite is a small defensive security learning and portfolio project for
analyzing uploaded web application logs. It validates CSV or JSON files, stores valid
events, applies simple detection rules, and presents reviewable alerts in a dashboard.

LogWächter Lite is inspired by basic SIEM workflows. It is not intended to replace a
production security monitoring platform.

This project analyzes uploaded demo application logs using simple, explainable
detection rules. It does not scan external systems, exploit vulnerabilities, or
perform automated blocking.

## Problem and use case

Application logs contain useful security signals, but raw rows are difficult to review.
This project demonstrates a small end-to-end workflow: safe file ingestion, validation,
rule-based analysis, risk scoring, ownership checks, API development, testing,
containers, and CI.

## Features

- Register, sign in, and JWT-protected API access
- CSV and JSON uploads up to 5 MB
- Independent valid/invalid row counts
- Synthetic demo import using reserved IP ranges
- Six deterministic detection rules
- Risk scores from 0 to 100 and LOW/MEDIUM/HIGH severity
- Event filters and pagination
- Alert filters, details, related events, and status review
- Dashboard counts, recent alerts, top source IPs, and 24-hour activity
- Per-user ownership isolation
- Alembic migrations, Docker Compose, automated tests, and CI

## Tech stack and dependency choices

The frontend uses React and TypeScript for typed UI components, Vite for a small build
setup, React Router for page navigation, and Tailwind CSS for a responsive design
system. No chart library is required; the small activity chart uses CSS.

The backend uses FastAPI for the HTTP API, Pydantic for validation,
SQLAlchemy 2 for database access, Alembic for migrations, PostgreSQL for runtime
storage, `pwdlib` with Argon2 for password hashes, PyJWT for access tokens, and
`python-multipart` for uploads. Ruff handles linting and formatting; Pytest and httpx
exercise the API and detection engine.

## Architecture

```text
React UI (Nginx) -> FastAPI -> PostgreSQL
                         |
                  upload parser
                         |
                  detection engine -> alerts
```

More detail: [docs/architecture.md](docs/architecture.md).

## Detection and risk scoring

The rules cover repeated failed logins, unauthorized access, repeated 404 responses,
high request volume, tool-like user agents, and one username appearing from multiple
IP addresses. Risk scores are clamped to 0–100:

- 0–29: LOW
- 30–69: MEDIUM
- 70–100: HIGH

Exact thresholds, contributions, and false-positive notes are in
[docs/detection-rules.md](docs/detection-rules.md).

## Data model

- `User`: account and password hash
- `LogImport`: source filename and validation counts
- `LogEvent`: normalized valid event linked to its owner and import
- `DetectionRule`: read-only rule metadata
- `SecurityAlert`: rule match, score, severity, time range, and review status

Indexes cover frequent timestamp, IP, event type, HTTP status, severity, source, and
creation-time filters.

## API endpoints

| Area | Endpoints |
| --- | --- |
| Health | `GET /api/health` |
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` |
| Imports | `POST /api/imports/upload`, `POST /api/imports/demo`, `GET /api/imports`, `GET /api/imports/{id}` |
| Events | `GET /api/events`, `GET /api/events/{id}` |
| Alerts | `GET /api/alerts`, `GET /api/alerts/{id}`, `PATCH /api/alerts/{id}/status` |
| Dashboard | `GET /api/dashboard/summary` |
| Rules | `GET /api/detection-rules` |

FastAPI exposes interactive local API documentation at `http://localhost:8000/docs`.

## Sample log format

See [docs/sample-log-format.md](docs/sample-log-format.md) and
[examples/sample-logs.csv](examples/sample-logs.csv). Examples contain only synthetic
identities and documentation-only IP addresses.

## Docker setup

Prerequisites: Docker with Compose support. Copy the example configuration and replace
the placeholder values before any shared deployment:

```bash
cp .env.example .env
docker compose up --build
```

Open `http://localhost:5173`. The API is available on
`http://localhost:8000/api/health`.

Apply migrations manually when needed:

```bash
docker compose exec backend alembic upgrade head
```

## Local setup

Backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend in another terminal:

```bash
cd frontend
npm install
npm run dev
```

## Environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy database connection |
| `JWT_SECRET` | JWT signing secret; replace every example value |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `MAX_UPLOAD_BYTES` | Upload byte limit; default 5 MB |
| `DEMO_USER_PASSWORD` | Password used only by the optional seed command |
| `VITE_API_URL` | Frontend API base URL |

Real `.env` files are ignored. Only `.env.example` files belong in Git.

## Demo data

After the containers are running:

```bash
docker compose exec backend python -m scripts.seed_demo
```

This creates or reuses `demo@logwaechter.local`. Set `DEMO_USER_PASSWORD` in your local
`.env`; no working demo password is stored in the repository. An authenticated user
can instead select **Load demo data** on the import page.

## Testing and quality checks

```bash
cd backend
ruff check .
ruff format --check .
pytest

cd ../frontend
npm run lint
npm run build
```

The backend tests use an isolated in-memory database and cover authentication, upload
validation, detection thresholds, scoring, dashboard results, status updates, and
cross-user access isolation.

## Security notes and limitations

Implemented controls and tradeoffs are documented in
[docs/security.md](docs/security.md). Important limitations:

- This is not a real-time SIEM and has no agent or streaming pipeline.
- Rule-based alerts can produce false positives.
- The application does not automatically block addresses.
- Analysis is file-import based.
- Authentication omits production features such as MFA, token revocation, refresh
  rotation, account recovery, and login rate limiting.
- Local-storage JWT handling keeps the learning project understandable. A production
  design should prefer carefully configured secure HTTP-only cookies and appropriate
  CSRF protection.

Do not upload real personal, customer, or company logs to a public demo.

## What I learned

This project connects file validation, relational ownership, time-window detection,
bounded risk scoring, API tests, a typed frontend, database migrations, containers,
and CI in one explainable workflow. The rules also demonstrate why defensive tools
must communicate uncertainty instead of declaring every unusual event an attack.

## Future improvements

- Refresh-token rotation and secure cookie authentication
- Login and upload rate limiting
- Import deduplication and background processing for larger safe datasets
- Additional rule tuning and analyst notes
- Better accessibility and frontend component tests
- Retention settings and export of reviewed findings

## Kurze deutsche Zusammenfassung

LogWächter Lite ist ein kleines Lern- und Portfolio-Projekt zur defensiven Analyse von
Webanwendungs-Logs. Die Anwendung erkennt unter anderem wiederholte fehlgeschlagene
Anmeldungen, unberechtigte Zugriffsversuche und ungewöhnlich hohe Anfragezahlen. Das
Projekt ist kein produktives SIEM und führt keine Angriffe oder externen Scans durch.
