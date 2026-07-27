from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

VehicleType = Literal["sedan", "suv", "van", "shuttle", "truck", "other"]
ServiceStatus = Literal["available", "maintenance", "out_of_service"]


def _clean(value: str | None, *, upper: bool = False) -> str | None:
    if value is None:
        return None
    result = value.strip()
    if not result:
        return None
    return result.upper() if upper else result


class VehicleCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    vehicle_code: str = Field(min_length=3, max_length=32, pattern=r"^[A-Z0-9][A-Z0-9-]{2,31}$")
    display_name: str = Field(min_length=1, max_length=120)
    plate_number: str = Field(min_length=1, max_length=20)
    vehicle_type: VehicleType
    make: str | None = Field(default=None, max_length=80)
    model: str | None = Field(default=None, max_length=80)
    model_year: int | None = Field(default=None, ge=1980, le=2100)
    passenger_capacity: int | None = Field(default=None, ge=1, le=100)
    service_status: ServiceStatus = "available"

    @field_validator("vehicle_code", "plate_number", mode="before")
    @classmethod
    def normalize_upper(cls, value: object) -> object:
        return _clean(value, upper=True) if isinstance(value, str) else value

    @field_validator("display_name", "make", "model", mode="before")
    @classmethod
    def normalize_text(cls, value: object) -> object:
        return _clean(value) if isinstance(value, str) else value


class VehicleUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    vehicle_code: str | None = Field(default=None, min_length=3, max_length=32, pattern=r"^[A-Z0-9][A-Z0-9-]{2,31}$")
    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    plate_number: str | None = Field(default=None, min_length=1, max_length=20)
    vehicle_type: VehicleType | None = None
    make: str | None = Field(default=None, max_length=80)
    model: str | None = Field(default=None, max_length=80)
    model_year: int | None = Field(default=None, ge=1980, le=2100)
    passenger_capacity: int | None = Field(default=None, ge=1, le=100)
    service_status: ServiceStatus | None = None

    @field_validator("vehicle_code", "plate_number", mode="before")
    @classmethod
    def normalize_upper(cls, value: object) -> object:
        return _clean(value, upper=True) if isinstance(value, str) else value

    @field_validator("display_name", "make", "model", mode="before")
    @classmethod
    def normalize_text(cls, value: object) -> object:
        return _clean(value) if isinstance(value, str) else value


class VehicleActivation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_active: bool


class VehicleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    vehicle_code: str
    display_name: str
    plate_number: str | None
    vehicle_type: VehicleType | None
    make: str | None
    model: str | None
    model_year: int | None
    passenger_capacity: int | None
    service_status: ServiceStatus
    is_active: bool
    created_at: datetime
    updated_at: datetime


class VehicleEnvelope(BaseModel):
    data: VehicleResponse


class PaginationMeta(BaseModel):
    total: int
    limit: int
    offset: int


class VehicleListEnvelope(BaseModel):
    data: list[VehicleResponse]
    meta: PaginationMeta
