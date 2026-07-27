from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from ftms.core.errors import DomainError
from ftms.modules.fleet.schemas import VehicleCreate, VehicleUpdate
from ftms.modules.fleet.service import FleetService


def admin():
    return SimpleNamespace(role="super_admin")


def payload(**changes):
    values = {
        "vehicle_code": " ftms-001 ",
        "display_name": " Hotel Shuttle ",
        "plate_number": " abc-123 ",
        "vehicle_type": "shuttle",
    }
    values.update(changes)
    return VehicleCreate.model_validate(values)


def test_create_schema_normalizes_identifiers_and_optional_text() -> None:
    result = payload(make=" Toyota ", model="  ")
    assert result.vehicle_code == "FTMS-001"
    assert result.plate_number == "ABC-123"
    assert result.display_name == "Hotel Shuttle"
    assert result.make == "Toyota"
    assert result.model is None


@pytest.mark.parametrize(
    "changes",
    [
        {"model_year": 1979},
        {"passenger_capacity": 101},
        {"vehicle_type": "bus"},
        {"service_status": "retired"},
    ],
)
def test_create_schema_rejects_unsupported_values(changes) -> None:
    with pytest.raises(ValidationError):
        payload(**changes)


def test_partial_update_distinguishes_omitted_and_explicit_null() -> None:
    update = VehicleUpdate.model_validate({"make": None})
    assert update.model_dump(exclude_unset=True) == {"make": None}
    assert "model" not in update.model_fields_set


def test_mutations_require_super_admin() -> None:
    service = FleetService(Mock())
    with pytest.raises(DomainError) as error:
        service.create_vehicle(Mock(), payload(), SimpleNamespace(role="viewer"))
    assert error.value.status_code == 403
    assert error.value.code == "insufficient_role"


def test_duplicate_code_returns_stable_conflict() -> None:
    existing = SimpleNamespace(id=uuid4())
    repository = Mock()
    repository.find_by_code.return_value = existing
    service = FleetService(repository)
    with pytest.raises(DomainError) as error:
        service.create_vehicle(Mock(), payload(), admin())
    assert error.value.status_code == 409
    assert error.value.code == "vehicle_conflict"
    assert error.value.details == {"field": "vehicle_code"}
