"""Add vehicle management fields.

Revision ID: 0003_vehicle_management
Revises: 0002_authentication
Create Date: 2026-07-27
"""

from typing import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_vehicle_management"
down_revision: str | None = "0002_authentication"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("vehicles", sa.Column("plate_number", sa.String(20)), schema="fleet")
    op.add_column("vehicles", sa.Column("vehicle_type", sa.String(24)), schema="fleet")
    op.add_column("vehicles", sa.Column("make", sa.String(80)), schema="fleet")
    op.add_column("vehicles", sa.Column("model", sa.String(80)), schema="fleet")
    op.add_column("vehicles", sa.Column("model_year", sa.Integer()), schema="fleet")
    op.add_column("vehicles", sa.Column("passenger_capacity", sa.Integer()), schema="fleet")
    op.add_column(
        "vehicles",
        sa.Column(
            "service_status",
            sa.String(24),
            nullable=False,
            server_default="available",
        ),
        schema="fleet",
    )
    op.add_column(
        "vehicles",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        schema="fleet",
    )
    op.create_unique_constraint(
        "uq_fleet_vehicles_plate_number", "vehicles", ["plate_number"], schema="fleet"
    )
    op.create_check_constraint(
        "plate_number_normalized",
        "vehicles",
        "plate_number IS NULL OR (plate_number = upper(btrim(plate_number)) AND length(plate_number) > 0)",
        schema="fleet",
    )
    op.create_check_constraint(
        "vehicle_type_supported",
        "vehicles",
        "vehicle_type IS NULL OR vehicle_type IN ('sedan','suv','van','shuttle','truck','other')",
        schema="fleet",
    )
    for column in ("make", "model"):
        op.create_check_constraint(
            f"{column}_normalized",
            "vehicles",
            f"{column} IS NULL OR ({column} = btrim({column}) AND length({column}) > 0)",
            schema="fleet",
        )
    op.create_check_constraint(
        "model_year_range",
        "vehicles",
        "model_year IS NULL OR model_year BETWEEN 1980 AND 2100",
        schema="fleet",
    )
    op.create_check_constraint(
        "passenger_capacity_range",
        "vehicles",
        "passenger_capacity IS NULL OR passenger_capacity BETWEEN 1 AND 100",
        schema="fleet",
    )
    op.create_check_constraint(
        "service_status_supported",
        "vehicles",
        "service_status IN ('available','maintenance','out_of_service')",
        schema="fleet",
    )


def downgrade() -> None:
    for name in (
        "service_status_supported",
        "passenger_capacity_range",
        "model_year_range",
        "model_normalized",
        "make_normalized",
        "vehicle_type_supported",
        "plate_number_normalized",
    ):
        op.drop_constraint(name, "vehicles", schema="fleet", type_="check")
    op.drop_constraint(
        "uq_fleet_vehicles_plate_number", "vehicles", schema="fleet", type_="unique"
    )
    for column in (
        "updated_at",
        "service_status",
        "passenger_capacity",
        "model_year",
        "model",
        "make",
        "vehicle_type",
        "plate_number",
    ):
        op.drop_column("vehicles", column, schema="fleet")
