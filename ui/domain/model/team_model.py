from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class TeamMember:
    id: str = ""
    external_id: str = ""
    email: str = ""
    full_name: str = ""
    role: str = ""
    availability: str = ""


@dataclass
class TeamInvitation:
    id: str = ""
    email: str = ""
    status: str = ""
    role: str = ""
    expires_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class Team:
    members: list[TeamMember] = field(default_factory=list)
    invitations: list[TeamInvitation] = field(default_factory=list)
