import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_multi_agent_ai_review_api_endpoint(client: AsyncClient):
    # Register & Login user
    reg_res = await client.post("/api/v1/auth/register", json={
        "email": "aireviewer@codesage.ai",
        "username": "aireviewer",
        "password": "Password123!"
    })
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    sample_code = """
class UserService:
    def get_user(self, user_id):
        return {"id": user_id, "name": "Alice"}
"""

    review_res = await client.post("/api/v1/reviews/ai-review", json={
        "code_content": sample_code,
        "file_name": "user_service.py"
    }, headers=headers)

    assert review_res.status_code == 200
    data = review_res.json()
    assert "summary" in data
    assert len(data["agent_reports"]) == 5
