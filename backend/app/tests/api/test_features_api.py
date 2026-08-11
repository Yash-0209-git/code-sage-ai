import os
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_interactive_features_and_analytics_apis(client: AsyncClient, tmp_path):
    # 1. Register & Login user
    reg_res = await client.post("/api/v1/auth/register", json={
        "email": "featureuser@codesage.ai",
        "username": "featureuser",
        "password": "Password123!"
    })
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Project
    p_res = await client.post("/api/v1/projects", json={
        "name": "Feature Test Project"
    }, headers=headers)
    project_id = p_res.json()["id"]

    # 3. Add Repo
    dummy = tmp_path / "main.py"
    dummy.write_text("print('Hello')", encoding="utf-8")
    r_res = await client.post("/api/v1/projects/repositories", json={
        "project_id": project_id,
        "name": "feature-repo",
        "local_path": str(tmp_path)
    }, headers=headers)
    repo_id = r_res.json()["id"]

    # 4. Chat Q&A API
    chat_res = await client.post("/api/v1/chat/query", json={
        "query": "Where is the main entry point?",
        "repository_id": repo_id
    }, headers=headers)
    assert chat_res.status_code == 200
    assert "answer" in chat_res.json()

    # 5. Documentation Generator API
    doc_res = await client.post("/api/v1/documentation/generate", json={
        "repository_id": repo_id,
        "doc_type": "readme"
    }, headers=headers)
    assert doc_res.status_code == 200
    assert "generated_content" in doc_res.json()

    # 6. Report Export API
    rep_res = await client.post("/api/v1/reports/export", json={
        "repository_id": repo_id,
        "format": "markdown"
    }, headers=headers)
    assert rep_res.status_code == 200
    rep_data = rep_res.json()
    assert os.path.exists(rep_data["file_path"])

    # 7. Analytics API
    ana_res = await client.get(f"/api/v1/analytics/projects/{project_id}", headers=headers)
    assert ana_res.status_code == 200
    ana_data = ana_res.json()
    assert ana_data["project_id"] == project_id
    assert "health_score" in ana_data
