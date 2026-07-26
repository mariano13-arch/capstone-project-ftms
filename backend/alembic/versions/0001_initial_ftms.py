"""Create the initial fleet and telemetry schemas.

Revision ID: 0001_initial_ftms
Revises:
Create Date: 2026-07-27
"""

from typing import Sequence

import sqlalchemy as sa
from alembic import op
from geoalchemy2 import Geography
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_ftms"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE SCHEMA IF NOT EXISTS fleet")
    op.execute("CREATE SCHEMA IF NOT EXISTS telemetry")

    op.create_table(
        "vehicles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_code", sa.String(length=32), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.true(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "vehicle_code ~ '^[A-Z0-9][A-Z0-9-]{2,31}$'",
            name="vehicle_code_format",
        ),
        sa.CheckConstraint(
            "length(btrim(display_name)) > 0",
            name="display_name_not_blank",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_vehicles"),
        sa.UniqueConstraint("vehicle_code", name="uq_vehicles_vehicle_code"),
        schema="fleet",
    )

    op.create_table(
        "events",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(always=True),
            nullable=False,
        ),
        sa.Column("event_id", sa.Uuid(), nullable=False),
        sa.Column("vehicle_id", sa.Uuid(), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "received_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("clock_timestamp()"),
            nullable=False,
        ),
        sa.Column(
            "location",
            Geography(
                geometry_type="POINT",
                srid=4326,
                spatial_index=False,
            ),
            nullable=False,
        ),
        sa.Column("speed_kph", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column(
            "heading_degrees",
            sa.Numeric(precision=5, scale=2),
            nullable=False,
        ),
        sa.Column("raw_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.CheckConstraint(
            "speed_kph >= 0 AND speed_kph <= 300",
            name="speed_kph_range",
        ),
        sa.CheckConstraint(
            "heading_degrees >= 0 AND heading_degrees < 360",
            name="heading_degrees_range",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(raw_payload) = 'object'",
            name="raw_payload_object",
        ),
        sa.ForeignKeyConstraint(
            ["vehicle_id"],
            ["fleet.vehicles.id"],
            name="fk_events_vehicle_id_vehicles",
            onupdate="RESTRICT",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_events"),
        sa.UniqueConstraint("event_id", name="uq_events_event_id"),
        schema="telemetry",
    )
    op.execute(
        """
        CREATE INDEX ix_telemetry_events_latest
        ON telemetry.events
        (vehicle_id, recorded_at DESC, received_at DESC, id DESC)
        """
    )
    op.create_index(
        "ix_telemetry_events_location_gist",
        "events",
        ["location"],
        unique=False,
        schema="telemetry",
        postgresql_using="gist",
    )


def downgrade() -> None:
    op.drop_index(
        "ix_telemetry_events_location_gist",
        table_name="events",
        schema="telemetry",
    )
    op.drop_index(
        "ix_telemetry_events_latest",
        table_name="events",
        schema="telemetry",
    )
    op.drop_table("events", schema="telemetry")
    op.drop_table("vehicles", schema="fleet")
    op.execute("DROP SCHEMA telemetry")
    op.execute("DROP SCHEMA fleet")
