import random
from datetime import datetime
from uuid import UUID

from ftms_simulator.payloads import build_payload

VEHICLE_ID = UUID("11111111-1111-4111-8111-111111111111")


def test_payload_matches_telemetry_contract() -> None:
    payload = build_payload(VEHICLE_ID, random_source=random.Random(7))

    assert set(payload) == {
        "event_id",
        "vehicle_id",
        "recorded_at",
        "latitude",
        "longitude",
        "speed_kph",
        "heading_degrees",
    }
    assert UUID(payload["event_id"])
    assert payload["vehicle_id"] == str(VEHICLE_ID)
    assert datetime.fromisoformat(
        payload["recorded_at"].replace("Z", "+00:00")
    ).utcoffset() is not None
    assert -90 <= payload["latitude"] <= 90
    assert -180 <= payload["longitude"] <= 180
    assert 0 <= payload["speed_kph"] <= 300
    assert 0 <= payload["heading_degrees"] < 360


def test_each_payload_has_a_unique_event_id() -> None:
    first = build_payload(VEHICLE_ID)
    second = build_payload(VEHICLE_ID)

    assert first["event_id"] != second["event_id"]
