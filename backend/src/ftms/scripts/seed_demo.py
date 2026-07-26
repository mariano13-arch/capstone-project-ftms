from __future__ import annotations

import logging
import os
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ftms.core.database import SessionLocal
from ftms.modules.fleet.models import Vehicle

LOGGER = logging.getLogger(__name__)
DEMO_VEHICLE_CODE = "FTMS-DEMO-001"
DEMO_VEHICLE_NAME = "Demo Vehicle 1"
DEFAULT_DEMO_VEHICLE_ID = "11111111-1111-4111-8111-111111111111"


def seed_demo_vehicle(session: Session, vehicle_id: UUID) -> Vehicle:
    existing = session.scalars(
        select(Vehicle).where(
            or_(
                Vehicle.id == vehicle_id,
                Vehicle.vehicle_code == DEMO_VEHICLE_CODE,
            )
        )
    ).all()

    if existing:
        if len(existing) != 1:
            raise RuntimeError("Demo vehicle ID and code identify different records.")
        vehicle = existing[0]
        if (
            vehicle.id != vehicle_id
            or vehicle.vehicle_code != DEMO_VEHICLE_CODE
            or vehicle.display_name != DEMO_VEHICLE_NAME
        ):
            raise RuntimeError("Existing demo vehicle data conflicts with the seed.")
        return vehicle

    vehicle = Vehicle(
        id=vehicle_id,
        vehicle_code=DEMO_VEHICLE_CODE,
        display_name=DEMO_VEHICLE_NAME,
        is_active=True,
    )
    session.add(vehicle)
    session.commit()
    return vehicle


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    vehicle_id = UUID(
        os.getenv("FTMS_DEMO_VEHICLE_ID", DEFAULT_DEMO_VEHICLE_ID)
    )
    with SessionLocal() as session:
        vehicle = seed_demo_vehicle(session, vehicle_id)
    LOGGER.info("Demo vehicle %s is ready.", vehicle.vehicle_code)


if __name__ == "__main__":
    main()
