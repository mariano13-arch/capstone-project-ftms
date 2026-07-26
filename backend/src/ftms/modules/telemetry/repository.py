from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from geoalchemy2 import Geography, Geometry
from sqlalchemy import cast, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from ftms.modules.telemetry.models import TelemetryEvent


@dataclass(frozen=True)
class StoredTelemetry:
    id: int
    event_id: UUID
    vehicle_id: UUID
    recorded_at: datetime
    received_at: datetime
    latitude: float
    longitude: float
    speed_kph: Decimal
    heading_degrees: Decimal
    raw_payload: dict[str, Any]


def _stored_telemetry_columns():
    location_as_geometry = cast(
        TelemetryEvent.location,
        Geometry(geometry_type="POINT", srid=4326),
    )
    return (
        TelemetryEvent.id,
        TelemetryEvent.event_id,
        TelemetryEvent.vehicle_id,
        TelemetryEvent.recorded_at,
        TelemetryEvent.received_at,
        func.ST_Y(location_as_geometry).label("latitude"),
        func.ST_X(location_as_geometry).label("longitude"),
        TelemetryEvent.speed_kph,
        TelemetryEvent.heading_degrees,
        TelemetryEvent.raw_payload,
    )


def _to_stored(row) -> StoredTelemetry:
    return StoredTelemetry(
        id=row.id,
        event_id=row.event_id,
        vehicle_id=row.vehicle_id,
        recorded_at=row.recorded_at,
        received_at=row.received_at,
        latitude=float(row.latitude),
        longitude=float(row.longitude),
        speed_kph=row.speed_kph,
        heading_degrees=row.heading_degrees,
        raw_payload=row.raw_payload,
    )


class TelemetryRepository:
    @staticmethod
    def insert_if_absent(
        session: Session,
        *,
        event_id: UUID,
        vehicle_id: UUID,
        recorded_at: datetime,
        latitude: Decimal,
        longitude: Decimal,
        speed_kph: Decimal,
        heading_degrees: Decimal,
        raw_payload: dict[str, Any],
    ) -> bool:
        point = cast(
            func.ST_SetSRID(
                func.ST_MakePoint(float(longitude), float(latitude)),
                4326,
            ),
            Geography(geometry_type="POINT", srid=4326),
        )
        statement = (
            insert(TelemetryEvent)
            .values(
                event_id=event_id,
                vehicle_id=vehicle_id,
                recorded_at=recorded_at,
                location=point,
                speed_kph=speed_kph,
                heading_degrees=heading_degrees,
                raw_payload=raw_payload,
            )
            .on_conflict_do_nothing(index_elements=["event_id"])
            .returning(TelemetryEvent.id)
        )
        return session.execute(statement).scalar_one_or_none() is not None

    @staticmethod
    def get_by_event_id(
        session: Session,
        event_id: UUID,
    ) -> StoredTelemetry | None:
        row = session.execute(
            select(*_stored_telemetry_columns()).where(
                TelemetryEvent.event_id == event_id
            )
        ).one_or_none()
        return _to_stored(row) if row else None

    @staticmethod
    def get_latest_for_vehicle(
        session: Session,
        vehicle_id: UUID,
    ) -> StoredTelemetry | None:
        row = session.execute(
            select(*_stored_telemetry_columns())
            .where(TelemetryEvent.vehicle_id == vehicle_id)
            .order_by(
                TelemetryEvent.recorded_at.desc(),
                TelemetryEvent.received_at.desc(),
                TelemetryEvent.id.desc(),
            )
            .limit(1)
        ).one_or_none()
        return _to_stored(row) if row else None
