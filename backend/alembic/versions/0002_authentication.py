"""Add authentication users and database-backed sessions.

Revision ID: 0002_authentication
Revises: 0001_initial_ftms
Create Date: 2026-07-27
"""

from typing import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_authentication"
down_revision: str | None = "0001_initial_ftms"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS auth")
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column(
            "role",
            sa.String(length=32),
            server_default="super_admin",
            nullable=False,
        ),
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
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "email = lower(btrim(email))",
            name="email_normalized",
        ),
        sa.CheckConstraint(
            "length(email) > 3",
            name="email_not_blank",
        ),
        sa.CheckConstraint(
            "length(password_hash) > 0",
            name="password_hash_not_blank",
        ),
        sa.CheckConstraint(
            "length(btrim(display_name)) > 0",
            name="display_name_not_blank",
        ),
        sa.CheckConstraint(
            "role IN ('super_admin')",
            name="role_supported",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_auth_users"),
        sa.UniqueConstraint("email", name="uq_auth_users_email"),
        schema="auth",
    )
    op.create_table(
        "sessions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "token_hash ~ '^[0-9a-f]{64}$'",
            name="token_hash_sha256",
        ),
        sa.CheckConstraint(
            "expires_at > created_at",
            name="expires_after_creation",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["auth.users.id"],
            name="fk_auth_sessions_user_id_users",
            onupdate="RESTRICT",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_auth_sessions"),
        sa.UniqueConstraint(
            "token_hash",
            name="uq_auth_sessions_token_hash",
        ),
        schema="auth",
    )
    op.create_index(
        "ix_auth_sessions_user_id",
        "sessions",
        ["user_id"],
        schema="auth",
    )
    op.create_index(
        "ix_auth_sessions_expires_at",
        "sessions",
        ["expires_at"],
        schema="auth",
    )


def downgrade() -> None:
    op.drop_index(
        "ix_auth_sessions_expires_at",
        table_name="sessions",
        schema="auth",
    )
    op.drop_index(
        "ix_auth_sessions_user_id",
        table_name="sessions",
        schema="auth",
    )
    op.drop_table("sessions", schema="auth")
    op.drop_table("users", schema="auth")
    op.execute("DROP SCHEMA auth")
