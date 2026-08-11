from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class MultiAgentReviewRequest(BaseModel):
    code_content: str = Field(..., min_length=1)
    file_name: Optional[str] = "main.py"


class AgentReportResponse(BaseModel):
    agent_name: str
    analysis: str
    status: str


class MultiAgentReviewResponse(BaseModel):
    summary: str
    agent_reports: List[AgentReportResponse]
