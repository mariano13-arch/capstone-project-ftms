from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from ftms.modules.telemetry.repository import TelemetryRepository

pytestmark = pytest.mark.integration


def test_latest_status_uses_device_recorded_time(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    vehicle_id = uuid4()
    now = datetime.now(timezone.utc)
    with integration_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (id, vehicle_code, display_name)
                VALUES (:id, :code, 'Ordering Test Vehicle')
                """
            ),
            {"id": vehicle_id, "code": f"ORDER-{str(vehicle_id)[:8].upper()}"},
        )
        for event_id, recorded_at, speed in [
            (uuid4(), now, 20),
            (uuid4(), now - timedelta(minutes=5), 99),
            (uuid4(), now + timedelta(seconds=1), 30),
        ]:
            connection.execute(
                text(
                    """
                    INSERT INTO telemetry.events (
                        event_id, vehicle_id, recorded_at, location,
                        speed_kph, heading_degrees, raw_payload
                    )
                    VALUES (
                        :event_id, :vehicle_id, :recorded_at,
                        ST_SetSRID(ST_MakePoint(120.9842, 14.5995), 4326)
                            ::geography,
                        :speed, 0, '{}'::jsonb
                    )
                    """
                ),
                {
                    "event_id": event_id,
                    "vehicle_id": vehicle_id,
                    "recorded_at": recorded_at,
                    "speed": speed,
                },
            )

    with Session(runtime_engine) as session:
        latest = TelemetryRepository.get_latest_for_vehicle(session, vehicle_id)

    assert latest is not None
    assert latest.speed_kph == 30
