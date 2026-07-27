import os
from uuid import uuid4

import pytest
from sqlalchemy import exc, text
from sqlalchemy.engine import Engine

pytestmark = pytest.mark.integration


def test_runtime_role_has_only_required_table_privileges(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    role_name = os.getenv("FTMS_APP_DB_USER", "ftms_app")
    with integration_engine.connect() as connection:
        privileges = connection.execute(
            text(
                """
                SELECT
                    has_table_privilege(:role, 'auth.users', 'SELECT')
                        AS can_read_users,
                    has_table_privilege(:role, 'auth.users', 'INSERT')
                        AS can_insert_users,
                    has_table_privilege(:role, 'auth.sessions', 'SELECT')
                        AS can_read_sessions,
                    has_table_privilege(:role, 'auth.sessions', 'INSERT')
                        AS can_insert_sessions,
                    has_table_privilege(:role, 'auth.sessions', 'DELETE')
                        AS can_delete_sessions,
                    has_table_privilege(:role, 'auth.sessions', 'UPDATE')
                        AS can_update_sessions,
                    has_table_privilege(:role, 'fleet.vehicles', 'SELECT')
                        AS can_read_vehicles,
                    has_table_privilege(:role, 'fleet.vehicles', 'INSERT')
                        AS can_insert_vehicles,
                    has_table_privilege(:role, 'fleet.vehicles', 'UPDATE')
                        AS can_update_vehicles,
                    has_table_privilege(:role, 'fleet.vehicles', 'DELETE')
                        AS can_delete_vehicles,
                    has_table_privilege(:role, 'telemetry.events', 'SELECT')
                        AS can_read_events,
                    has_table_privilege(:role, 'telemetry.events', 'INSERT')
                        AS can_insert_events,
                    has_table_privilege(:role, 'telemetry.events', 'UPDATE')
                        AS can_update_events,
                    has_table_privilege(:role, 'telemetry.events', 'DELETE')
                        AS can_delete_events
                """
            ),
            {"role": role_name},
        ).mappings().one()

    assert privileges == {
        "can_read_users": True,
        "can_insert_users": False,
        "can_read_sessions": True,
        "can_insert_sessions": True,
        "can_delete_sessions": True,
        "can_update_sessions": False,
        "can_read_vehicles": True,
        "can_insert_vehicles": True,
        "can_update_vehicles": True,
        "can_delete_vehicles": False,
        "can_read_events": True,
        "can_insert_events": True,
        "can_update_events": False,
        "can_delete_events": False,
    }

    vehicle_id = uuid4()
    event_id = uuid4()
    with integration_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (id, vehicle_code, display_name)
                VALUES (:id, :code, 'Runtime Role Test Vehicle')
                """
            ),
            {
                "id": vehicle_id,
                "code": f"ROLE-{str(vehicle_id)[:8].upper()}",
            },
        )

    with runtime_engine.begin() as connection:
        assert connection.scalar(text("SELECT count(*) FROM fleet.vehicles")) >= 1
        connection.execute(
            text(
                """
                INSERT INTO telemetry.events (
                    event_id, vehicle_id, recorded_at, location,
                    speed_kph, heading_degrees, raw_payload
                )
                VALUES (
                    :event_id, :vehicle_id, now(),
                    ST_SetSRID(ST_MakePoint(120.9842, 14.5995), 4326)
                        ::geography,
                    10, 0, '{}'::jsonb
                )
                """
            ),
            {"event_id": event_id, "vehicle_id": vehicle_id},
        )

    with pytest.raises(exc.DBAPIError):
        with runtime_engine.begin() as connection:
            connection.execute(
                text(
                    """
                    UPDATE telemetry.events SET speed_kph = 11
                    WHERE event_id = :event_id
                    """
                ),
                {"event_id": event_id},
            )

    with pytest.raises(exc.DBAPIError):
        with runtime_engine.begin() as connection:
            connection.execute(
                text(
                    "DELETE FROM telemetry.events WHERE event_id = :event_id"
                ),
                {"event_id": event_id},
            )

    runtime_vehicle_id = uuid4()
    with runtime_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (
                    id, vehicle_code, display_name, plate_number, vehicle_type
                ) VALUES (
                    :id, :code, 'Runtime Vehicle', :plate, 'van'
                )
                """
            ),
            {
                "id": runtime_vehicle_id,
                "code": f"APP-{str(runtime_vehicle_id)[:8].upper()}",
                "plate": f"APP-{str(runtime_vehicle_id)[:8].upper()}",
            },
        )
        connection.execute(
            text("UPDATE fleet.vehicles SET display_name = 'Updated' WHERE id = :id"),
            {"id": runtime_vehicle_id},
        )

    with pytest.raises(exc.DBAPIError):
        with runtime_engine.begin() as connection:
            connection.execute(
                text("DELETE FROM fleet.vehicles WHERE id = :id"),
                {"id": runtime_vehicle_id},
            )
