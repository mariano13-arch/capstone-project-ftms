from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from geoalchemy2 import Geography
from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Numeric,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from ftms.core.database import Base


class TelemetryEvent(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint(
            "speed_kph >= 0 AND speed_kph <= 300",
            name="speed_kph_range",
        ),
        CheckConstraint(
            "heading_degrees >= 0 AND heading_degrees < 360",
            name="heading_degrees_range",
        ),
        CheckConstraint(
            "jsonb_typeof(raw_payload) = 'object'",
            name="raw_payload_object",
        ),
        {"schema": "telemetry"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )
    event_id: Mapped[UUID] = mapped_column(Uuid, unique=True, nullable=False)
    vehicle_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "fleet.vehicles.id",
            onupdate="RESTRICT",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.clock_timestamp(),
    )
    location: Mapped[Any] = mapped_column(
        Geography(
            geometry_type="POINT",
            srid=4326,
            spatial_index=False,
        ),
        nullable=False,
    )
    speed_kph: Mapped[Decimal] = mapped_column(
        Numeric(precision=6, scale=2),
        nullable=False,
    )
    heading_degrees: Mapped[Decimal] = mapped_column(
        Numeric(precision=5, scale=2),
        nullable=False,
    )
    raw_payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
