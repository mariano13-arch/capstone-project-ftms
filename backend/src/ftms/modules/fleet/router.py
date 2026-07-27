from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ftms.core.database import get_db
from ftms.modules.auth.dependencies import get_current_user
from ftms.modules.auth.models import User
from ftms.modules.fleet.schemas import (
    PaginationMeta,
    ServiceStatus,
    VehicleActivation,
    VehicleCreate,
    VehicleEnvelope,
    VehicleListEnvelope,
    VehicleResponse,
    VehicleType,
    VehicleUpdate,
)
from ftms.modules.fleet.service import FleetService

router = APIRouter(prefix="/api/v1/vehicles", tags=["vehicles"])
service = FleetService()


def envelope(vehicle: object) -> VehicleEnvelope:
    return VehicleEnvelope(data=VehicleResponse.model_validate(vehicle))


@router.get("", response_model=VehicleListEnvelope)
def list_vehicles(
    search: str | None = Query(default=None, max_length=120),
    vehicle_type: VehicleType | None = None,
    service_status: ServiceStatus | None = None,
    is_active: bool | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
    session: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> VehicleListEnvelope:
    vehicles, total = service.list_vehicles(
        session,
        search=search,
        vehicle_type=vehicle_type,
        service_status=service_status,
        is_active=is_active,
        limit=limit,
        offset=offset,
    )
    return VehicleListEnvelope(
        data=[VehicleResponse.model_validate(item) for item in vehicles],
        meta=PaginationMeta(total=total, limit=limit, offset=offset),
    )


@router.get("/{vehicle_id}", response_model=VehicleEnvelope)
def get_vehicle(
    vehicle_id: UUID,
    session: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> VehicleEnvelope:
    return envelope(service.require_vehicle(session, vehicle_id))


@router.post("", status_code=201, response_model=VehicleEnvelope)
def create_vehicle(
    payload: VehicleCreate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> VehicleEnvelope:
    return envelope(service.create_vehicle(session, payload, user))


@router.patch("/{vehicle_id}", response_model=VehicleEnvelope)
def update_vehicle(
    vehicle_id: UUID,
    payload: VehicleUpdate,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> VehicleEnvelope:
    return envelope(service.update_vehicle(session, vehicle_id, payload, user))


@router.patch("/{vehicle_id}/activation", response_model=VehicleEnvelope)
def activate_vehicle(
    vehicle_id: UUID,
    payload: VehicleActivation,
    session: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> VehicleEnvelope:
    return envelope(service.set_active(session, vehicle_id, payload.is_active, user))
