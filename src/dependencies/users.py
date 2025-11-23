from typing import Annotated

from fastapi import Depends

from ..constants.exeptions import USER_NOT_FOUND_EXC
from ..models.users import User
from .database import SessionDep


async def get_user_by_id(
    session: SessionDep,
    user_id: int,
) -> User:
    user = await session.get(User, user_id)
    if not user:
        raise USER_NOT_FOUND_EXC
    return user


UserByIdDep = Annotated[User, Depends(get_user_by_id)]
