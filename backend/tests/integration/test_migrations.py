import pytest
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

pytestmark = pytest.mark.integration


def test_initial_migration_objects_exist(integration_engine: Engine) -> None:
    inspector = inspect(integration_engine)

    assert "fleet" in inspector.get_schema_names()
    assert "telemetry" in inspector.get_schema_names()
    assert "auth" in inspector.get_schema_names()
    assert "vehicles" in inspector.get_table_names(schema="fleet")
    assert "events" in inspector.get_table_names(schema="telemetry")
    assert "users" in inspector.get_table_names(schema="auth")
    assert "sessions" in inspector.get_table_names(schema="auth")

    with integration_engine.connect() as connection:
        postgis_version = connection.scalar(text("SELECT postgis_version()"))

    assert postgis_version
