from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from sqlalchemy.orm import Session

from ftms.core.errors import DomainError
from ftms.modules.fleet.models import Vehicle
from ftms.modules.fleet.service import FleetService
from ftms.modules.telemetry.repository import (
    StoredTelemetry,
    TelemetryRepository,
)
from ftms.modules.telemetry.schemas import TelemetryRequest


@dataclass(frozen=True)
class IngestionResult:
    telemetry: StoredTelemetry
    disposition: Literal["accepted", "duplicate"]


@dataclass(frozen=True)
class StatusResult:
    vehicle: Vehicle
    telemetry: StoredTelemetry | None


class TelemetryService:
    def __init__(
        self,
        repository: TelemetryRepository | None = None,
        fleet_service: FleetService | None = None,
    ) -> None:
        self.repository = repository or TelemetryRepository()
        self.fleet_service = fleet_service or FleetService()

    def ingest(
        self,
        session: Session,
        payload: TelemetryRequest,
        raw_payload: dict[str, Any],
    ) -> IngestionResult:
        self.fleet_service.require_active_vehicle(session, payload.vehicle_id)

        inserted = self.repository.insert_if_absent(
            session,
            event_id=payload.event_id,
            vehicle_id=payload.vehicle_id,
            recorded_at=payload.recorded_at,
            latitude=payload.latitude,
            longitude=payload.longitude,
            speed_kph=payload.normalized_speed_kph,
            heading_degrees=payload.normalized_heading_degrees,
            raw_payload=raw_payload,
        )
        stored = self.repository.get_by_event_id(session, payload.event_id)
        if stored is None:
            session.rollback()
            raise RuntimeError("Telemetry event could not be read after insertion.")

        if not inserted and not self._semantically_equal(stored, payload):
            session.rollback()
            raise DomainError(
                status_code=409,
                code="event_id_conflict",
                message=(
                    "The event_id already exists with different telemetry."
                ),
            )

        session.commit()
        return IngestionResult(
            telemetry=stored,
            disposition="accepted" if inserted else "duplicate",
        )

    def latest_status(
        self,
        session: Session,
        vehicle_id: UUID,
    ) -> StatusResult:
        # Historical status remains readable when lifecycle management deactivates
        # a vehicle; only new telemetry ingestion requires an active vehicle.
        vehicle = self.fleet_service.require_vehicle(session, vehicle_id)
        telemetry = self.repository.get_latest_for_vehicle(session, vehicle_id)
        return StatusResult(vehicle=vehicle, telemetry=telemetry)

    @staticmethod
    def _semantically_equal(
        stored: StoredTelemetry,
        payload: TelemetryRequest,
    ) -> bool:
        stored_timestamp = stored.recorded_at.astimezone(timezone.utc)
        return (
            stored.vehicle_id == payload.vehicle_id
            and stored_timestamp == payload.recorded_at
            and Decimal(str(stored.latitude)) == payload.latitude
            and Decimal(str(stored.longitude)) == payload.longitude
            and stored.speed_kph == payload.normalized_speed_kph
            and stored.heading_degrees
            == payload.normalized_heading_degrees
        )


def is_stale(
    telemetry: StoredTelemetry,
    *,
    stale_after_seconds: int,
    now: datetime | None = None,
) -> bool:
    current_time = now or datetime.now(timezone.utc)
    recorded_at = telemetry.recorded_at.astimezone(timezone.utc)
    return (current_time - recorded_at).total_seconds() > stale_after_seconds
