from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from ftms.modules.fleet.models import Vehicle


class VehicleRepository:
    @staticmethod
    def get_active(session: Session, vehicle_id: UUID) -> Vehicle | None:
        return session.scalar(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.is_active.is_(True),
            )
        )
