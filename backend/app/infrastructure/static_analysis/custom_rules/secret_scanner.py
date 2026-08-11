import re
import uuid
from typing import List
from backend.app.domain.entities.finding import IssueCategory, ScanFinding, Severity


class SecretScanner:

    PATTERNS = [
        (
            "SEC-001",
            "Hardcoded AWS Access Key",
            re.compile(r"""(AKIA[0-9A-Z]{16})"""),
            Severity.CRITICAL,
            "Revoke and rotate the exposed AWS Access Key immediately."
        ),
        (
            "SEC-002",
            "Hardcoded Generic API Key / Secret",
            re.compile(r"""(?i)(api[_-]?key|secret[_-]?key|auth[_-]?token|bearer)\s*[:=]\s*['"]([A-Za-z0-9_\-]{16,})['"]"""),
            Severity.HIGH,
            "Store API keys and credentials in environment variables or a secrets manager."
        ),
        (
            "SEC-003",
            "Hardcoded Private Key",
            re.compile(r"""-----BEGIN (RSA|EC|OPENSSH|PRIVATE) KEY-----"""),
            Severity.CRITICAL,
            "Remove hardcoded private keys from source code immediately."
        ),
        (
            "SEC-004",
            "Hardcoded JWT Secret Constant",
            re.compile(r"""(?i)(jwt[_-]?secret|token[_-]?secret)\s*=\s*['"]([^'"]+)['"]"""),
            Severity.HIGH,
            "Do not hardcode JWT signing secrets in code."
        ),
    ]

    @classmethod
    def scan_file(cls, file_path: str, content: str) -> List[ScanFinding]:
        findings: List[ScanFinding] = []
        lines = content.splitlines()

        for line_num, line in enumerate(lines, 1):
            line_str = line.strip()
            # Ignore comments in test code
            if line_str.startswith("#") or line_str.startswith("//"):
                continue

            for rule_id, title, regex, severity, rec in cls.PATTERNS:
                if regex.search(line_str):
                    findings.append(ScanFinding(
                        id=str(uuid.uuid4()),
                        rule_id=rule_id,
                        title=title,
                        description=f"Potential hardcoded secret detected: '{line_str[:40]}...'",
                        severity=severity,
                        category=IssueCategory.SECRET_LEAK,
                        file_path=file_path,
                        line_number=line_num,
                        snippet=line_str,
                        recommendation=rec
                    ))

        return findings
