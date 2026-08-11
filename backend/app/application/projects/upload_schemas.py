from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class BugFindingDTO(BaseModel):
    rule_id: str
    title: str
    file_path: str
    line_number: int
    description: str
    recommendation: Optional[str] = None


class DebuggingReportDTO(BaseModel):
    total_issues: int
    findings: List[BugFindingDTO]


class ZipUploadResponse(BaseModel):
    project_id: str
    project_name: str
    project_type: str
    repository_id: str
    total_files: int
    total_symbols: int
    project_explanation: str
    debugging_report: DebuggingReportDTO
    clarifying_questions: List[str]
    feature_suggestions: List[str]


class DebugQueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    file_path: Optional[str] = None


class DebugQueryResponse(BaseModel):
    answer: str
    suggested_fix: Optional[str] = None
