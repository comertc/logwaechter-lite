from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import func, select

from app.models.alert import SecurityAlert
from app.models.log_event import LogEvent
from app.routes.dependencies import CurrentUser, Database
from app.schemas.api import EventResponse, PaginatedEvents

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("", response_model=PaginatedEvents)
def list_events(
    current_user: CurrentUser,
    db: Database,
    ip_address: str | None = None,
    event_type: str | None = None,
    severity: str | None = None,
    http_status: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
) -> PaginatedEvents:
    conditions = [LogEvent.user_id == current_user.id]
    if ip_address:
        conditions.append(LogEvent.ip_address == ip_address)
    if event_type:
        conditions.append(LogEvent.event_type == event_type.upper())
    if http_status:
        conditions.append(LogEvent.http_status == http_status)
    if date_from:
        conditions.append(LogEvent.timestamp >= date_from)
    if date_to:
        conditions.append(LogEvent.timestamp <= date_to)
    if severity:
        alert_ips = select(SecurityAlert.source_ip).where(
            SecurityAlert.user_id == current_user.id,
            SecurityAlert.severity == severity.upper(),
            SecurityAlert.source_ip.is_not(None),
        )
        conditions.append(LogEvent.ip_address.in_(alert_ips))

    total = db.scalar(select(func.count(LogEvent.id)).where(*conditions)) or 0
    events = db.scalars(
        select(LogEvent)
        .where(*conditions)
        .order_by(LogEvent.timestamp.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return PaginatedEvents(
        items=[EventResponse.model_validate(event) for event in events],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, current_user: CurrentUser, db: Database) -> LogEvent:
    event = db.scalar(
        select(LogEvent).where(
            LogEvent.id == event_id,
            LogEvent.user_id == current_user.id,
        )
    )
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
