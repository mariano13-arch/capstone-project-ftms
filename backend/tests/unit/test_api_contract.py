import json
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from ftms.core.database import get_db
from ftms.main import app
from ftms.modules.telemetry import router as telemetry_router
from ftms.modules.telemetry.repository import StoredTelemetry
from ftms.modules.telemetry.service import IngestionResult

client = TestClient(app)


def valid_payload() -> dict:
    return {
        "event_id": str(uuid4()),
        "vehicle_id": str(uuid4()),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "latitude": 14.5995,
        "longitude": 120.9842,
        "speed_kph": 37.5,
        "heading_degrees": 82.25,
    }


def test_rejects_non_json_content_type() -> None:
    response = client.post("/api/v1/telemetry", content="not json")

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "unsupported_media_type"


def test_rejects_payload_over_configured_limit() -> None:
    oversized = json.dumps({"padding": "x" * 5000})

    response = client.post(
        "/api/v1/telemetry",
        content=oversized,
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "payload_too_large"


def test_returns_stable_validation_error_envelope() -> None:
    payload = valid_payload()
    payload["latitude"] = 91
    payload["extra"] = True

    response = client.post("/api/v1/telemetry", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    fields = {detail["field"] for detail in body["error"]["details"]}
    assert "body.latitude" in fields
    assert "body.extra" in fields


def test_valid_json_reaches_ingestion_intact(monkeypatch) -> None:
    payload = valid_payload()
    captured: dict = {}
    recorded_at = datetime.fromisoformat(payload["recorded_at"])
    received_at = datetime.now(timezone.utc)

    def fake_ingest(_session, request_payload, raw_payload):
        captured["raw_payload"] = raw_payload
        return IngestionResult(
            telemetry=StoredTelemetry(
                id=42,
                event_id=request_payload.event_id,
                vehicle_id=request_payload.vehicle_id,
                recorded_at=recorded_at,
                received_at=received_at,
                latitude=float(request_payload.latitude),
                longitude=float(request_payload.longitude),
                speed_kph=Decimal("37.50"),
                heading_degrees=Decimal("82.25"),
                raw_payload=raw_payload,
            ),
            disposition="accepted",
        )

    def override_database():
        yield object()

    monkeypatch.setattr(telemetry_router.service, "ingest", fake_ingest)
    app.dependency_overrides[get_db] = override_database
    try:
        response = client.post("/api/v1/telemetry", json=payload)
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 201
    assert response.json()["data"]["disposition"] == "accepted"
    assert captured["raw_payload"] == payload
