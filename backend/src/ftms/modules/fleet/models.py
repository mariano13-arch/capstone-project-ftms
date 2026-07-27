from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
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
        CheckConstraint(
            "plate_number IS NULL OR "
            "(plate_number = upper(btrim(plate_number)) "
            "AND length(plate_number) > 0)",
            name="plate_number_normalized",
        ),
        CheckConstraint(
            "vehicle_type IS NULL OR vehicle_type IN "
            "('sedan','suv','van','shuttle','truck','other')",
            name="vehicle_type_supported",
        ),
        CheckConstraint(
            "make IS NULL OR (make = btrim(make) AND length(make) > 0)",
            name="make_normalized",
        ),
        CheckConstraint(
            "model IS NULL OR (model = btrim(model) AND length(model) > 0)",
            name="model_normalized",
        ),
        CheckConstraint(
            "model_year IS NULL OR model_year BETWEEN 1980 AND 2100",
            name="model_year_range",
        ),
        CheckConstraint(
            "passenger_capacity IS NULL OR passenger_capacity BETWEEN 1 AND 100",
            name="passenger_capacity_range",
        ),
        CheckConstraint(
            "service_status IN ('available','maintenance','out_of_service')",
            name="service_status_supported",
        ),
        UniqueConstraint("vehicle_code", name="uq_vehicles_vehicle_code"),
        UniqueConstraint(
            "plate_number",
            name="uq_fleet_vehicles_plate_number",
        ),
        {"schema": "fleet"},
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    vehicle_code: Mapped[str] = mapped_column(String(32), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    plate_number: Mapped[str | None] = mapped_column(String(20))
    vehicle_type: Mapped[str | None] = mapped_column(String(24))
    make: Mapped[str | None] = mapped_column(String(80))
    model: Mapped[str | None] = mapped_column(String(80))
    model_year: Mapped[int | None] = mapped_column(Integer)
    passenger_capacity: Mapped[int | None] = mapped_column(Integer)
    service_status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="available", server_default="available"
    )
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
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
