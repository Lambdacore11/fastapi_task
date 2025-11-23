# ruff: noqa: ANN201 S101
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.users import User
from ..utils.passwords import validate_password


@pytest.mark.asyncio
async def test_read_self(plain_client: AsyncClient, sample_user: dict):
    response = await plain_client.get("/users")
    data = response.json()

    assert response.status_code == 200
    assert data["username"] == sample_user["username"]


@pytest.mark.asyncio
async def test_update_self(
    test_session: AsyncSession,
    plain_client: AsyncClient,
    sample_user_2: dict,
):
    response = await plain_client.put("/users", json=sample_user_2)
    data = response.json()

    assert response.status_code == 200
    assert data["username"] == sample_user_2["username"]

    users = (await test_session.scalars(select(User))).all()
    user = users[0]

    assert user.username == sample_user_2["username"]
    assert validate_password(sample_user_2["password"], user.password)


@pytest.mark.asyncio
async def test_delete_self(
    test_session: AsyncSession,
    plain_client: AsyncClient,
):
    users = (await test_session.scalars(select(User))).all()
    assert len(users) == 1

    response = await plain_client.delete("/users")
    assert response.status_code == 204

    users = (await test_session.scalars(select(User))).all()
    assert len(users) == 0
