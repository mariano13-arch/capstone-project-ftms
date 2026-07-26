from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from ftms.modules.telemetry.schemas import TelemetryRequest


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


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("latitude", -90.01),
        ("latitude", 90.01),
        ("longitude", -180.01),
        ("longitude", 180.01),
        ("speed_kph", -0.01),
        ("speed_kph", 300.01),
        ("heading_degrees", -0.01),
        ("heading_degrees", 360),
    ],
)
def test_rejects_out_of_range_values(field: str, value: float) -> None:
    payload = valid_payload()
    payload[field] = value

    with pytest.raises(ValidationError):
        TelemetryRequest.model_validate(payload)


def test_normalizes_offset_timestamp_to_utc() -> None:
    payload = valid_payload()
    recorded = datetime.now(timezone.utc).replace(microsecond=0)
    payload["recorded_at"] = recorded.astimezone(
        timezone(timedelta(hours=8))
    ).isoformat()

    telemetry = TelemetryRequest.model_validate(payload)

    assert telemetry.recorded_at == recorded
    assert telemetry.recorded_at.utcoffset() == timedelta(0)


@pytest.mark.parametrize(
    "recorded_at",
    [
        lambda: datetime.now(timezone.utc) - timedelta(days=31),
        lambda: datetime.now(timezone.utc) + timedelta(minutes=6),
        lambda: datetime.now(),
    ],
)
def test_rejects_invalid_timestamp_window(recorded_at) -> None:
    payload = valid_payload()
    payload["recorded_at"] = recorded_at().isoformat()

    with pytest.raises(ValidationError):
        TelemetryRequest.model_validate(payload)


def test_rejects_extra_fields() -> None:
    payload = valid_payload()
    payload["unapproved_field"] = True

    with pytest.raises(ValidationError):
        TelemetryRequest.model_validate(payload)
