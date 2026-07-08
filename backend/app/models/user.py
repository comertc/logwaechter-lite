from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.alert import SecurityAlert
    from app.models.log_event import LogEvent
    from app.models.log_import import LogImport


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))

    imports: Mapped[list[LogImport]] = relationship(back_populates="user", cascade="all, delete")
    events: Mapped[list[LogEvent]] = relationship(back_populates="user", cascade="all, delete")
    alerts: Mapped[list[SecurityAlert]] = relationship(back_populates="user", cascade="all, delete")

    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]
