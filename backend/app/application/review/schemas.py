from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class SnippetScanRequest(BaseModel):
    code_snippet: str = Field(..., min_length=1)
    file_name: str = "snippet.py"


class ScanFindingResponse(BaseModel):
    id: str
    rule_id: str
    title: str
    description: str
    severity: str
    category: str
    file_path: str
    line_number: int
    snippet: Optional[str] = None
    recommendation: Optional[str] = None


class RepositoryScanResponse(BaseModel):
    repository_id: Optional[str] = None
    total_files_scanned: int
    total_findings: int
    severity_summary: Dict[str, int]
    findings: List[ScanFindingResponse]
