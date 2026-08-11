from backend.app.infrastructure.static_analysis.custom_rules.code_quality_scanner import CodeQualityScanner
from backend.app.infrastructure.static_analysis.custom_rules.secret_scanner import SecretScanner
from backend.app.infrastructure.static_analysis.custom_rules.vulnerability_scanner import VulnerabilityScanner
from backend.app.infrastructure.static_analysis.orchestrator import StaticAnalysisOrchestrator


def test_secret_scanner():
    code = """
AWS_KEY = "AKIA1234567890ABCDEF"
JWT_SECRET = "super_secret_jwt_key_123"
"""
    findings = SecretScanner.scan_file("config.py", code)
    assert len(findings) >= 2
    rule_ids = {f.rule_id for f in findings}
    assert "SEC-001" in rule_ids
    assert "SEC-004" in rule_ids


def test_vulnerability_scanner():
    code = """
import hashlib
import pickle

def unsafe_db(query):
    sql = "SELECT * FROM users WHERE name = '" + query + "'"
    eval(query)
    hashlib.md5(b"test")
    pickle.loads(query)
"""
    findings = VulnerabilityScanner.scan_file("vulnerable.py", code)
    assert len(findings) >= 4
    rule_ids = {f.rule_id for f in findings}
    assert "VULN-001" in rule_ids
    assert "VULN-002" in rule_ids
    assert "VULN-003" in rule_ids
    assert "VULN-004" in rule_ids


def test_static_analysis_orchestrator(tmp_path):
    f = tmp_path / "app.py"
    f.write_text("API_KEY = 'api_key_secret_123456'\ntry:\n    pass\nexcept:\n    pass", encoding="utf-8")

    res = StaticAnalysisOrchestrator.scan_repository(str(tmp_path))
    assert res["total_files_scanned"] == 1
    assert res["total_findings"] >= 2
    assert "HIGH" in res["severity_summary"] or "LOW" in res["severity_summary"]
