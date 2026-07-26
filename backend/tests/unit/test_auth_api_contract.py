from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from ftms.core.config import Settings, get_settings
from ftms.core.database import get_db
from ftms.main import app
from ftms.modules.auth import router as auth_router
from ftms.modules.auth.service import LoginResult

client = TestClient(app)


def override_database():
    yield object()


def make_user():
    return SimpleNamespace(
        id=uuid4(),
        email="admin@example.com",
        display_name="Development Super Admin",
        role="super_admin",
    )


def test_login_validation_uses_stable_error_envelope() -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "not-an-email", "password": ""},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_me_without_cookie_is_unauthenticated() -> None:
    app.dependency_overrides[get_db] = override_database
    try:
        response = client.get("/api/v1/auth/me")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json()["error"] == {
        "code": "unauthenticated",
        "message": "Authentication is required.",
    }


def test_login_sets_secure_capable_session_cookie(monkeypatch) -> None:
    user = make_user()
    monkeypatch.setattr(
        auth_router.service,
        "login",
        lambda *_args, **_kwargs: LoginResult(
            user=user,
            session_token="opaque-session-token",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=12),
        ),
    )
    app.dependency_overrides[get_db] = override_database
    app.dependency_overrides[get_settings] = lambda: Settings(
        FTMS_SESSION_COOKIE_SECURE=True
    )
    try:
        response = client.post(
            "/api/v1/auth/login",
            json={
                "email": "ADMIN@example.com",
                "password": "development-password",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    cookie = response.headers["set-cookie"]
    assert "ftms_session=opaque-session-token" in cookie
    assert "HttpOnly" in cookie
    assert "Secure" in cookie
    assert "SameSite=lax" in cookie
    assert "Max-Age=43200" in cookie
