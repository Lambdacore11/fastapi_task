# ruff: noqa: ANN201 B008
from fastapi import APIRouter, Response
from sqlalchemy import select

from ..constants.exeptions import USER_EXISTS_EXC
from ..dependencies.auth import CurrentUserDep
from ..dependencies.database import SessionDep
from ..models.users import User
from ..schemas.users import UserPublic, UserUpdate
from ..utils.passwords import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=UserPublic, status_code=200)
async def read_self(
    user: CurrentUserDep,
):
    return user


@router.put("", response_model=UserPublic, status_code=200)
async def update_self(
    session: SessionDep,
    user: CurrentUserDep,
    new_user_data: UserUpdate,
):
    update_data = new_user_data.model_dump(exclude_unset=True)

    if "username" in update_data and await session.scalar(
        select(User.username).where(User.username == update_data["username"]),
    ):
        raise USER_EXISTS_EXC

    for k, v in update_data.items():
        if k == "password":
            setattr(user, k, hash_password(v))
        else:
            setattr(user, k, v)

    await session.commit()
    return user


@router.delete("", status_code=204)
async def delete_self(
    session: SessionDep,
    response: Response,
    user: CurrentUserDep,
) -> None:
    await session.delete(user)
    await session.commit()
    response.delete_cookie("refresh_token")
