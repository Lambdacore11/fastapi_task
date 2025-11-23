# ruff: noqa: ANN201 S101
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.users import User


@pytest.mark.asyncio
async def test_admin_create_user(
    admin_client: AsyncClient, a_sample_user: dict
):
    response = await admin_client.post("/admin/users", json=a_sample_user)
    data = response.json()

    assert response.status_code == 201
    assert data["username"] == a_sample_user["username"]
    assert data["is_admin"] == a_sample_user["is_admin"]
    assert data["is_active"]
    assert "id" in data


@pytest.mark.asyncio
async def test_admin_create_user_multiple(
    admin_client: AsyncClient,
    a_sample_user: dict,
    a_sample_user_2: dict,
):
    response = await admin_client.post(
        "/admin/users/multiple", json=[a_sample_user, a_sample_user_2]
    )
    data = response.json()

    assert response.status_code == 201
    assert len(data) == 2
    assert data[0]["username"] == a_sample_user["username"]
    assert data[0]["is_admin"] == a_sample_user["is_admin"]
    assert data[0]["is_active"]
    assert "id" in data[0]

    assert data[1]["username"] == a_sample_user_2["username"]
    assert data[1]["is_admin"] == a_sample_user_2["is_admin"]
    assert data[1]["is_active"]
    assert "id" in data[1]


@pytest.mark.asyncio
async def test_admin_user_create_multiple_invalid(
    admin_client: AsyncClient,
    a_sample_user: dict,
):
    response = await admin_client.post(
        "/admin/users/multiple", json=[a_sample_user, a_sample_user]
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_admin_read_user(admin_client: AsyncClient, a_sample_user: dict):
    post_response = await admin_client.post("/admin/users", json=a_sample_user)
    post_data = post_response.json()
    user_id = post_data["id"]

    get_response = await admin_client.get(f"/admin/users/{user_id}")
    get_data = get_response.json()

    assert get_response.status_code == 200
    assert get_data["username"] == a_sample_user["username"]
    assert get_data["is_admin"] == a_sample_user["is_admin"]
    assert get_data["is_active"]
    assert get_data["id"] == user_id


@pytest.mark.asyncio
async def test_admin_read_users(
    admin_client: AsyncClient, a_sample_user: dict, a_sample_user_2: dict
):
    post_response = await admin_client.post(
        "/admin/users/multiple", json=[a_sample_user, a_sample_user_2]
    )
    post_data = post_response.json()
    user_id_1 = post_data[0]["id"]
    user_id_2 = post_data[1]["id"]

    get_response = await admin_client.get("/admin/users")
    get_data = get_response.json()

    assert get_response.status_code == 200
    assert len(get_data) == 3

    assert get_data[1]["username"] == a_sample_user["username"]
    assert get_data[1]["is_admin"] == a_sample_user["is_admin"]
    assert get_data[1]["is_active"]
    assert get_data[1]["id"] == user_id_1

    assert get_data[2]["username"] == a_sample_user_2["username"]
    assert get_data[2]["is_admin"] == a_sample_user_2["is_admin"]
    assert get_data[2]["is_active"]
    assert get_data[2]["id"] == user_id_2


@pytest.mark.asyncio
async def test_admin_update_user(
    admin_client: AsyncClient, a_sample_user: dict
):
    post_response = await admin_client.post("/admin/users", json=a_sample_user)
    post_data = post_response.json()
    user_id = post_data["id"]

    updated_data = a_sample_user.copy()
    updated_data["username"] = "johan"
    updated_data["is_admin"] = True
    updated_data["is_active"] = False
    put_response = await admin_client.put(
        f"/admin/users/{user_id}", json=updated_data
    )
    put_data = put_response.json()

    assert put_response.status_code == 200
    assert put_data["username"] == updated_data["username"]
    assert put_data["is_admin"] == updated_data["is_admin"]
    assert put_data["is_active"] == updated_data["is_active"]
    assert put_data["id"] == user_id

    get_response = await admin_client.get(f"/admin/users/{user_id}")
    get_data = get_response.json()

    assert get_response.status_code == 200
    assert get_data["username"] == updated_data["username"]
    assert get_data["is_admin"] == updated_data["is_admin"]
    assert get_data["is_active"] == updated_data["is_active"]
    assert get_data["id"] == user_id


@pytest.mark.asyncio
async def test_admin_delete_user(
    admin_client: AsyncClient, a_sample_user: dict
):
    post_response = await admin_client.post("/admin/users", json=a_sample_user)
    post_data = post_response.json()
    user_id = post_data["id"]

    delete_response = await admin_client.delete(f"/admin/users/{user_id}")
    delete_data = delete_response.json()

    assert delete_response.status_code == 200
    assert delete_data["message"] == "User deleted"

    get_response = await admin_client.get(f"/admin/users/{user_id}")
    get_data = get_response.json()

    assert get_response.status_code == 404
    assert get_data["detail"] == "User not found"


@pytest.mark.asyncio
async def test_plain_user_has_no_permisson_to_admin_panel(
    plain_client: AsyncClient,
):
    get_single_response = await plain_client.get("/admin/users/1")
    get_multiple_response = await plain_client.get("/admin/users")
    post_single_response = await plain_client.post("/admin/users")
    post_multiple_response = await plain_client.get("/admin/users/multiple")
    put_response = await plain_client.put("/admin/users/multiple")
    delete_response = await plain_client.delete("/admin/users/1")

    assert get_single_response.status_code == 403
    assert get_multiple_response.status_code == 403
    assert post_single_response.status_code == 403
    assert post_multiple_response.status_code == 403
    assert put_response.status_code == 403
    assert delete_response.status_code == 403


@pytest.mark.asyncio
async def test_invalid_token_after_user_deleted(
    plain_client: AsyncClient,
    test_session: AsyncSession,
    plain_user: User,
    sample_user: dict,
):
    await test_session.delete(plain_user)
    await test_session.commit()

    token_response = await plain_client.post("/auth/token", data=sample_user)
    assert token_response.status_code == 401
