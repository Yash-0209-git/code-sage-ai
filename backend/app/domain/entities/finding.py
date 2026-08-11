from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any


class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class IssueCategory(str, Enum):
    SECURITY = "SECURITY"
    VULNERABILITY = "VULNERABILITY"
    SECRET_LEAK = "SECRET_LEAK"
    CODE_QUALITY = "CODE_QUALITY"
    PERFORMANCE = "PERFORMANCE"
    MAINTAINABILITY = "MAINTAINABILITY"


@dataclass
class ScanFinding:
    id: str
    rule_id: str
    title: str
    description: str
    severity: Severity
    category: IssueCategory
    file_path: str
    line_number: int
    snippet: Optional[str] = None
    recommendation: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
