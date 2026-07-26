from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine

pytestmark = pytest.mark.integration


def test_point_uses_longitude_before_latitude(
    integration_engine: Engine,
) -> None:
    vehicle_id = uuid4()
    event_id = uuid4()
    with integration_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (id, vehicle_code, display_name)
                VALUES (:id, :code, 'Spatial Test Vehicle')
                """
            ),
            {"id": vehicle_id, "code": f"TEST-{str(vehicle_id)[:8].upper()}"},
        )
        row = connection.execute(
            text(
                """
                INSERT INTO telemetry.events (
                    event_id, vehicle_id, recorded_at, location,
                    speed_kph, heading_degrees, raw_payload
                )
                VALUES (
                    :event_id, :vehicle_id, now(),
                    ST_SetSRID(ST_MakePoint(:longitude, :latitude), 4326)::geography,
                    37.50, 82.25, '{}'::jsonb
                )
                RETURNING
                    ST_X(location::geometry) AS longitude,
                    ST_Y(location::geometry) AS latitude,
                    ST_SRID(location::geometry) AS srid
                """
            ),
            {
                "event_id": event_id,
                "vehicle_id": vehicle_id,
                "longitude": 120.9842,
                "latitude": 14.5995,
            },
        ).one()

    assert row.longitude == pytest.approx(120.9842)
    assert row.latitude == pytest.approx(14.5995)
    assert row.srid == 4326
