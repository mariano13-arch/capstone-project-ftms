from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path
from uuid import uuid4

import pytest
import psycopg
from alembic import command
from alembic.config import Config
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, URL, make_url

from ftms.scripts.bootstrap_database_role import (
    BootstrapSettings,
    bootstrap_database_role,
)

BACKEND_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def integration_engine() -> Generator[Engine, None, None]:
    owner_database_url = os.getenv("FTMS_TEST_DATABASE_URL")
    if not owner_database_url and os.getenv("FTMS_RUN_INTEGRATION") == "1":
        owner_database_url = URL.create(
            "postgresql+psycopg",
            username=os.getenv("FTMS_DB_USER", "ftms_owner"),
            password=os.getenv(
                "FTMS_DB_PASSWORD",
                "dev-only-owner-password",
            ),
            host=os.getenv("FTMS_DB_HOST", "db"),
            port=int(os.getenv("FTMS_DB_PORT", "5432")),
            database=os.getenv("POSTGRES_DB", "ftms"),
        ).render_as_string(hide_password=False)
    if not owner_database_url:
        pytest.skip("FTMS_TEST_DATABASE_URL is required for PostGIS integration tests")

    base_url = make_url(owner_database_url)
    if not base_url.username or not base_url.database:
        raise RuntimeError(
            "FTMS_TEST_DATABASE_URL requires an owner user and database."
        )
    test_database = f"ftms_test_{uuid4().hex}"
    connection_arguments = {
        "host": base_url.host or "localhost",
        "port": base_url.port or 5432,
        "dbname": base_url.database,
        "user": base_url.username,
        "password": base_url.password or "",
        "autocommit": True,
    }

    with psycopg.connect(**connection_arguments) as admin_connection:
        admin_connection.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(test_database))
        )

    test_url = base_url.set(database=test_database)
    alembic_config = Config(str(BACKEND_ROOT / "alembic.ini"))
    alembic_config.set_main_option(
        "script_location",
        str(BACKEND_ROOT / "alembic"),
    )
    alembic_config.set_main_option(
        "sqlalchemy.url",
        test_url.render_as_string(hide_password=False).replace("%", "%%"),
    )
    command.upgrade(alembic_config, "head")

    app_user = os.getenv("FTMS_APP_DB_USER", "ftms_app")
    app_password = os.getenv(
        "FTMS_APP_DB_PASSWORD",
        "dev-only-app-password",
    )
    bootstrap_database_role(
        BootstrapSettings(
            host=base_url.host or "localhost",
            port=base_url.port or 5432,
            database=test_database,
            owner_user=base_url.username,
            owner_password=base_url.password or "",
            app_user=app_user,
            app_password=app_password,
        )
    )

    engine = create_engine(test_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()
        if not test_database.startswith("ftms_test_"):
            raise RuntimeError("Refusing to remove an unexpected database.")
        with psycopg.connect(**connection_arguments) as admin_connection:
            admin_connection.execute(
                """
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = %s AND pid <> pg_backend_pid()
                """,
                (test_database,),
            )
            admin_connection.execute(
                sql.SQL("DROP DATABASE {}").format(
                    sql.Identifier(test_database)
                )
            )


@pytest.fixture(scope="session")
def runtime_engine(
    integration_engine: Engine,
) -> Generator[Engine, None, None]:
    runtime_url = integration_engine.url.set(
        username=os.getenv("FTMS_APP_DB_USER", "ftms_app"),
        password=os.getenv(
            "FTMS_APP_DB_PASSWORD",
            "dev-only-app-password",
        ),
    )
    engine = create_engine(runtime_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()
