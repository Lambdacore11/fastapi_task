import asyncio
from asyncio import AbstractEventLoop
from collections.abc import AsyncGenerator
from typing import Any

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import StaticPool

from ..dependencies.cache import get_async_redis
from ..dependencies.database import get_async_session
from ..main import app
from ..models.base import Base
from ..models.users import User
from ..utils.passwords import hash_password

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="session")
async def event_loop() -> AsyncGenerator[AbstractEventLoop, None, None]:
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine() -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(
    test_engine: AsyncEngine,
) -> AsyncGenerator[AsyncSession, None]:
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    async with async_session() as session:
        yield session


class NullCache:
    async def get(self, _key: str) -> None:
        return None

    async def set(self, _key: str, _value: Any, ex=None) -> None:  # noqa: ANN001, ANN401, ARG002
        return None

    async def delete(self, _key: str) -> None:
        return None

    async def flushdb(self) -> None:
        return None


@pytest_asyncio.fixture(scope="function")
async def client(
    test_session: AsyncSession,
) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_async_session() -> AsyncGenerator[
        AsyncSession,
        None,
    ]:
        yield test_session

    async def null_cache() -> AsyncGenerator[NullCache, None]:
        yield NullCache()

    app.dependency_overrides[get_async_session] = override_get_async_session
    app.dependency_overrides[get_async_redis] = null_cache

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def sample_user() -> dict:
    return {
        "username": "john",
        "password": "secret",
    }


@pytest_asyncio.fixture(scope="function")
async def sample_user_2() -> dict:
    return {
        "username": "emma",
        "password": "secret",
    }


@pytest_asyncio.fixture(scope="function")
async def a_sample_user(sample_user: dict) -> dict:
    return {**sample_user, "is_admin": False}


@pytest_asyncio.fixture(scope="function")
async def a_sample_user_2(sample_user_2: dict) -> dict:
    return {**sample_user_2, "is_admin": False}


@pytest_asyncio.fixture(scope="function")
async def admin_user(test_session: AsyncSession) -> User:
    user = User(
        username="admin",
        password=hash_password("admin123"),
        is_admin=True,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def admin_client(client: AsyncClient, admin_user: User) -> AsyncClient:  # noqa: ARG001
    login_data = {"username": "admin", "password": "admin123"}
    response = await client.post("/auth/token", data=login_data)
    token = response.json()["access_token"]

    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest_asyncio.fixture(scope="function")
async def plain_user(test_session: AsyncSession, sample_user: dict) -> User:
    user = User(
        username=sample_user["username"],
        password=hash_password(sample_user["password"]),
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def plain_client(
    client: AsyncClient,
    plain_user: User,  # noqa: ARG001
    sample_user: dict,
) -> AsyncClient:
    response = await client.post("/auth/token", data=sample_user)
    token = response.json()["access_token"]

    client.headers["Authorization"] = f"Bearer {token}"
    return client
