from dataclasses import dataclass, field
from datetime import datetime
from domain.model.plan_model import Plan


@dataclass
class Subscription:
    id: str = ""
    tenant_id: str = ""
    plan: Plan = field(default_factory=Plan)
    status: str = ""
    period_start: datetime | None = None
    period_end: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
