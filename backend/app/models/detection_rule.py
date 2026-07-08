from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.alert import SecurityAlert


class DetectionRule(TimestampMixin, Base):
    __tablename__ = "detection_rules"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(10))
    threshold: Mapped[int]
    time_window_minutes: Mapped[int]
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    alerts: Mapped[list[SecurityAlert]] = relationship(back_populates="rule")
