from typing import Protocol

from domain.model.user_tenant_model import UserTenant


class UserTenantRepository(Protocol):
    def find_by_user(self, id_token: str) -> list[UserTenant]:
        ...
