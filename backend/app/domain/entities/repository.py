from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class RepositoryEntity:
    id: str
    project_id: str
    name: str
    local_path: str
    url: Optional[str] = None
    default_branch: str = "main"
    language: Optional[str] = None
    is_indexed: bool = False
    last_indexed_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
