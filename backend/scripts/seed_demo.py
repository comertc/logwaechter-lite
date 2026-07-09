from sqlalchemy import select

from app.config.security import hash_password
from app.config.settings import get_settings
from app.db.session import SessionLocal
from app.detection import run_detection
from app.models.log_event import LogEvent
from app.models.log_import import LogImport
from app.models.user import User
from app.services.demo_data import build_demo_events

DEMO_EMAIL = "demo@logwaechter.local"


def main() -> None:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
        if user is None:
            user = User(
                email=DEMO_EMAIL,
                password_hash=hash_password(get_settings().demo_user_password),
            )
            db.add(user)
            db.flush()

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
        print(
            f"Created demo import {log_import.id} with {len(events)} events "
            f"and {len(alerts)} alerts for {DEMO_EMAIL}."
        )


if __name__ == "__main__":
    main()
