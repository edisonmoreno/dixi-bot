from dataclasses import dataclass
from datetime import datetime


@dataclass
class Plan:
    id: str = ""
    name: str = ""
    description: str = ""
    status: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None
