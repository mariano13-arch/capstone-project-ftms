from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from ftms.core.database import get_db
from ftms.core.errors import DomainError
from ftms.main import app
from ftms.modules.auth.dependencies import get_current_user
from ftms.modules.fleet.schemas import VehicleCreate
from ftms.modules.fleet.service import FleetService
from ftms.scripts.seed_development import seed_super_admin

pytestmark = pytest.mark.integration


def test_concurrent_identifier_conflict_is_stable(runtime_engine: Engine) -> None:
    suffix = uuid4().hex[:8].upper()
    payload = VehicleCreate(
        vehicle_code=f"RACE-{suffix}",
        display_name="Concurrent Vehicle",
        plate_number=f"RACE-{suffix}",
        vehicle_type="van",
    )
    user = SimpleNamespace(role="super_admin")

    def create() -> str:
        with Session(runtime_engine) as session:
            try:
                FleetService().create_vehicle(session, payload, user)
                return "created"
            except DomainError as error:
                assert error.status_code == 409
                assert error.code == "vehicle_conflict"
                return "conflict"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: create(), range(2)))

    assert sorted(results) == ["conflict", "created"]


def test_authenticated_vehicle_crud_and_conflicts(
    integration_engine: Engine, runtime_engine: Engine
) -> None:
    email = f"vehicle-admin-{uuid4().hex}@example.com"
    password = "integration-development-password"
    with Session(integration_engine) as owner_session:
        seed_super_admin(
            owner_session,
            email=email,
            password=password,
            display_name="Vehicle Admin",
        )

    def override_database():
        with Session(runtime_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_database
    try:
        with TestClient(app) as client:
            assert client.get("/api/v1/vehicles").status_code == 401
            assert client.post(
                "/api/v1/auth/login", json={"email": email, "password": password}
            ).status_code == 200
            suffix = uuid4().hex[:8].upper()
            body = {
                "vehicle_code": f" vm-{suffix}-a ",
                "display_name": " API Shuttle ",
                "plate_number": " abc-987 ",
                "vehicle_type": "shuttle",
                "make": "Toyota",
                "model_year": 2025,
                "passenger_capacity": 12,
            }
            created = client.post("/api/v1/vehicles", json=body)
            assert created.status_code == 201
            vehicle = created.json()["data"]
            assert vehicle["vehicle_code"] == f"VM-{suffix}-A"
            assert vehicle["plate_number"] == "ABC-987"

            listing = client.get("/api/v1/vehicles?search=abc-987")
            assert listing.status_code == 200
            assert listing.json()["meta"]["total"] == 1

            second = client.post(
                "/api/v1/vehicles",
                json={
                    **body,
                    "vehicle_code": f"VM-{suffix}-B",
                    "plate_number": f"XYZ-{suffix}",
                    "vehicle_type": "van",
                },
            )
            assert second.status_code == 201
            first_page = client.get(
                f"/api/v1/vehicles?search=VM-{suffix}&limit=1&offset=0"
            ).json()
            second_page = client.get(
                f"/api/v1/vehicles?search=VM-{suffix}&limit=1&offset=1"
            ).json()
            assert first_page["meta"] == {"total": 2, "limit": 1, "offset": 0}
            assert first_page["data"][0]["vehicle_code"] == f"VM-{suffix}-A"
            assert second_page["data"][0]["vehicle_code"] == f"VM-{suffix}-B"

            updated = client.patch(
                f"/api/v1/vehicles/{vehicle['id']}",
                json={"display_name": "Updated Shuttle", "make": None},
            )
            assert updated.status_code == 200
            assert updated.json()["data"]["make"] is None

            conflict = client.post(
                "/api/v1/vehicles",
                json={**body, "vehicle_code": f"VM-{suffix}-C"},
            )
            assert conflict.status_code == 409
            assert conflict.json()["error"]["code"] == "vehicle_conflict"

            inactive = client.patch(
                f"/api/v1/vehicles/{vehicle['id']}/activation",
                json={"is_active": False},
            )
            assert inactive.status_code == 200
            assert inactive.json()["data"]["is_active"] is False

            telemetry = {
                "event_id": str(uuid4()),
                "vehicle_id": vehicle["id"],
                "recorded_at": datetime.now(timezone.utc).isoformat(),
                "latitude": 14.5995,
                "longitude": 120.9842,
                "speed_kph": 12.5,
                "heading_degrees": 90,
            }
            rejected = client.post("/api/v1/telemetry", json=telemetry)
            assert rejected.status_code == 404

            historical_status = client.get(
                f"/api/v1/vehicles/{vehicle['id']}/status"
            )
            assert historical_status.status_code == 200

            reactivated = client.patch(
                f"/api/v1/vehicles/{vehicle['id']}/activation",
                json={"is_active": True},
            )
            assert reactivated.status_code == 200
            accepted = client.post(
                "/api/v1/telemetry",
                json={**telemetry, "event_id": str(uuid4())},
            )
            assert accepted.status_code == 201

            missing = client.get(f"/api/v1/vehicles/{uuid4()}")
            assert missing.status_code == 404
            assert missing.json()["error"]["code"] == "vehicle_not_found"

            app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
                role="viewer"
            )
            forbidden = client.patch(
                f"/api/v1/vehicles/{vehicle['id']}",
                json={"display_name": "Forbidden"},
            )
            assert forbidden.status_code == 403
            assert forbidden.json()["error"]["code"] == "insufficient_role"
    finally:
        app.dependency_overrides.clear()
from concurrent.futures import ThreadPoolExecutor
