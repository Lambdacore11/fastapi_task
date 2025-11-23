import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import Response

from ..config.settings import settings


def encode_jwt(
    payload: dict[str, Any],
    expire_seconds: int,
    private_key: str = settings.jwt.private_key,
    algorithm: str = settings.jwt.algorithm,
) -> str:
    to_encode = payload.copy()
    now = datetime.now(UTC)
    expire = now + timedelta(seconds=expire_seconds)
    to_encode.update(exp=expire, iat=now)
    encoded = jwt.encode(to_encode, private_key, algorithm)
    return encoded


def decode_jwt(
    token: str | bytes,
    public_key: str = settings.jwt.public_key,
    algorithm: str = settings.jwt.algorithm,
) -> dict[str, Any]:
    decoded = jwt.decode(token, public_key, [algorithm])
    return decoded


def create_access_token(user_id: int) -> str:
    return encode_jwt(
        {
            "sub": str(user_id),
            "type": "access",
            "jti": secrets.token_urlsafe(16),
        },
        expire_seconds=settings.jwt.access_token_expire_seconds,
    )


def create_refresh_token(user_id: int) -> str:
    return encode_jwt(
        {
            "sub": str(user_id),
            "type": "refresh",
            "jti": secrets.token_urlsafe(16),
        },
        expire_seconds=settings.jwt.refresh_token_expire_seconds,
    )


def set_refresh_token_cookie(response: Response, refresh_token: str) -> None:
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="strict",
        max_age=settings.jwt.refresh_token_expire_seconds,
    )
