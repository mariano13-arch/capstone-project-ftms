from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


@pytest.fixture(scope="session")
def integration_engine() -> Generator[Engine, None, None]:
    database_url = os.getenv("FTMS_TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("FTMS_TEST_DATABASE_URL is required for PostGIS integration tests")

    engine = create_engine(database_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()
