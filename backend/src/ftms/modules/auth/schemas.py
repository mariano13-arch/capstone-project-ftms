from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def normalize_email(email: str) -> str:
    return email.strip().casefold()


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=1024)

    @field_validator("email")
    @classmethod
    def normalize_login_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))


class AuthenticatedUser(BaseModel):
    id: UUID
    email: EmailStr
    display_name: str
    role: Literal["super_admin"]


class AuthenticatedUserEnvelope(BaseModel):
    data: AuthenticatedUser
