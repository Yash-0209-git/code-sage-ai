from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional, List


@dataclass
class ProjectEntity:
    id: str
    owner_id: str
    name: str
    description: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
