from dataclasses import dataclass, field
from datetime import datetime
from domain.model.subcription_model import Subscription


@dataclass
class Tenant:
    id: str = ""
    name: str = ""
    status: str = "ACTIVE"
    created_at: datetime | None = None
    updated_at: datetime | None = None
    subscriptions: list[Subscription] = field(default_factory=list)
