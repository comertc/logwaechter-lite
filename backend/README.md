# Backend

FastAPI service for authentication, validated log imports, rule-based detection, alert
review, and dashboard summaries.

## Local commands

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Run quality checks from this directory:

```bash
ruff check .
ruff format --check .
pytest
```

The test suite replaces the application database dependency with an in-memory SQLite
database. Runtime configuration is documented in `.env.example`.
