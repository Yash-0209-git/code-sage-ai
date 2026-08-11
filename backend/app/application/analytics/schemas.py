from typing import Dict, List, Any
from pydantic import BaseModel


class ProjectAnalyticsResponse(BaseModel):
    project_id: str
    project_name: str
    health_score: int
    tech_debt_rating: str
    security_posture: str
    total_repositories: int
    total_files: int
    total_symbols: int
    language_breakdown: Dict[str, int]
