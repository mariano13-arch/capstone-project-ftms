from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ftms.modules.auth.models import AuthSession, User


class AuthRepository:
    @staticmethod
    def get_user_by_email(session: Session, email: str) -> User | None:
        return session.scalar(select(User).where(User.email == email))

    @staticmethod
    def get_user_by_session_hash(
        session: Session,
        token_hash: str,
    ) -> tuple[AuthSession, User] | None:
        row = session.execute(
            select(AuthSession, User)
            .join(User, User.id == AuthSession.user_id)
            .where(AuthSession.token_hash == token_hash)
        ).one_or_none()
        return (row[0], row[1]) if row else None

    @staticmethod
    def create_session(
        session: Session,
        *,
        session_id: UUID,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> AuthSession:
        auth_session = AuthSession(
            id=session_id,
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        session.add(auth_session)
        return auth_session

    @staticmethod
    def delete_session_by_hash(session: Session, token_hash: str) -> None:
        session.execute(
            delete(AuthSession).where(AuthSession.token_hash == token_hash)
        )
