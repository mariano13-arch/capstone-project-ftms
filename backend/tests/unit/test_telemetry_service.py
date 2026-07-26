from datetime import datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import Mock
from uuid import uuid4

import pytest

from ftms.core.errors import DomainError
from ftms.modules.telemetry.repository import StoredTelemetry
from ftms.modules.telemetry.schemas import TelemetryRequest
from ftms.modules.telemetry.service import TelemetryService, is_stale


def make_request(recorded_at: datetime | None = None) -> TelemetryRequest:
    return TelemetryRequest.model_validate(
        {
            "event_id": str(uuid4()),
            "vehicle_id": str(uuid4()),
            "recorded_at": (
                recorded_at or datetime.now(timezone.utc)
            ).isoformat(),
            "latitude": 14.5995,
            "longitude": 120.9842,
            "speed_kph": 37.5,
            "heading_degrees": 82.25,
        }
    )


def make_stored(payload: TelemetryRequest) -> StoredTelemetry:
    now = datetime.now(timezone.utc)
    return StoredTelemetry(
        id=1,
        event_id=payload.event_id,
        vehicle_id=payload.vehicle_id,
        recorded_at=payload.recorded_at,
        received_at=now,
        latitude=float(payload.latitude),
        longitude=float(payload.longitude),
        speed_kph=payload.normalized_speed_kph,
        heading_degrees=payload.normalized_heading_degrees,
        raw_payload={},
    )


def test_equivalent_duplicate_ignores_json_representation() -> None:
    payload = make_request()
    repository = Mock()
    repository.insert_if_absent.return_value = False
    repository.get_by_event_id.return_value = make_stored(payload)
    fleet_service = Mock()
    session = Mock()
    service = TelemetryService(repository, fleet_service)

    result = service.ingest(
        session,
        payload,
        {
            "speed_kph": 37.50,
            "recorded_at": payload.recorded_at.astimezone(
                timezone(timedelta(hours=8))
            ).isoformat(),
        },
    )

    assert result.disposition == "duplicate"
    session.commit.assert_called_once()


def test_conflicting_duplicate_is_rejected() -> None:
    payload = make_request()
    stored = make_stored(payload)
    repository = Mock()
    repository.insert_if_absent.return_value = False
    repository.get_by_event_id.return_value = StoredTelemetry(
        **{
            **stored.__dict__,
            "speed_kph": Decimal("38.00"),
        }
    )
    fleet_service = Mock()
    session = Mock()
    service = TelemetryService(repository, fleet_service)

    with pytest.raises(DomainError) as error:
        service.ingest(session, payload, {})

    assert error.value.status_code == 409
    assert error.value.code == "event_id_conflict"
    session.rollback.assert_called_once()


def test_stale_status_uses_recorded_time() -> None:
    now = datetime.now(timezone.utc)
    payload = make_request(now - timedelta(seconds=61))

    assert is_stale(
        make_stored(payload),
        stale_after_seconds=60,
        now=now,
    )
