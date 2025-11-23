# ruff: noqa: ANN201 S101

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.users import User
from ..utils.passwords import validate_password


@pytest.mark.asyncio
async def test_register(
    test_session: AsyncSession, client: AsyncClient, sample_user: dict
):
    response = await client.post("/auth/register", json=sample_user)
    data = response.json()

    assert response.status_code == 201
    assert data["username"] == sample_user["username"]

    users = (await test_session.scalars(select(User))).all()
    user: User = users[0]

    assert len(users) == 1
    assert user.username == sample_user["username"]
    assert user.is_active
    assert not user.is_admin
    assert validate_password(sample_user["password"], user.password)
    assert user.id


@pytest.mark.asyncio
async def test_register_duplicate_usrname(
    test_session: AsyncSession, client: AsyncClient, sample_user: dict
):
    await client.post("/auth/register", json=sample_user)
    response = await client.post("/auth/register", json=sample_user)
    users = (await test_session.scalars(select(User))).all()

    assert response.status_code == 409
    assert len(users) == 1


@pytest.mark.asyncio
async def test_login(client: AsyncClient, sample_user: dict):
    await client.post("/auth/register", json=sample_user)
    response = await client.post("/auth/token", data=sample_user)
    data = response.json()

    assert response.status_code == 201
    assert "access_token" in data


@pytest.mark.asyncio
async def test_refresh_token(plain_client: AsyncClient):
    old_refresh_token = plain_client.cookies["refresh_token"]
    old_access_token = plain_client.headers["Authorization"]
    response = await plain_client.post("/auth/refresh")
    new_refresh_token = plain_client.cookies["refresh_token"]
    new_access_token = response.json()["access_token"]

    assert response.status_code == 201
    assert new_refresh_token != old_refresh_token
    assert new_access_token != old_access_token


@pytest.mark.asyncio
async def test_delete_refresh_token(plain_client: AsyncClient):
    assert "refresh_token" in plain_client.cookies
    first_response = await plain_client.delete("/auth/refresh")

    assert first_response.status_code == 200
    assert "refresh_token" not in plain_client.cookies

    second_response = await plain_client.delete("/auth/refresh")
    assert second_response.status_code == 404
