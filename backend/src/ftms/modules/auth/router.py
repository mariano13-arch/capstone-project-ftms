from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from ftms.core.config import Settings, get_settings
from ftms.core.database import get_db
from ftms.modules.auth.models import User
from ftms.modules.auth.schemas import (
    AuthenticatedUser,
    AuthenticatedUserEnvelope,
    LoginRequest,
)
from ftms.modules.auth.service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])
service = AuthService()


def _user_envelope(user: User) -> AuthenticatedUserEnvelope:
    return AuthenticatedUserEnvelope(
        data=AuthenticatedUser(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
            role=user.role,
        )
    )


def _set_session_cookie(
    response: Response,
    token: str,
    settings: Settings,
) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_ttl_hours * 60 * 60,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )


def _delete_session_cookie(
    response: Response,
    settings: Settings,
) -> None:
    response.delete_cookie(
        key=settings.session_cookie_name,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post(
    "/login",
    response_model=AuthenticatedUserEnvelope,
    responses={
        401: {"description": "Email or password is incorrect."},
        403: {"description": "Account is disabled."},
        422: {"description": "Request validation failed."},
    },
)
def login(
    payload: LoginRequest,
    response: Response,
    session: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthenticatedUserEnvelope:
    result = service.login(
        session,
        email=str(payload.email),
        password=payload.password,
        session_ttl_hours=settings.session_ttl_hours,
    )
    _set_session_cookie(response, result.session_token, settings)
    return _user_envelope(result.user)


@router.post(
    "/logout",
    status_code=204,
    response_class=Response,
    response_model=None,
    responses={401: {"description": "Authentication is required."}},
)
def logout(
    request: Request,
    response: Response,
    session: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    session_token = request.cookies.get(settings.session_cookie_name)
    service.logout(session, session_token)
    _delete_session_cookie(response, settings)
    response.status_code = 204
    return response


@router.get(
    "/me",
    response_model=AuthenticatedUserEnvelope,
    responses={
        401: {"description": "Authentication is required."},
        403: {"description": "Account is disabled."},
    },
)
def me(
    request: Request,
    session: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthenticatedUserEnvelope:
    session_token = request.cookies.get(settings.session_cookie_name)
    return _user_envelope(service.authenticate(session, session_token))
