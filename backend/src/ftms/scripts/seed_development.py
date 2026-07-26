from __future__ import annotations

import logging
import os
from uuid import UUID

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ftms.core.database import SessionLocal
from ftms.modules.auth.models import AuthSession, User
from ftms.modules.auth.schemas import normalize_email
from ftms.modules.auth.security import hash_password, verify_password
from ftms.scripts.seed_demo import (
    DEFAULT_DEMO_VEHICLE_ID,
    seed_demo_vehicle,
)

LOGGER = logging.getLogger(__name__)
email_adapter = TypeAdapter(EmailStr)


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} must be set and nonblank")
    return value


def seed_super_admin(
    session: Session,
    *,
    email: str,
    password: str,
    display_name: str,
) -> User:
    normalized_email = normalize_email(str(email_adapter.validate_python(email)))
    user = session.scalar(select(User).where(User.email == normalized_email))
    if user is None:
        user = User(
            email=normalized_email,
            password_hash=hash_password(password),
            display_name=display_name,
            role="super_admin",
            is_active=True,
        )
        session.add(user)
        session.commit()
        return user

    password_changed = not verify_password(user.password_hash, password)
    user.display_name = display_name
    user.role = "super_admin"
    user.is_active = True
    if password_changed:
        user.password_hash = hash_password(password)
        session.execute(
            delete(AuthSession).where(AuthSession.user_id == user.id)
        )
    session.commit()
    return user


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    email = _required("FTMS_DEV_ADMIN_EMAIL")
    password = _required("FTMS_DEV_ADMIN_PASSWORD")
    display_name = os.getenv(
        "FTMS_DEV_ADMIN_DISPLAY_NAME",
        "Development Super Admin",
    ).strip()
    if not display_name:
        raise RuntimeError("FTMS_DEV_ADMIN_DISPLAY_NAME must not be blank")
    vehicle_id = UUID(
        os.getenv("FTMS_DEMO_VEHICLE_ID", DEFAULT_DEMO_VEHICLE_ID)
    )

    with SessionLocal() as session:
        vehicle = seed_demo_vehicle(session, vehicle_id)
        user = seed_super_admin(
            session,
            email=email,
            password=password,
            display_name=display_name,
        )

    LOGGER.info(
        "Development seed is ready for vehicle %s and user %s.",
        vehicle.vehicle_code,
        user.email,
    )


if __name__ == "__main__":
    main()
