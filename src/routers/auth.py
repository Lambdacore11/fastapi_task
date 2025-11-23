# ruff: noqa: ANN201 B008
import jwt
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from ..constants.exeptions import (
    REFRESH_COOKIE_NOT_FOUND_EXC,
    TOKEN_INVALID_EXC,
    USER_EXISTS_EXC,
    USER_INACTIVE_EXC,
    USER_UNAUTHED_EXC,
)
from ..dependencies.database import SessionDep
from ..models.users import User
from ..schemas.tokens import Token
from ..schemas.users import UserCreate, UserPublic
from ..utils.jwt import (
    create_access_token,
    create_refresh_token,
    decode_jwt,
    set_refresh_token_cookie,
)
from ..utils.passwords import hash_password, validate_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(session: SessionDep, new_user_data: UserCreate):
    if await session.scalar(
        select(User.username).where(User.username == new_user_data.username),
    ):
        raise USER_EXISTS_EXC

    db_user = User(
        username=new_user_data.username,
        password=hash_password(new_user_data.password),
    )
    session.add(db_user)
    await session.commit()
    return db_user


@router.post("/token", response_model=Token, status_code=201)
async def login(
    session: SessionDep,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    user = await session.scalar(
        select(User).where(User.username == form_data.username)
    )

    if not user or not validate_password(form_data.password, user.password):
        raise USER_UNAUTHED_EXC

    if not user.is_active:
        raise USER_INACTIVE_EXC

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    set_refresh_token_cookie(response, refresh_token)

    return Token(
        access_token=access_token,
    )


@router.post("/refresh", response_model=Token, status_code=201)
async def refresh_access_token(
    request: Request,
    response: Response,
):
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise TOKEN_INVALID_EXC

    try:
        payload = decode_jwt(refresh_token)

        if payload.get("type") != "refresh":
            raise TOKEN_INVALID_EXC

        user_id = int(payload.get("sub"))

    except (jwt.InvalidTokenError, ValueError, TypeError) as e:
        raise TOKEN_INVALID_EXC from e

    new_access_token = create_access_token(user_id)
    new_refresh_token = create_refresh_token(user_id)

    set_refresh_token_cookie(response, new_refresh_token)

    return Token(access_token=new_access_token)


@router.delete("/refresh", status_code=200)
async def delete_refresh_token(
    request: Request, response: Response
) -> JSONResponse:
    if "refresh_token" not in request.cookies:
        raise REFRESH_COOKIE_NOT_FOUND_EXC
    response.delete_cookie("refresh_token")
    return {"detail": "Cookie with refresh token was successfully deleted"}
