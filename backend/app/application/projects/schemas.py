from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


class CreateProjectRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    id: str
    owner_id: str
    name: str
    description: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CreateRepositoryRequest(BaseModel):
    project_id: str
    name: str
    local_path: str
    url: Optional[str] = None
    default_branch: str = "main"
    language: Optional[str] = None


class RepositoryResponse(BaseModel):
    id: str
    project_id: str
    name: str
    local_path: str
    url: Optional[str] = None
    default_branch: str
    language: Optional[str] = None
    is_indexed: bool
    last_indexed_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IndexingResultResponse(BaseModel):
    repository_id: str
    total_files_scanned: int
    files_parsed: int
    total_symbols: int
    symbols: List[Dict[str, Any]]
    dependency_graph: Dict[str, List[str]]
    call_graph: Dict[str, List[str]]
