from typing import Optional, List
from pydantic import BaseModel, Field


class ChatQueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    repository_id: Optional[str] = None


class SourceContextDTO(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    snippet: str


class ChatQueryResponse(BaseModel):
    answer: str
    sources: List[SourceContextDTO]
