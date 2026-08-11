import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_projects_and_repository_indexing_api(client: AsyncClient, tmp_path):
    # 1. Register user
    reg_res = await client.post("/api/v1/auth/register", json={
        "email": "projectowner@codesage.ai",
        "username": "projowner",
        "password": "Password123!"
    })
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Project
    proj_res = await client.post("/api/v1/projects", json={
        "name": "CodeSage Core Engine",
        "description": "Multi-agent code intelligence platform"
    }, headers=headers)
    assert proj_res.status_code == 201
    proj_data = proj_res.json()
    project_id = proj_data["id"]

    # 3. Create dummy repository file structure in tmp_path
    repo_file = tmp_path / "app.py"
    repo_file.write_text("import sys\nclass AppCore:\n    def start(self):\n        pass", encoding="utf-8")

    # 4. Add Repository to Project
    repo_res = await client.post("/api/v1/projects/repositories", json={
        "project_id": project_id,
        "name": "codesage-backend",
        "local_path": str(tmp_path),
        "language": "python"
    }, headers=headers)
    assert repo_res.status_code == 201
    repo_id = repo_res.json()["id"]

    # 5. Trigger Repository Indexing
    index_res = await client.post(f"/api/v1/projects/repositories/{repo_id}/index", headers=headers)
    assert index_res.status_code == 200
    idx_data = index_res.json()
    assert idx_data["total_files_scanned"] == 1
    assert idx_data["files_parsed"] == 1
    assert idx_data["total_symbols"] >= 2
