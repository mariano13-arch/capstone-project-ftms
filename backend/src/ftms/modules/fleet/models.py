from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, CheckConstraint, DateTime, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from ftms.core.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"
    __table_args__ = (
        CheckConstraint(
            "vehicle_code ~ '^[A-Z0-9][A-Z0-9-]{2,31}$'",
            name="vehicle_code_format",
        ),
        CheckConstraint(
            "length(btrim(display_name)) > 0",
            name="display_name_not_blank",
        ),
        {"schema": "fleet"},
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    vehicle_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
