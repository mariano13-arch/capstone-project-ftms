from __future__ import annotations

import logging
import os
from dataclasses import dataclass

import psycopg
from psycopg import ClientCursor, sql

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class BootstrapSettings:
    host: str
    port: int
    database: str
    owner_user: str
    owner_password: str
    app_user: str
    app_password: str

    @classmethod
    def from_environment(cls) -> "BootstrapSettings":
        return cls(
            host=_required("FTMS_DB_HOST"),
            port=int(os.getenv("FTMS_DB_PORT", "5432")),
            database=_required("POSTGRES_DB"),
            owner_user=_required("FTMS_DB_USER"),
            owner_password=_required("FTMS_DB_PASSWORD"),
            app_user=_required("FTMS_APP_DB_USER"),
            app_password=_required("FTMS_APP_DB_PASSWORD"),
        )


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} must be set and nonblank")
    return value


def bootstrap_database_role(settings: BootstrapSettings) -> None:
    with psycopg.connect(
        host=settings.host,
        port=settings.port,
        dbname=settings.database,
        user=settings.owner_user,
        password=settings.owner_password,
        autocommit=True,
        cursor_factory=ClientCursor,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = %s)",
                (settings.app_user,),
            )
            role_exists = bool(cursor.fetchone()[0])
            role_identifier = sql.Identifier(settings.app_user)
            database_identifier = sql.Identifier(settings.database)

            if not role_exists:
                cursor.execute(
                    sql.SQL("CREATE ROLE {}").format(role_identifier)
                )

            cursor.execute(
                sql.SQL(
                    """
                    ALTER ROLE {} WITH
                    LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
                    NOINHERIT NOREPLICATION NOBYPASSRLS PASSWORD %s
                    """
                ).format(role_identifier),
                (settings.app_password,),
            )

            cursor.execute(
                sql.SQL(
                    "REVOKE CONNECT, TEMPORARY ON DATABASE {} FROM PUBLIC"
                ).format(database_identifier)
            )
            cursor.execute(
                sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                    database_identifier,
                    role_identifier,
                )
            )
            cursor.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            cursor.execute(
                "REVOKE ALL ON SCHEMA auth, fleet, telemetry FROM PUBLIC"
            )
            cursor.execute(
                sql.SQL(
                    """
                    REVOKE ALL ON ALL TABLES
                    IN SCHEMA auth, fleet, telemetry FROM {}
                    """
                ).format(role_identifier)
            )
            cursor.execute(
                sql.SQL(
                    """
                    REVOKE ALL ON ALL SEQUENCES
                    IN SCHEMA auth, fleet, telemetry FROM {}
                    """
                ).format(role_identifier)
            )
            cursor.execute(
                sql.SQL(
                    "GRANT USAGE ON SCHEMA auth, fleet, telemetry TO {}"
                ).format(role_identifier)
            )
            cursor.execute(
                sql.SQL("GRANT SELECT ON auth.users TO {}").format(
                    role_identifier
                )
            )
            cursor.execute(
                sql.SQL(
                    "GRANT SELECT, INSERT, DELETE ON auth.sessions TO {}"
                ).format(role_identifier)
            )
            cursor.execute(
                sql.SQL("GRANT SELECT, INSERT, UPDATE ON fleet.vehicles TO {}").format(
                    role_identifier
                )
            )
            cursor.execute(
                sql.SQL(
                    "GRANT SELECT, INSERT ON telemetry.events TO {}"
                ).format(role_identifier)
            )
            cursor.execute(
                sql.SQL(
                    """
                    GRANT USAGE, SELECT
                    ON SEQUENCE telemetry.events_id_seq TO {}
                    """
                ).format(role_identifier)
            )

    LOGGER.info(
        "Runtime database role %s is configured for database %s.",
        settings.app_user,
        settings.database,
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    bootstrap_database_role(BootstrapSettings.from_environment())


if __name__ == "__main__":
    main()
