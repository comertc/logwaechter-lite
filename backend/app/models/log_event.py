from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import utc_now

if TYPE_CHECKING:
    from app.models.log_import import LogImport
    from app.models.user import User


class LogEvent(Base):
    __tablename__ = "log_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    import_id: Mapped[int] = mapped_column(
        ForeignKey("log_imports.id", ondelete="CASCADE"), index=True
    )
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    ip_address: Mapped[str] = mapped_column(String(45), index=True)
    event_type: Mapped[str] = mapped_column(String(40), index=True)
    username: Mapped[str | None] = mapped_column(String(320))
    endpoint: Mapped[str] = mapped_column(String(500))
    http_method: Mapped[str] = mapped_column(String(10))
    http_status: Mapped[int] = mapped_column(index=True)
    user_agent: Mapped[str | None] = mapped_column(String(500))
    raw_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped[User] = relationship(back_populates="events")
    log_import: Mapped[LogImport] = relationship(back_populates="events")
