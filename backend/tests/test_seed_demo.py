from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config.security import verify_password
from app.models.alert import SecurityAlert
from app.models.log_event import LogEvent
from app.models.log_import import LogImport
from app.models.user import User
from scripts.seed_demo import DEMO_EMAIL, seed_demo


def test_seed_is_repeatable_and_updates_demo_password(db_session: Session) -> None:
    first = seed_demo(db_session, "first-demo-password")
    second = seed_demo(db_session, "second-demo-password")

    user = db_session.scalar(select(User).where(User.email == DEMO_EMAIL))
    assert user is not None
    assert verify_password("second-demo-password", user.password_hash)
    assert not verify_password("first-demo-password", user.password_hash)
    assert first.event_count == second.event_count == 139
    assert first.alert_count == second.alert_count == 7
    assert (
        db_session.scalar(select(func.count(LogImport.id)).where(LogImport.user_id == user.id)) == 1
    )
    assert (
        db_session.scalar(select(func.count(LogEvent.id)).where(LogEvent.user_id == user.id)) == 139
    )
    assert (
        db_session.scalar(
            select(func.count(SecurityAlert.id)).where(SecurityAlert.user_id == user.id)
        )
        == 7
    )
