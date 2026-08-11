import os
from typing import List, Dict, Any
from backend.app.domain.entities.finding import ScanFinding
from backend.app.infrastructure.github.git_service import GitService
from backend.app.infrastructure.static_analysis.custom_rules.code_quality_scanner import CodeQualityScanner
from backend.app.infrastructure.static_analysis.custom_rules.secret_scanner import SecretScanner
from backend.app.infrastructure.static_analysis.custom_rules.vulnerability_scanner import VulnerabilityScanner


class StaticAnalysisOrchestrator:

    @classmethod
    def scan_code_snippet(cls, snippet: str, file_path: str = "snippet.py") -> List[ScanFinding]:
        findings: List[ScanFinding] = []
        findings.extend(SecretScanner.scan_file(file_path, snippet))
        findings.extend(VulnerabilityScanner.scan_file(file_path, snippet))
        findings.extend(CodeQualityScanner.scan_file(file_path, snippet))
        return findings

    @classmethod
    def scan_repository(cls, repo_path: str, max_files: int = 500) -> Dict[str, Any]:
        file_paths = GitService.scan_directory_files(repo_path, max_files=max_files)

        all_findings: List[ScanFinding] = []
        scanned_files = 0

        for rel_file in file_paths:
            try:
                content = GitService.read_file_content(repo_path, rel_file)
                file_findings = cls.scan_code_snippet(content, file_path=rel_file)
                all_findings.extend(file_findings)
                scanned_files += 1
            except Exception:
                continue

        # Group findings by severity
        severity_counts = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
            "INFO": 0
        }
        for f in all_findings:
            sev_key = f.severity.value if hasattr(f.severity, "value") else str(f.severity)
            severity_counts[sev_key] = severity_counts.get(sev_key, 0) + 1

        return {
            "total_files_scanned": scanned_files,
            "total_findings": len(all_findings),
            "severity_summary": severity_counts,
            "findings": [f.__dict__ for f in all_findings]
        }
