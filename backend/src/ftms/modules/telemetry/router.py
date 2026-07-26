from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from ftms.core.config import get_settings
from ftms.core.database import get_db
from ftms.modules.telemetry.schemas import (
    LatestTelemetry,
    TelemetryAcknowledgement,
    TelemetryAcknowledgementEnvelope,
    TelemetryRequest,
    VehicleStatus,
    VehicleStatusEnvelope,
)
from ftms.modules.telemetry.service import TelemetryService, is_stale

router = APIRouter(prefix="/api/v1", tags=["telemetry"])
service = TelemetryService()


@router.post(
    "/telemetry",
    response_model=TelemetryAcknowledgementEnvelope,
    status_code=201,
    responses={
        200: {"description": "Equivalent event was already accepted."},
        404: {"description": "Vehicle was not found."},
        409: {"description": "Event ID has conflicting telemetry."},
        413: {"description": "Payload is too large."},
        415: {"description": "Content type is not application/json."},
        422: {"description": "Request validation failed."},
    },
)
async def submit_telemetry(
    payload: TelemetryRequest,
    request: Request,
    response: Response,
    session: Session = Depends(get_db),
) -> TelemetryAcknowledgementEnvelope:
    accepted_json: Any = await request.json()
    result = service.ingest(session, payload, accepted_json)
    response.status_code = 201 if result.disposition == "accepted" else 200
    telemetry = result.telemetry
    return TelemetryAcknowledgementEnvelope(
        data=TelemetryAcknowledgement(
            telemetry_id=telemetry.id,
            event_id=telemetry.event_id,
            vehicle_id=telemetry.vehicle_id,
            recorded_at=telemetry.recorded_at,
            received_at=telemetry.received_at,
            disposition=result.disposition,
        )
    )


@router.get(
    "/vehicles/{vehicle_id}/status",
    response_model=VehicleStatusEnvelope,
    responses={
        404: {"description": "Vehicle was not found."},
        422: {"description": "Path validation failed."},
    },
)
def latest_vehicle_status(
    vehicle_id: UUID,
    session: Session = Depends(get_db),
) -> VehicleStatusEnvelope:
    settings = get_settings()
    result = service.latest_status(session, vehicle_id)
    telemetry = result.telemetry
    latest = (
        LatestTelemetry(
            event_id=telemetry.event_id,
            recorded_at=telemetry.recorded_at,
            received_at=telemetry.received_at,
            latitude=telemetry.latitude,
            longitude=telemetry.longitude,
            speed_kph=float(telemetry.speed_kph),
            heading_degrees=float(telemetry.heading_degrees),
        )
        if telemetry
        else None
    )
    return VehicleStatusEnvelope(
        data=VehicleStatus(
            vehicle_id=result.vehicle.id,
            vehicle_code=result.vehicle.vehicle_code,
            display_name=result.vehicle.display_name,
            latest_telemetry=latest,
            is_stale=(
                is_stale(
                    telemetry,
                    stale_after_seconds=settings.stale_after_seconds,
                )
                if telemetry
                else None
            ),
            stale_after_seconds=settings.stale_after_seconds,
        )
    )
