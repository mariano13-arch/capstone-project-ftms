from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ftms.core.errors import DomainError
from ftms.modules.auth.models import User
from ftms.modules.fleet.models import Vehicle
from ftms.modules.fleet.repository import VehicleRepository
from ftms.modules.fleet.schemas import VehicleCreate, VehicleUpdate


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

    @staticmethod
    def require_super_admin(user: User) -> None:
        if user.role != "super_admin":
            raise DomainError(
                status_code=403,
                code="insufficient_role",
                message="Super Admin access is required.",
            )

    def require_vehicle(self, session: Session, vehicle_id: UUID) -> Vehicle:
        vehicle = self.repository.get(session, vehicle_id)
        if vehicle is None:
            raise DomainError(
                status_code=404,
                code="vehicle_not_found",
                message="Vehicle was not found.",
                details={"vehicle_id": str(vehicle_id)},
            )
        return vehicle

    def list_vehicles(self, session: Session, **filters: object) -> tuple[list[Vehicle], int]:
        return self.repository.list(session, **filters)

    def create_vehicle(
        self, session: Session, payload: VehicleCreate, user: User
    ) -> Vehicle:
        self.require_super_admin(user)
        self._ensure_unique(session, payload.vehicle_code, payload.plate_number)
        vehicle = Vehicle(**payload.model_dump())
        self.repository.add(session, vehicle)
        self._commit(session)
        session.refresh(vehicle)
        return vehicle

    def update_vehicle(
        self,
        session: Session,
        vehicle_id: UUID,
        payload: VehicleUpdate,
        user: User,
    ) -> Vehicle:
        self.require_super_admin(user)
        vehicle = self.require_vehicle(session, vehicle_id)
        values = payload.model_dump(exclude_unset=True)
        for required in (
            "vehicle_code",
            "display_name",
            "plate_number",
            "vehicle_type",
            "service_status",
        ):
            if required in values and values[required] is None:
                raise DomainError(
                    422,
                    "validation_error",
                    "Request validation failed.",
                    {"field": required, "reason": "null is not allowed"},
                )
        code = values.get("vehicle_code", vehicle.vehicle_code)
        plate = values.get("plate_number", vehicle.plate_number)
        self._ensure_unique(session, code, plate, exclude_id=vehicle.id)
        for name, value in values.items():
            setattr(vehicle, name, value)
        vehicle.updated_at = datetime.now(timezone.utc)
        self._commit(session)
        session.refresh(vehicle)
        return vehicle

    def set_active(
        self, session: Session, vehicle_id: UUID, is_active: bool, user: User
    ) -> Vehicle:
        self.require_super_admin(user)
        vehicle = self.require_vehicle(session, vehicle_id)
        vehicle.is_active = is_active
        vehicle.updated_at = datetime.now(timezone.utc)
        self._commit(session)
        session.refresh(vehicle)
        return vehicle

    def _ensure_unique(
        self,
        session: Session,
        code: str,
        plate: str | None,
        *,
        exclude_id: UUID | None = None,
    ) -> None:
        code_match = self.repository.find_by_code(session, code)
        if code_match and code_match.id != exclude_id:
            raise self._conflict("vehicle_code")
        if plate:
            plate_match = self.repository.find_by_plate(session, plate)
            if plate_match and plate_match.id != exclude_id:
                raise self._conflict("plate_number")

    @staticmethod
    def _conflict(field: str) -> DomainError:
        return DomainError(
            409,
            "vehicle_conflict",
            "A vehicle with this identifier already exists.",
            {"field": field},
        )

    def _commit(self, session: Session) -> None:
        try:
            session.commit()
        except IntegrityError as error:
            session.rollback()
            diagnostic = getattr(getattr(error, "orig", None), "diag", None)
            constraint_name = getattr(diagnostic, "constraint_name", "")
            conflict_fields = {
                "uq_vehicles_vehicle_code": "vehicle_code",
                "uq_fleet_vehicles_plate_number": "plate_number",
            }
            field = conflict_fields.get(constraint_name)
            if field:
                raise self._conflict(field) from error
            raise DomainError(
                500,
                "vehicle_persistence_failed",
                "The vehicle could not be saved.",
            ) from error
