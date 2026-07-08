from datetime import UTC, datetime, timedelta

from app.schemas.logs import LogEventInput


def build_demo_events() -> list[LogEventInput]:
    base = datetime.now(UTC) - timedelta(minutes=30)
    rows: list[dict[str, object]] = [
        _row(base, "192.0.2.5", "LOGIN_SUCCESS", "/api/auth/login", 200, "demo@example.com")
    ]
    rows.extend(
        _row(
            base + timedelta(seconds=index * 30),
            "192.0.2.10",
            "LOGIN_FAILED",
            "/api/auth/login",
            401,
            "demo@example.com",
        )
        for index in range(10)
    )
    rows.extend(
        _row(
            base + timedelta(seconds=index * 20),
            "198.51.100.20",
            "UNAUTHORIZED_ACCESS",
            "/admin",
            403,
        )
        for index in range(4)
    )
    rows.extend(
        _row(
            base + timedelta(seconds=index * 10),
            "203.0.113.30",
            "NOT_FOUND",
            f"/missing-{index}",
            404,
        )
        for index in range(20)
    )
    volume_base = base + timedelta(minutes=20)
    rows.extend(
        _row(
            volume_base + timedelta(milliseconds=index * 400),
            "198.51.100.50",
            "REQUEST",
            "/api/catalog",
            200,
        )
        for index in range(100)
    )
    rows.append(
        _row(
            base + timedelta(minutes=25),
            "192.0.2.80",
            "REQUEST",
            "/api/health",
            200,
            user_agent="curl/8.0",
        )
    )
    for index, source_ip in enumerate(("192.0.2.90", "198.51.100.90", "203.0.113.90")):
        rows.append(
            _row(
                base + timedelta(minutes=26, seconds=index * 10),
                source_ip,
                "LOGIN_SUCCESS",
                "/api/auth/login",
                200,
                "mobile@example.com",
            )
        )
    return [LogEventInput.model_validate(row) for row in rows]


def _row(
    timestamp: datetime,
    source_ip: str,
    event_type: str,
    endpoint: str,
    status: int,
    username: str | None = None,
    user_agent: str = "Mozilla/5.0",
) -> dict[str, object]:
    return {
        "timestamp": timestamp,
        "ip_address": source_ip,
        "event_type": event_type,
        "username": username,
        "endpoint": endpoint,
        "http_method": "POST" if "login" in endpoint else "GET",
        "http_status": status,
        "user_agent": user_agent,
    }
