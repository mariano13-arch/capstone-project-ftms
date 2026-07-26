from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from ftms.core.errors import DomainError
from ftms.modules.auth.security import hash_password
from ftms.modules.auth.service import AuthService


def make_user(*, active: bool = True):
    return SimpleNamespace(
        id=uuid4(),
        email="admin@example.com",
        password_hash=hash_password("development-password"),
        display_name="Development Super Admin",
        role="super_admin",
        is_active=active,
    )


def test_login_normalizes_email_and_creates_hashed_session() -> None:
    user = make_user()
    repository = Mock()
    repository.get_user_by_email.return_value = user
    session = Mock()
    service = AuthService(repository)

    result = service.login(
        session,
        email="  ADMIN@EXAMPLE.COM ",
        password="development-password",
        session_ttl_hours=12,
    )

    repository.get_user_by_email.assert_called_once_with(
        session,
        "admin@example.com",
    )
    created = repository.create_session.call_args.kwargs
    assert created["user_id"] == user.id
    assert len(created["token_hash"]) == 64
    assert result.session_token not in created["token_hash"]
    session.commit.assert_called_once()


@pytest.mark.parametrize(
    ("user", "password"),
    [
        (None, "development-password"),
        (make_user(), "wrong-password"),
    ],
)
def test_login_rejects_invalid_credentials(user, password: str) -> None:
    repository = Mock()
    repository.get_user_by_email.return_value = user
    service = AuthService(repository)

    with pytest.raises(DomainError) as error:
        service.login(
            Mock(),
            email="admin@example.com",
            password=password,
            session_ttl_hours=12,
        )

    assert error.value.status_code == 401
    assert error.value.code == "invalid_credentials"


def test_login_rejects_disabled_account() -> None:
    repository = Mock()
    repository.get_user_by_email.return_value = make_user(active=False)
    service = AuthService(repository)

    with pytest.raises(DomainError) as error:
        service.login(
            Mock(),
            email="admin@example.com",
            password="development-password",
            session_ttl_hours=12,
        )

    assert error.value.status_code == 403
    assert error.value.code == "account_disabled"


def test_expired_session_is_deleted() -> None:
    auth_session = SimpleNamespace(
        expires_at=datetime.now(timezone.utc) - timedelta(seconds=1)
    )
    repository = Mock()
    repository.get_user_by_session_hash.return_value = (
        auth_session,
        make_user(),
    )
    session = Mock()
    service = AuthService(repository)

    with pytest.raises(DomainError) as error:
        service.authenticate(session, "expired-token")

    assert error.value.code == "unauthenticated"
    repository.delete_session_by_hash.assert_called_once()
    session.commit.assert_called_once()
