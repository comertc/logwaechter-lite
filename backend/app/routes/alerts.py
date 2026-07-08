from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.models.alert import SecurityAlert
from app.models.log_event import LogEvent
from app.routes.dependencies import CurrentUser, Database
from app.schemas.api import (
    AlertDetail,
    AlertResponse,
    AlertStatusUpdate,
    EventResponse,
)

router = APIRouter(prefix="/api/alerts", tags=["alerts"])

RECOMMENDED_ACTIONS = [
    "Review the source IP and related events.",
    "Check whether the activity belongs to a legitimate user.",
    "Consider rate limiting or an account lockout policy where appropriate.",
    "Review access-control configuration for the affected endpoint.",
]


@router.get("", response_model=list[AlertResponse])
def list_alerts(
    current_user: CurrentUser,
    db: Database,
    severity: str | None = None,
    source_ip: str | None = None,
    status: str | None = None,
) -> list[AlertResponse]:
    conditions = [SecurityAlert.user_id == current_user.id]
    if severity:
        conditions.append(SecurityAlert.severity == severity.upper())
    if source_ip:
        conditions.append(SecurityAlert.source_ip == source_ip)
    if status:
        conditions.append(SecurityAlert.status == status.upper())
    alerts = db.scalars(
        select(SecurityAlert)
        .options(joinedload(SecurityAlert.rule))
        .where(*conditions)
        .order_by(SecurityAlert.created_at.desc())
    ).all()
    return [_serialize_alert(alert) for alert in alerts]


@router.get("/{alert_id}", response_model=AlertDetail)
def get_alert(alert_id: int, current_user: CurrentUser, db: Database) -> AlertDetail:
    alert = _owned_alert(alert_id, current_user.id, db)
    event_conditions = [
        LogEvent.user_id == current_user.id,
        LogEvent.timestamp >= alert.first_seen,
        LogEvent.timestamp <= alert.last_seen,
    ]
    if alert.source_ip:
        event_conditions.append(LogEvent.ip_address == alert.source_ip)
    events = db.scalars(
        select(LogEvent).where(*event_conditions).order_by(LogEvent.timestamp).limit(100)
    ).all()
    return AlertDetail(
        **_serialize_alert(alert).model_dump(),
        related_events=[EventResponse.model_validate(event) for event in events],
        recommended_actions=RECOMMENDED_ACTIONS,
    )


@router.patch("/{alert_id}/status", response_model=AlertResponse)
def update_alert_status(
    alert_id: int,
    payload: AlertStatusUpdate,
    current_user: CurrentUser,
    db: Database,
) -> AlertResponse:
    alert = _owned_alert(alert_id, current_user.id, db)
    alert.status = payload.status
    db.commit()
    db.refresh(alert)
    return _serialize_alert(alert)


def _owned_alert(alert_id: int, user_id: int, db: Database) -> SecurityAlert:
    alert = db.scalar(
        select(SecurityAlert)
        .options(joinedload(SecurityAlert.rule))
        .where(SecurityAlert.id == alert_id, SecurityAlert.user_id == user_id)
    )
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


def _serialize_alert(alert: SecurityAlert) -> AlertResponse:
    return AlertResponse(
        id=alert.id,
        source_ip=alert.source_ip,
        severity=alert.severity,
        risk_score=alert.risk_score,
        title=alert.title,
        description=alert.description,
        first_seen=alert.first_seen,
        last_seen=alert.last_seen,
        event_count=alert.event_count,
        status=alert.status,
        created_at=alert.created_at,
        rule_code=alert.rule.code,
        rule_name=alert.rule.name,
    )
