from typing import Optional
from pydantic import BaseModel, Field


class ReportExportRequest(BaseModel):
    repository_id: str
    format: str = Field("markdown", description="Options: 'markdown', 'json'")


class ReportExportResponse(BaseModel):
    repository_id: str
    format: str
    file_path: str
    download_url: str
