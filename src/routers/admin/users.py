# ruff: noqa: ANN201 B008
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import select

from ...constants.exeptions import USER_EXISTS_EXC, USER_NOT_FOUND_EXC
from ...dependencies.auth import user_is_admin
from ...dependencies.cache import CacheDep
from ...dependencies.database import SessionDep
from ...dependencies.users import UserByIdDep
from ...models.users import User
from ...schemas.users import (
    UserAdminCreate,
    UserAdminCreateMultiple,
    UserAdminPublic,
    UserAdminUpdate,
    users_admin_ta,
)
from ...utils.passwords import hash_password

router = APIRouter(
    prefix="/admin/users",
    tags=["admin"],
    dependencies=[Depends(user_is_admin)],
)


@router.post("", response_model=UserAdminPublic, status_code=201)
async def admin_create_user(
    session: SessionDep,
    cache: CacheDep,
    new_user_data: UserAdminCreate,
):
    if await session.scalar(
        select(User.username).where(User.username == new_user_data.username),
    ):
        raise USER_EXISTS_EXC

    db_user = User(
        username=new_user_data.username,
        password=hash_password(new_user_data.password),
        is_admin=new_user_data.is_admin,
    )
    session.add(db_user)
    await session.commit()
    await cache.delete("admin_users:all")
    return db_user


@router.post(
    "/multiple", response_model=list[UserAdminPublic], status_code=201
)
async def admin_create_users(
    session: SessionDep,
    cache: CacheDep,
    users_models: UserAdminCreateMultiple,
):
    users_data = users_models.root
    input_usernames = [user.username for user in users_data]

    existing_users = await session.scalars(
        select(User.username).where(User.username.in_(input_usernames))
    )
    existing_usernames = set(existing_users.all())

    created_users = []
    for user_data in users_data:
        if user_data.username not in existing_usernames:
            db_user = User(
                username=user_data.username,
                password=hash_password(user_data.password),
                is_admin=user_data.is_admin,
            )
            session.add(db_user)
            created_users.append(db_user)

    await session.commit()
    await cache.delete("admin_users:all")
    return created_users


@router.get("/{user_id}", response_model=UserAdminPublic)
async def admin_read_user(
    cache: CacheDep,
    session: SessionDep,
    user_id: int,
):
    cache_key = f"admin_users:{user_id}"
    cached_data = await cache.get(cache_key)

    if cached_data:
        return UserAdminPublic.model_validate_json(cached_data)

    user = await session.get(User, user_id)
    if not user:
        raise USER_NOT_FOUND_EXC

    user_model = UserAdminPublic.model_validate(user)
    user_data = user_model.model_dump_json()
    await cache.set(cache_key, user_data, ex=7200)

    return user_model


@router.get(
    "",
    response_model=list[UserAdminPublic],
    status_code=200,
)
async def admin_read_users(
    session: SessionDep,
    cache: CacheDep,
):
    cache_key = "admin_users:all"
    cached_data = await cache.get(cache_key)
    if cached_data:
        return users_admin_ta.validate_json(cached_data)
    users = (await session.scalars(select(User))).all()
    users_data = users_admin_ta.dump_json(users)
    await cache.set(cache_key, users_data, ex=7200)
    return users


@router.put("/{user_id}", response_model=UserAdminPublic, status_code=200)
async def admin_update_user(
    session: SessionDep,
    cache: CacheDep,
    user: UserByIdDep,
    new_user_data: UserAdminUpdate,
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
    await cache.delete(f"admin_users:{user.id}")
    await cache.delete("admin_users:all")
    return user


@router.delete("/{user_id}", status_code=200)
async def admin_delete_user(
    session: SessionDep,
    cache: CacheDep,
    user: UserByIdDep,
) -> JSONResponse:
    await session.delete(user)
    await session.commit()
    await cache.delete(f"admin_users:{user.id}")
    await cache.delete("admin_users:all")
    return {"message": "User deleted"}
