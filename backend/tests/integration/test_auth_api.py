from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from ftms.core.database import get_db
from ftms.main import app
from ftms.modules.auth.models import AuthSession, User
from ftms.modules.auth.security import hash_session_token, verify_password
from ftms.scripts.seed_development import seed_super_admin

pytestmark = pytest.mark.integration


def test_login_me_logout_round_trip(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    email = f"admin-{uuid4().hex}@example.com"
    password = "integration-development-password"
    with Session(integration_engine) as owner_session:
        user = seed_super_admin(
            owner_session,
            email=email,
            password=password,
            display_name="Integration Super Admin",
        )
        user_id = user.id
        password_hash = user.password_hash

    assert password_hash != password
    assert verify_password(password_hash, password)

    def override_database():
        with Session(runtime_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_database
    try:
        with TestClient(app) as client:
            login = client.post(
                "/api/v1/auth/login",
                json={"email": email.upper(), "password": password},
            )
            assert login.status_code == 200
            assert login.json()["data"]["role"] == "super_admin"
            raw_token = client.cookies.get("ftms_session")
            assert raw_token

            me = client.get("/api/v1/auth/me")
            assert me.status_code == 200
            assert me.json()["data"]["id"] == str(user_id)

            with integration_engine.connect() as connection:
                stored_hash = connection.scalar(
                    select(AuthSession.token_hash).where(
                        AuthSession.user_id == user_id
                    )
                )
            assert stored_hash == hash_session_token(raw_token)
            assert stored_hash != raw_token

            logout = client.post("/api/v1/auth/logout")
            assert logout.status_code == 204
            assert client.get("/api/v1/auth/me").status_code == 401

        with integration_engine.connect() as connection:
            session_count = connection.scalar(
                text(
                    "SELECT count(*) FROM auth.sessions WHERE user_id = :user_id"
                ),
                {"user_id": user_id},
            )
        assert session_count == 0
    finally:
        app.dependency_overrides.clear()


def test_invalid_credentials_and_disabled_account(
    integration_engine: Engine,
    runtime_engine: Engine,
) -> None:
    email = f"disabled-{uuid4().hex}@example.com"
    password = "integration-development-password"
    with Session(integration_engine) as owner_session:
        user = seed_super_admin(
            owner_session,
            email=email,
            password=password,
            display_name="Disabled Super Admin",
        )
        user.is_active = False
        owner_session.commit()

    def override_database():
        with Session(runtime_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_database
    try:
        with TestClient(app) as client:
            invalid = client.post(
                "/api/v1/auth/login",
                json={"email": email, "password": "wrong-password"},
            )
            disabled = client.post(
                "/api/v1/auth/login",
                json={"email": email, "password": password},
            )
    finally:
        app.dependency_overrides.clear()

    assert invalid.status_code == 401
    assert invalid.json()["error"]["code"] == "invalid_credentials"
    assert disabled.status_code == 403
    assert disabled.json()["error"]["code"] == "account_disabled"
