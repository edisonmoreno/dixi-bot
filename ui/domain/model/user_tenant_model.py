from dataclasses import dataclass


@dataclass
class UserTenant:
    id: str = ""
    name: str = ""
    role: str = ""
    status: str = ""
