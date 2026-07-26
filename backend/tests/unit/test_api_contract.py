import json
from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from ftms.main import app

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
