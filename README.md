# LogWächter Lite

LogWächter Lite is a small defensive security dashboard for uploaded web application
logs. It accepts CSV and JSON files, keeps the valid rows, applies a handful of
explainable detection rules, and turns the matches into alerts that can be reviewed
from a web interface.

I built it to practise the parts of security-aware application development that are
easy to miss in isolated tutorials: validating imperfect input, keeping user data
separated, explaining why an alert exists, testing threshold behaviour, and packaging
the whole application so somebody else can run it.

This is not a SIEM replacement. It does not scan networks, exploit systems, consume
live traffic, or block IP addresses. All bundled examples are synthetic.

## A quick look at the workflow

1. Register an account or prepare the optional demo account.
2. Upload application logs, or load the synthetic data from the import page.
3. Review how many rows were accepted or rejected.
4. Inspect generated alerts, their risk scores, and the events behind them.
5. Mark an alert as open, reviewed, or dismissed.

The dashboard also shows failed logins, denied requests, suspicious source IPs, recent
alerts, top sources, and activity from the last 24 hours.

## Run it with Docker

You need Docker with Compose support.

```bash
cp .env.example .env
docker compose up --build
```

Open [http://localhost:5173](http://localhost:5173). The backend health endpoint is
available at [http://localhost:8000/api/health](http://localhost:8000/api/health), and
FastAPI serves interactive API documentation at
[http://localhost:8000/docs](http://localhost:8000/docs).

Migrations run automatically when the backend container starts.

## Demo account

Choose a local password in `.env`:

```env
DEMO_USER_PASSWORD=choose-a-local-demo-password
```

With the containers running, create the demo account and its data:

```bash
docker compose exec backend python -m scripts.seed_demo
```

Then sign in with:

- Email: `demo@logwaechter.local`
- Password: the value of `DEMO_USER_PASSWORD`

The seed command is repeatable. Running it again resets the demo account's events and
alerts and applies the current password from `.env`.

If you would rather use your own account, register in the UI and select **Load demo
data** on the import page.

## What it detects

| Rule | Condition | Default result |
| --- | --- | --- |
| Multiple failed logins | 5 failures from one IP in 10 minutes | MEDIUM |
| Repeated unauthorized access | 3 responses with status 401 or 403 in 5 minutes | MEDIUM |
| Repeated missing paths | 20 responses with status 404 in 5 minutes | MEDIUM |
| High request volume | 100 requests from one IP in 1 minute | HIGH |
| Tool-like user agent | curl, python-requests, wget, sqlmap, or unknown-bot | LOW |
| One user, several IPs | 3 IPs for one username in 15 minutes | MEDIUM |

Context can change the score. Ten failed logins raise the result to high severity,
admin endpoints add risk, and a tool-like user agent adds a small contribution when
another rule also matches. Scores are capped at 100:

- `0–29`: LOW
- `30–69`: MEDIUM
- `70–100`: HIGH

Unusual does not always mean malicious. Broken links, VPN use, mobile networks, load
tests, and administration scripts can all produce legitimate matches. The rule
reference records those trade-offs in
[docs/detection-rules.md](docs/detection-rules.md).

## Architecture

```text
Browser
   |
Nginx + React
   |
FastAPI
   |---- log parser ---- detection engine ---- alerts
   |
PostgreSQL
```

The repository is a small monorepo:

- `frontend/`: React, TypeScript, Vite, React Router, and Tailwind CSS
- `backend/`: FastAPI, Pydantic, SQLAlchemy 2, Alembic, and PostgreSQL
- `docs/`: architecture, rule behaviour, security notes, and input examples
- `.github/workflows/ci.yml`: backend, frontend, and container build checks

The frontend production image is served by Nginx, which proxies `/api` to FastAPI.
Every user-owned database query includes the authenticated user ID. A fuller request
flow is documented in [docs/architecture.md](docs/architecture.md).

## Data model

- `User` stores the account and Argon2 password hash.
- `LogImport` records the source file and validation counts.
- `LogEvent` contains normalized valid rows.
- `DetectionRule` describes the read-only rules shown in the UI.
- `SecurityAlert` stores the match, score, severity, time range, and review status.

Indexes cover the timestamp, IP address, event type, HTTP status, alert severity,
source IP, and creation time fields used by the main filters.

## API

| Area | Endpoints |
| --- | --- |
| Health | `GET /api/health` |
| Authentication | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` |
| Imports | `POST /api/imports/upload`, `POST /api/imports/demo`, `GET /api/imports`, `GET /api/imports/{id}` |
| Events | `GET /api/events`, `GET /api/events/{id}` |
| Alerts | `GET /api/alerts`, `GET /api/alerts/{id}`, `PATCH /api/alerts/{id}/status` |
| Dashboard | `GET /api/dashboard/summary` |
| Rules | `GET /api/detection-rules` |

Event filters cover IP address, event type, alert severity, HTTP status, date range,
and pagination. Alert filters cover severity, source IP, and review status.

## Log format

CSV and JSON are supported up to 5 MB. Rows are validated independently, so one bad
entry does not discard the rest of the file. Required fields are:

- `timestamp`
- `ip_address`
- `event_type`
- `endpoint`
- `http_method`
- `http_status`

`username` and `user_agent` are optional. See
[docs/sample-log-format.md](docs/sample-log-format.md) or use
[examples/sample-logs.csv](examples/sample-logs.csv).

## Local development

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

The local default database is SQLite. Set `DATABASE_URL` if you want to use
PostgreSQL outside Docker.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite development server expects the API at `http://localhost:8000/api` unless
`VITE_API_URL` says otherwise.

## Tests and quality checks

Backend:

```bash
cd backend
ruff check .
ruff format --check .
pytest
```

Frontend:

```bash
cd frontend
npm run lint
npm test
npm run build
```

The backend suite uses an isolated in-memory database. It covers authentication,
partial imports, size and type validation, detection thresholds, risk scoring,
dashboard results, alert status changes, repeatable demo seeding, and cross-user
isolation. Frontend tests cover token handling and expired-session behaviour.

GitHub Actions runs these checks and builds both Docker images on pushes and pull
requests.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy database connection |
| `JWT_SECRET` | Access-token signing secret |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `MAX_UPLOAD_BYTES` | Upload limit in bytes |
| `DEMO_USER_PASSWORD` | Password applied by the demo seed command |
| `VITE_API_URL` | Frontend API base URL |

Copy an example file for local use and replace its placeholders. Real `.env` files are
ignored by Git.

## Security decisions and limits

Passwords use Argon2, uploads are type- and size-checked, SQLAlchemy builds
parameterized queries, CORS is configurable, and authenticated queries enforce
ownership. The examples use only reserved documentation IP ranges.

There are deliberate limits:

- Processing is file based; there is no agent or streaming pipeline.
- Rules can produce false positives.
- Authentication does not include MFA, refresh-token rotation, account recovery, or
  login rate limiting.
- The browser stores the JWT in local storage to keep this learning project compact.
  A deployed application should use a carefully configured secure HTTP-only cookie
  and the corresponding CSRF protections.
- Alerts support human review but never trigger automatic blocking.

Please do not upload personal, customer, or company logs to a public demo. More detail
is available in [docs/security.md](docs/security.md) and [SECURITY.md](SECURITY.md).

## Possible next steps

The most useful next improvements would be authentication rate limiting, secure cookie
sessions, import deduplication, background processing for larger files, analyst notes,
and frontend component coverage. Real-system scanning and offensive automation are
intentionally outside the scope.

## Kurze deutsche Zusammenfassung

LogWächter Lite ist ein kleines Lern- und Portfolio-Projekt zur defensiven Analyse von
Webanwendungs-Logs. Die Anwendung erkennt unter anderem wiederholte fehlgeschlagene
Anmeldungen, unberechtigte Zugriffsversuche und ungewöhnlich hohe Anfragezahlen. Das
Projekt ist kein produktives SIEM und führt keine Angriffe oder externen Scans durch.
