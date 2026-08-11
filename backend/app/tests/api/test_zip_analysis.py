import io
import zipfile
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_zip_upload_and_whole_project_analysis_api(client: AsyncClient):
    # 1. Register & Login User
    reg_res = await client.post("/api/v1/auth/register", json={
        "email": "zipuser@codesage.ai",
        "username": "zipuser",
        "password": "Password123!"
    })
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create in-memory ZIP archive
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr("app/main.py", "import os\n\ndef run():\n    eval('2+2')")
        zip_file.writestr("app/config.py", "SECRET = 'AKIA1234567890ABCDEF'")
        zip_file.writestr("README.md", "# My Sample App")

    zip_buffer.seek(0)

    # 3. Upload ZIP file to API
    files = {"file": ("my_project.zip", zip_buffer, "application/zip")}
    res = await client.post("/api/v1/projects/upload-zip", files=files, headers=headers)

    assert res.status_code == 201
    data = res.json()

    assert data["project_name"] == "my_project"
    assert data["total_files"] >= 2
    assert "project_explanation" in data
    assert "debugging_report" in data
    assert len(data["clarifying_questions"]) > 0
    assert len(data["feature_suggestions"]) > 0

    # 4. Debug Question API for Project
    project_id = data["project_id"]
    debug_res = await client.post(
        f"/api/v1/projects/{project_id}/debug",
        json={"question": "How to fix eval safety issue?"},
        headers=headers
    )

    assert debug_res.status_code == 200
    debug_data = debug_res.json()
    assert "answer" in debug_data
