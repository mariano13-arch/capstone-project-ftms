from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from ftms.core.errors import DomainError
from ftms.modules.auth.models import User
from ftms.modules.auth.repository import AuthRepository
from ftms.modules.auth.schemas import normalize_email
from ftms.modules.auth.security import (
    DUMMY_PASSWORD_HASH,
    generate_session_token,
    hash_session_token,
    verify_password,
)


@dataclass(frozen=True)
class LoginResult:
    user: User
    session_token: str
    expires_at: datetime


class AuthService:
    def __init__(self, repository: AuthRepository | None = None) -> None:
        self.repository = repository or AuthRepository()

    def login(
        self,
        session: Session,
        *,
        email: str,
        password: str,
        session_ttl_hours: int,
    ) -> LoginResult:
        user = self.repository.get_user_by_email(
            session,
            normalize_email(email),
        )
        password_hash = user.password_hash if user else DUMMY_PASSWORD_HASH
        password_is_valid = verify_password(password_hash, password)
        if user is None or not password_is_valid:
            raise DomainError(
                status_code=401,
                code="invalid_credentials",
                message="Email or password is incorrect.",
            )
        if not user.is_active:
            raise DomainError(
                status_code=403,
                code="account_disabled",
                message="This account is disabled.",
            )

        token = generate_session_token()
        expires_at = datetime.now(timezone.utc) + timedelta(
            hours=session_ttl_hours
        )
        self.repository.create_session(
            session,
            session_id=uuid4(),
            user_id=user.id,
            token_hash=hash_session_token(token),
            expires_at=expires_at,
        )
        session.commit()
        return LoginResult(
            user=user,
            session_token=token,
            expires_at=expires_at,
        )

    def authenticate(
        self,
        session: Session,
        token: str | None,
    ) -> User:
        if not token:
            raise self._unauthenticated()

        token_hash = hash_session_token(token)
        record = self.repository.get_user_by_session_hash(session, token_hash)
        if record is None:
            raise self._unauthenticated()

        auth_session, user = record
        now = datetime.now(timezone.utc)
        expires_at = auth_session.expires_at.astimezone(timezone.utc)
        if expires_at <= now:
            self.repository.delete_session_by_hash(session, token_hash)
            session.commit()
            raise self._unauthenticated()
        if not user.is_active:
            self.repository.delete_session_by_hash(session, token_hash)
            session.commit()
            raise DomainError(
                status_code=403,
                code="account_disabled",
                message="This account is disabled.",
            )
        return user

    def logout(self, session: Session, token: str | None) -> None:
        self.authenticate(session, token)
        self.repository.delete_session_by_hash(
            session,
            hash_session_token(token or ""),
        )
        session.commit()

    @staticmethod
    def _unauthenticated() -> DomainError:
        return DomainError(
            status_code=401,
            code="unauthenticated",
            message="Authentication is required.",
        )
