import re
import uuid
from typing import List
from backend.app.domain.entities.finding import IssueCategory, ScanFinding, Severity


class CodeQualityScanner:

    @classmethod
    def scan_file(cls, file_path: str, content: str) -> List[ScanFinding]:
        findings: List[ScanFinding] = []
        lines = content.splitlines()

        # Rule 1: Catch Bare Except
        bare_except_regex = re.compile(r"""^\s*except\s*:""")
        for line_num, line in enumerate(lines, 1):
            if bare_except_regex.search(line):
                findings.append(ScanFinding(
                    id=str(uuid.uuid4()),
                    rule_id="QUAL-001",
                    title="Bare Except Clause",
                    description="Catching broad or bare exceptions hides bugs.",
                    severity=Severity.LOW,
                    category=IssueCategory.CODE_QUALITY,
                    file_path=file_path,
                    line_number=line_num,
                    snippet=line.strip(),
                    recommendation="Specify explicit exception types (e.g. `except ValueError:`)."
                ))

        # Rule 2: Overly long function detection (> 100 lines)
        func_def_regex = re.compile(r"""^\s*def\s+([A-Za-z0-9_]+)\s*\(""")
        current_func = None
        func_start = 0

        for line_num, line in enumerate(lines, 1):
            m = func_def_regex.search(line)
            if m:
                if current_func and (line_num - func_start > 100):
                    findings.append(ScanFinding(
                        id=str(uuid.uuid4()),
                        rule_id="QUAL-002",
                        title="Overly Long Function",
                        description=f"Function '{current_func}' exceeds 100 lines ({line_num - func_start} lines).",
                        severity=Severity.MEDIUM,
                        category=IssueCategory.MAINTAINABILITY,
                        file_path=file_path,
                        line_number=func_start,
                        recommendation="Refactor the function into smaller modular helper functions."
                    ))
                current_func = m.group(1)
                func_start = line_num

        return findings
