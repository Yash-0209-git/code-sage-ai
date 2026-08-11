import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_user_registration_and_login_flow(client: AsyncClient):
    # 1. Register new user
    reg_payload = {
        "email": "dev@codesage.ai",
        "username": "devcoder",
        "password": "SecurePassword123!",
        "full_name": "Dev Coder"
    }
    reg_response = await client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_response.status_code == 201
    reg_data = reg_response.json()
    assert "access_token" in reg_data
    assert reg_data["user"]["email"] == "dev@codesage.ai"
    assert reg_data["user"]["username"] == "devcoder"

    token = reg_data["access_token"]

    # 2. Duplicate registration should fail
    dup_response = await client.post("/api/v1/auth/register", json=reg_payload)
    assert dup_response.status_code == 409

    # 3. Login with credentials
    login_response = await client.post(
        "/api/v1/auth/login",
        data={"username": "devcoder", "password": "SecurePassword123!"}
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data

    # 4. Get Current User profile (/me)
    me_response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["email"] == "dev@codesage.ai"
    assert me_data["username"] == "devcoder"
