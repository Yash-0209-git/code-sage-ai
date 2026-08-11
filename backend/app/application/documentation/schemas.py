from typing import Optional
from pydantic import BaseModel, Field


class DocGenerateRequest(BaseModel):
    repository_id: str
    doc_type: str = Field("readme", description="Options: 'readme', 'api_docs', 'architecture'")


class DocGenerateResponse(BaseModel):
    repository_id: str
    doc_type: str
    generated_content: str
