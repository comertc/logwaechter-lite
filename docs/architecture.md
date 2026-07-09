# Architecture

LogWächter Lite is a small monorepo with three runtime services.

```text
Browser -> Nginx/React -> FastAPI -> PostgreSQL
                         |
                         +-> parser -> detection rules -> security alerts
```

## Frontend

The React single-page application provides authentication, import, event, alert, and
detection-rule views. Nginx serves the production build and proxies `/api` requests to
the backend container.

## Backend

FastAPI defines the HTTP API. Pydantic validates request bodies and individual log
rows. SQLAlchemy handles database access. Every user-data query includes the
authenticated user ID.

## Database

PostgreSQL stores users, import metadata, valid log events, detection rule definitions,
and generated security alerts. Alembic applies schema migrations.

## Import and detection flow

1. The API checks authentication, extension, size, and UTF-8 encoding.
2. The CSV or JSON parser validates every row independently.
3. Valid rows and import counts are stored in one transaction.
4. The rule engine groups relevant events by IP address or username and evaluates
   fixed time windows.
5. Matching candidates receive a bounded risk score and an alert record.
6. The dashboard and alert pages read only the current user's stored results.

The application processes uploaded files. It does not monitor live traffic or connect
to external systems.
