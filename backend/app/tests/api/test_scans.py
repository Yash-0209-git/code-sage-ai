import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_snippet_scan_api(client: AsyncClient):
    # Register & Login user
    reg_res = await client.post("/api/v1/auth/register", json={
        "email": "scanner@codesage.ai",
        "username": "scanneruser",
        "password": "Password123!"
    })
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Scan snippet directly
    vulnerable_code = """
AWS_SECRET = "AKIA1234567890ABCDEF"
def run(query):
    eval(query)
"""
    scan_res = await client.post("/api/v1/reviews/scan-snippet", json={
        "code_snippet": vulnerable_code,
        "file_name": "vulnerable.py"
    }, headers=headers)

    assert scan_res.status_code == 200
    findings = scan_res.json()
    assert len(findings) >= 2
    rule_ids = {f["rule_id"] for f in findings}
    assert "SEC-001" in rule_ids
    assert "VULN-002" in rule_ids


@pytest.mark.asyncio
async def test_repository_scan_api(client: AsyncClient, tmp_path):
    # Register & Login user
    reg_res = await client.post("/api/v1/auth/register", json={
        "email": "reposcanner@codesage.ai",
        "username": "reposcanner",
        "password": "Password123!"
    })
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create Project
    p_res = await client.post("/api/v1/projects", json={
        "name": "Scan Test Project"
    }, headers=headers)
    project_id = p_res.json()["id"]

    # 2. Dummy repo file
    dummy_file = tmp_path / "config.py"
    dummy_file.write_text("SECRET_KEY = 'secret_key_1234567890'\nimport pickle\npickle.loads(b'test')", encoding="utf-8")

    # 3. Add repo
    r_res = await client.post("/api/v1/projects/repositories", json={
        "project_id": project_id,
        "name": "scan-repo",
        "local_path": str(tmp_path)
    }, headers=headers)
    repo_id = r_res.json()["id"]

    # 4. Scan Repository
    scan_res = await client.post(f"/api/v1/projects/repositories/{repo_id}/scan", headers=headers)
    assert scan_res.status_code == 200
    scan_data = scan_res.json()
    assert scan_data["total_files_scanned"] == 1
    assert scan_data["total_findings"] >= 1
