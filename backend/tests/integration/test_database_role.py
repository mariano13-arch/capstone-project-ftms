import os

import pytest
from sqlalchemy import text
from sqlalchemy.engine import Engine

pytestmark = pytest.mark.integration


def test_runtime_role_has_only_required_table_privileges(
    integration_engine: Engine,
) -> None:
    role_name = os.getenv("FTMS_APP_DB_USER", "ftms_app")
    with integration_engine.connect() as connection:
        privileges = connection.execute(
            text(
                """
                SELECT
                    has_table_privilege(:role, 'fleet.vehicles', 'SELECT')
                        AS can_read_vehicles,
                    has_table_privilege(:role, 'fleet.vehicles', 'INSERT')
                        AS can_insert_vehicles,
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
        "can_read_vehicles": True,
        "can_insert_vehicles": False,
        "can_read_events": True,
        "can_insert_events": True,
        "can_update_events": False,
        "can_delete_events": False,
    }
