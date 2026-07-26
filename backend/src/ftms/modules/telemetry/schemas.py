from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

TWO_DECIMAL_PLACES = Decimal("0.01")


class TelemetryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: UUID
    vehicle_id: UUID
    recorded_at: datetime
    latitude: Decimal = Field(
        ge=Decimal("-90"),
        le=Decimal("90"),
        allow_inf_nan=False,
    )
    longitude: Decimal = Field(
        ge=Decimal("-180"),
        le=Decimal("180"),
        allow_inf_nan=False,
    )
    speed_kph: Decimal = Field(
        ge=Decimal("0"),
        le=Decimal("300"),
        allow_inf_nan=False,
    )
    heading_degrees: Decimal = Field(
        ge=Decimal("0"),
        lt=Decimal("360"),
        allow_inf_nan=False,
    )

    @field_validator("recorded_at")
    @classmethod
    def validate_recorded_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("recorded_at must include a timezone offset")

        normalized = value.astimezone(timezone.utc)
        now = datetime.now(timezone.utc)
        if normalized < now - timedelta(days=30):
            raise ValueError("recorded_at must not be more than 30 days old")
        if normalized > now + timedelta(minutes=5):
            raise ValueError(
                "recorded_at must not be more than 5 minutes in the future"
            )
        return normalized

    @property
    def normalized_speed_kph(self) -> Decimal:
        return self.speed_kph.quantize(TWO_DECIMAL_PLACES)

    @property
    def normalized_heading_degrees(self) -> Decimal:
        return self.heading_degrees.quantize(TWO_DECIMAL_PLACES)


class TelemetryAcknowledgement(BaseModel):
    telemetry_id: int
    event_id: UUID
    vehicle_id: UUID
    recorded_at: datetime
    received_at: datetime
    disposition: Literal["accepted", "duplicate"]


class TelemetryAcknowledgementEnvelope(BaseModel):
    data: TelemetryAcknowledgement


class LatestTelemetry(BaseModel):
    event_id: UUID
    recorded_at: datetime
    received_at: datetime
    latitude: float
    longitude: float
    speed_kph: float
    heading_degrees: float


class VehicleStatus(BaseModel):
    vehicle_id: UUID
    vehicle_code: str
    display_name: str
    latest_telemetry: LatestTelemetry | None
    is_stale: bool | None
    stale_after_seconds: int


class VehicleStatusEnvelope(BaseModel):
    data: VehicleStatus
