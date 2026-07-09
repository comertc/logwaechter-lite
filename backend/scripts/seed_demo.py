from dataclasses import dataclass

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config.security import hash_password
from app.config.settings import get_settings
from app.db.session import SessionLocal
from app.detection import run_detection
from app.models.alert import SecurityAlert
from app.models.log_event import LogEvent
from app.models.log_import import LogImport
from app.models.user import User
from app.services.demo_data import build_demo_events

DEMO_EMAIL = "demo@logwaechter.local"


@dataclass
class SeedResult:
    import_id: int
    event_count: int
    alert_count: int


def seed_demo(db: Session, password: str) -> SeedResult:
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is None:
        user = User(email=DEMO_EMAIL, password_hash=hash_password(password))
        db.add(user)
        db.flush()
    else:
        user.password_hash = hash_password(password)
        db.execute(delete(SecurityAlert).where(SecurityAlert.user_id == user.id))
        db.execute(delete(LogEvent).where(LogEvent.user_id == user.id))
        db.execute(delete(LogImport).where(LogImport.user_id == user.id))

    rows = build_demo_events()
    log_import = LogImport(
        user_id=user.id,
        filename="seed-demo-events.json",
        file_type="json",
        total_rows=len(rows),
        valid_rows=len(rows),
        invalid_rows=0,
    )
    db.add(log_import)
    db.flush()
    events = [
        LogEvent(
            user_id=user.id,
            import_id=log_import.id,
            **row.model_dump(),
        )
        for row in rows
    ]
    db.add_all(events)
    db.flush()
    alerts = run_detection(db, user.id, events)
    db.commit()
    return SeedResult(
        import_id=log_import.id,
        event_count=len(events),
        alert_count=len(alerts),
    )


def main() -> None:
    with SessionLocal() as db:
        result = seed_demo(db, get_settings().demo_user_password)
        print(
            f"Demo account ready: import {result.import_id}, "
            f"{result.event_count} events, {result.alert_count} alerts."
        )


if __name__ == "__main__":
    main()
