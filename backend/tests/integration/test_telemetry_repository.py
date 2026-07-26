from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from ftms.modules.telemetry.repository import TelemetryRepository

pytestmark = pytest.mark.integration


def test_repository_preserves_each_accepted_event(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    vehicle_id = uuid4()
    with integration_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (id, vehicle_code, display_name)
                VALUES (:id, :code, 'Repository Test Vehicle')
                """
            ),
            {"id": vehicle_id, "code": f"REPO-{str(vehicle_id)[:8].upper()}"},
        )

    with Session(runtime_engine) as session:
        for speed in (Decimal("10.00"), Decimal("20.00")):
            inserted = TelemetryRepository.insert_if_absent(
                session,
                event_id=uuid4(),
                vehicle_id=vehicle_id,
                recorded_at=datetime.now(timezone.utc),
                latitude=Decimal("14.5995"),
                longitude=Decimal("120.9842"),
                speed_kph=speed,
                heading_degrees=Decimal("0.00"),
                raw_payload={"speed_kph": float(speed)},
            )
            assert inserted
        session.commit()

    with integration_engine.connect() as connection:
        count = connection.scalar(
            text(
                "SELECT count(*) FROM telemetry.events WHERE vehicle_id = :id"
            ),
            {"id": vehicle_id},
        )
    assert count == 2
