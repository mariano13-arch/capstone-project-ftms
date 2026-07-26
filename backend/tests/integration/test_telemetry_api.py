from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from ftms.core.database import get_db
from ftms.main import app

pytestmark = pytest.mark.integration


def test_ingestion_duplicate_conflict_and_latest_status(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    vehicle_id = uuid4()
    event_id = uuid4()
    with integration_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (id, vehicle_code, display_name)
                VALUES (:id, :code, 'API Test Vehicle')
                """
            ),
            {"id": vehicle_id, "code": f"API-{str(vehicle_id)[:8].upper()}"},
        )

    def override_database():
        with Session(runtime_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_database
    try:
        client = TestClient(app)
        recorded_at = datetime.now(timezone.utc).replace(microsecond=0)
        payload = {
            "event_id": str(event_id),
            "vehicle_id": str(vehicle_id),
            "recorded_at": recorded_at.isoformat().replace("+00:00", "Z"),
            "latitude": 14.5995,
            "longitude": 120.9842,
            "speed_kph": 37.5,
            "heading_degrees": 82.25,
        }

        accepted = client.post("/api/v1/telemetry", json=payload)
        duplicate = client.post(
            "/api/v1/telemetry",
            json={
                "heading_degrees": 82.250,
                "speed_kph": 37.50,
                "longitude": 120.984200,
                "latitude": 14.599500,
                "recorded_at": recorded_at.astimezone(
                    timezone.utc
                ).isoformat(),
                "vehicle_id": str(vehicle_id),
                "event_id": str(event_id),
            },
        )
        conflict = client.post(
            "/api/v1/telemetry",
            json={**payload, "speed_kph": 40},
        )
        status = client.get(f"/api/v1/vehicles/{vehicle_id}/status")

        assert accepted.status_code == 201
        assert accepted.json()["data"]["disposition"] == "accepted"
        assert duplicate.status_code == 200
        assert duplicate.json()["data"]["disposition"] == "duplicate"
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "event_id_conflict"
        assert status.status_code == 200
        assert status.json()["data"]["latest_telemetry"]["event_id"] == str(
            event_id
        )

        with integration_engine.connect() as connection:
            stored = connection.execute(
                text(
                    """
                    SELECT count(*) AS count, raw_payload
                    FROM telemetry.events
                    WHERE event_id = :event_id
                    GROUP BY raw_payload
                    """
                ),
                {"event_id": event_id},
            ).mappings().one()
        assert stored["count"] == 1
        assert stored["raw_payload"] == payload
    finally:
        app.dependency_overrides.clear()


def test_concurrent_retransmission_creates_one_event(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    vehicle_id = uuid4()
    event_id = uuid4()
    with integration_engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO fleet.vehicles (id, vehicle_code, display_name)
                VALUES (:id, :code, 'Concurrent Test Vehicle')
                """
            ),
            {
                "id": vehicle_id,
                "code": f"RACE-{str(vehicle_id)[:8].upper()}",
            },
        )

    def override_database():
        with Session(runtime_engine) as session:
            yield session

    payload = {
        "event_id": str(event_id),
        "vehicle_id": str(vehicle_id),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "latitude": 14.5995,
        "longitude": 120.9842,
        "speed_kph": 37.5,
        "heading_degrees": 82.25,
    }
    app.dependency_overrides[get_db] = override_database
    try:
        def submit() -> int:
            with TestClient(app) as client:
                return client.post("/api/v1/telemetry", json=payload).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(lambda _: submit(), range(2)))

        assert sorted(statuses) == [200, 201]
        with integration_engine.connect() as connection:
            count = connection.scalar(
                text(
                    """
                    SELECT count(*) FROM telemetry.events
                    WHERE event_id = :event_id
                    """
                ),
                {"event_id": event_id},
            )
        assert count == 1
    finally:
        app.dependency_overrides.clear()
