from fastapi import Depends, Request
from sqlalchemy.orm import Session

from ftms.core.config import Settings, get_settings
from ftms.core.database import get_db
from ftms.modules.auth.models import User
from ftms.modules.auth.service import AuthService


def get_current_user(
    request: Request,
    session: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    token = request.cookies.get(settings.session_cookie_name)
    return AuthService().authenticate(session, token)
