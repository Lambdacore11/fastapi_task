from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError

from ..constants.exeptions import (
    TOKEN_INVALID_EXC,
    USER_FORBIDDEN_EXC,
    USER_INACTIVE_EXC,
)
from ..models.users import User
from ..utils.jwt import decode_jwt
from .database import SessionDep

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


async def get_current_user(
    session: SessionDep,
    token: str = Depends(oauth2_scheme),
) -> User:
    try:
        payload = decode_jwt(token)
        user_id = payload.get("sub")

        if user_id is None:
            raise TOKEN_INVALID_EXC

        user = await session.get(User, int(user_id))

        if user is None:
            raise TOKEN_INVALID_EXC

        if not user.is_active:
            raise USER_INACTIVE_EXC

        return user

    except (InvalidTokenError, ValueError) as ex:
        raise TOKEN_INVALID_EXC from ex


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def user_is_admin(
    user: CurrentUserDep,
) -> None:
    if not user.is_admin:
        raise USER_FORBIDDEN_EXC


UserIsAdminDep = Annotated[None, Depends(user_is_admin)]
