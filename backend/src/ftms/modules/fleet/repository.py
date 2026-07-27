from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, or_, select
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

    @staticmethod
    def get(session: Session, vehicle_id: UUID) -> Vehicle | None:
        return session.get(Vehicle, vehicle_id)

    @staticmethod
    def find_by_code(session: Session, code: str) -> Vehicle | None:
        return session.scalar(select(Vehicle).where(Vehicle.vehicle_code == code))

    @staticmethod
    def find_by_plate(session: Session, plate: str) -> Vehicle | None:
        return session.scalar(select(Vehicle).where(Vehicle.plate_number == plate))

    @staticmethod
    def list(
        session: Session,
        *,
        search: str | None,
        vehicle_type: str | None,
        service_status: str | None,
        is_active: bool | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Vehicle], int]:
        filters = []
        if search:
            term = f"%{search.strip()}%"
            filters.append(
                or_(
                    Vehicle.vehicle_code.ilike(term),
                    Vehicle.plate_number.ilike(term),
                    Vehicle.display_name.ilike(term),
                )
            )
        if vehicle_type:
            filters.append(Vehicle.vehicle_type == vehicle_type)
        if service_status:
            filters.append(Vehicle.service_status == service_status)
        if is_active is not None:
            filters.append(Vehicle.is_active.is_(is_active))
        total = session.scalar(
            select(func.count()).select_from(Vehicle).where(*filters)
        ) or 0
        vehicles = list(
            session.scalars(
                select(Vehicle)
                .where(*filters)
                .order_by(
                    Vehicle.is_active.desc(),
                    Vehicle.vehicle_code.asc(),
                    Vehicle.id.asc(),
                )
                .limit(limit)
                .offset(offset)
            )
        )
        return vehicles, total

    @staticmethod
    def add(session: Session, vehicle: Vehicle) -> None:
        session.add(vehicle)
