from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from ftms.core.errors import DomainError
from ftms.modules.fleet.models import Vehicle
from ftms.modules.fleet.repository import VehicleRepository


class FleetService:
    def __init__(self, repository: VehicleRepository | None = None) -> None:
        self.repository = repository or VehicleRepository()

    def require_active_vehicle(self, session: Session, vehicle_id: UUID) -> Vehicle:
        vehicle = self.repository.get_active(session, vehicle_id)
        if vehicle is None:
            raise DomainError(
                status_code=404,
                code="vehicle_not_found",
                message="Vehicle was not found.",
                details={"vehicle_id": str(vehicle_id)},
            )
        return vehicle
