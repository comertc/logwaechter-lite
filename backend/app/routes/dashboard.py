from collections import Counter
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.models.alert import SecurityAlert
from app.models.log_event import LogEvent
from app.routes.alerts import _serialize_alert
from app.routes.dependencies import CurrentUser, Database
from app.schemas.api import DashboardSummary, HourlyEventCount, SourceIpCount

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(current_user: CurrentUser, db: Database) -> DashboardSummary:
    user_id = current_user.id
    total_events = _event_count(db, user_id)
    failed_logins = _event_count(db, user_id, LogEvent.event_type == "LOGIN_FAILED")
    unauthorized = _event_count(db, user_id, LogEvent.http_status.in_({401, 403}))

    alerts = db.scalars(
        select(SecurityAlert)
        .options(joinedload(SecurityAlert.rule))
        .where(SecurityAlert.user_id == user_id)
        .order_by(SecurityAlert.created_at.desc())
    ).all()
    severity_counts = Counter(alert.severity for alert in alerts)
    source_counts = Counter(alert.source_ip for alert in alerts if alert.source_ip)
    cutoff = datetime.now(UTC) - timedelta(hours=24)
    recent_events = db.scalars(
        select(LogEvent).where(
            LogEvent.user_id == user_id,
            LogEvent.timestamp >= cutoff,
        )
    ).all()
    hourly_counts: Counter[datetime] = Counter(
        event.timestamp.replace(minute=0, second=0, microsecond=0) for event in recent_events
    )

    return DashboardSummary(
        total_events=total_events,
        failed_logins=failed_logins,
        unauthorized_access_attempts=unauthorized,
        suspicious_ips=len(source_counts),
        low_alerts=severity_counts["LOW"],
        medium_alerts=severity_counts["MEDIUM"],
        high_alerts=severity_counts["HIGH"],
        recent_alerts=[_serialize_alert(alert) for alert in alerts[:5]],
        top_source_ips=[
            SourceIpCount(source_ip=source_ip, alert_count=count)
            for source_ip, count in source_counts.most_common(5)
        ],
        events_last_24_hours=[
            HourlyEventCount(hour=hour, event_count=count)
            for hour, count in sorted(hourly_counts.items())
        ],
    )


def _event_count(db: Database, user_id: int, *conditions: object) -> int:
    return (
        db.scalar(
            select(func.count(LogEvent.id)).where(
                LogEvent.user_id == user_id,
                *conditions,
            )
        )
        or 0
    )
