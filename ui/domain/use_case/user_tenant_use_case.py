from domain.model.user_tenant_model import UserTenant
from domain.ports.user_tenant_repository import UserTenantRepository


class UserTenantUseCase:
    def __init__(self, repository: UserTenantRepository):
        self._repository = repository

    def find_by_user(self, id_token: str) -> list[UserTenant]:
        return self._repository.find_by_user(id_token)
