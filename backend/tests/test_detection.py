from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.detection.engine import run_detection
from app.detection.risk import clamp_risk_score, severity_for_score
from app.models.log_event import LogEvent
from app.models.log_import import LogImport
from app.models.user import User


def _events(
    db: Session,
    count: int,
    event_type: str = "LOGIN_FAILED",
    status: int = 401,
    endpoint: str = "/api/auth/login",
    user_agent: str = "Mozilla/5.0",
    spacing_seconds: float = 30,
) -> list[LogEvent]:
    user = User(email="rules@example.com", password_hash="not-used")
    db.add(user)
    db.flush()
    log_import = LogImport(
        user_id=user.id,
        filename="unit.csv",
        file_type="csv",
        total_rows=count,
        valid_rows=count,
        invalid_rows=0,
    )
    db.add(log_import)
    db.flush()
    base = datetime.now(UTC)
    events = [
        LogEvent(
            user_id=user.id,
            import_id=log_import.id,
            timestamp=base + timedelta(seconds=index * spacing_seconds),
            ip_address="192.0.2.10",
            event_type=event_type,
            username="user@example.com",
            endpoint=endpoint,
            http_method="POST" if "login" in endpoint else "GET",
            http_status=status,
            user_agent=user_agent,
        )
        for index in range(count)
    ]
    db.add_all(events)
    db.flush()
    return events


def test_four_failed_logins_do_not_create_alert(db_session: Session) -> None:
    events = _events(db_session, 4)
    alerts = run_detection(db_session, events[0].user_id, events)
    assert not any(alert.rule.code == "MULTIPLE_FAILED_LOGINS" for alert in alerts)


def test_five_failed_logins_create_medium_alert(db_session: Session) -> None:
    events = _events(db_session, 5)
    alert = next(
        alert
        for alert in run_detection(db_session, events[0].user_id, events)
        if alert.rule.code == "MULTIPLE_FAILED_LOGINS"
    )
    assert alert.risk_score == 40
    assert alert.severity == "MEDIUM"


def test_ten_failed_logins_create_high_alert(db_session: Session) -> None:
    events = _events(db_session, 10)
    alert = next(
        alert
        for alert in run_detection(db_session, events[0].user_id, events)
        if alert.rule.code == "MULTIPLE_FAILED_LOGINS"
    )
    assert alert.risk_score == 70
    assert alert.severity == "HIGH"


def test_admin_access_rule_is_high_severity(db_session: Session) -> None:
    events = _events(
        db_session,
        3,
        event_type="UNAUTHORIZED_ACCESS",
        status=403,
        endpoint="/admin/settings",
    )
    alert = next(
        alert
        for alert in run_detection(db_session, events[0].user_id, events)
        if alert.rule.code == "REPEATED_UNAUTHORIZED_ACCESS"
    )
    assert alert.severity == "HIGH"


def test_repeated_404_rule_is_medium_severity(db_session: Session) -> None:
    events = _events(
        db_session,
        20,
        event_type="NOT_FOUND",
        status=404,
        endpoint="/missing",
        spacing_seconds=10,
    )
    alert = next(
        alert
        for alert in run_detection(db_session, events[0].user_id, events)
        if alert.rule.code == "REPEATED_NOT_FOUND"
    )
    assert alert.severity == "MEDIUM"


def test_high_request_volume_rule_is_high_severity(db_session: Session) -> None:
    events = _events(
        db_session,
        100,
        event_type="REQUEST",
        status=200,
        endpoint="/api/catalog",
        spacing_seconds=0.4,
    )
    alert = next(
        alert
        for alert in run_detection(db_session, events[0].user_id, events)
        if alert.rule.code == "HIGH_REQUEST_VOLUME"
    )
    assert alert.severity == "HIGH"


def test_suspicious_user_agent_alone_is_low(db_session: Session) -> None:
    events = _events(
        db_session,
        1,
        event_type="REQUEST",
        status=200,
        endpoint="/api/health",
        user_agent="curl/8.0",
    )
    alerts = run_detection(db_session, events[0].user_id, events)
    assert len(alerts) == 1
    assert alerts[0].severity == "LOW"


def test_normal_traffic_does_not_create_alert(db_session: Session) -> None:
    events = _events(
        db_session,
        10,
        event_type="REQUEST",
        status=200,
        endpoint="/api/catalog",
    )
    assert run_detection(db_session, events[0].user_id, events) == []


def test_risk_score_and_severity_are_bounded() -> None:
    assert clamp_risk_score(140) == 100
    assert clamp_risk_score(-5) == 0
    assert severity_for_score(29) == "LOW"
    assert severity_for_score(30) == "MEDIUM"
    assert severity_for_score(70) == "HIGH"
