from application.config import settings
from domain.use_case.agent_use_case import AgentUseCase
from domain.use_case.team_use_case import TeamUseCase
from domain.use_case.tenant_use_case import TenantUseCase
from domain.use_case.user_tenant_use_case import UserTenantUseCase
from infrastructure.api.agent_api_repository import AgentApiRepository
from infrastructure.api.team_api_repository import TeamApiRepository
from infrastructure.api.tenant_api_repository import TenantApiRepository
from infrastructure.api.user_tenant_api_repository import UserTenantApiRepository
from infrastructure.api.api_config_model import ApiConfig


def _build_api_config(path: str) -> ApiConfig:
    endpoint_url = f"{str(settings.url_host).rstrip('/')}/{path.lstrip('/')}"
    return ApiConfig(
        url=endpoint_url,
        headers={
            "x-api-key": settings.url_api_key.get_secret_value()
        },
        timeout=settings.url_timeout_seconds
    )


def build_agent_use_case(tenant_id: str) -> AgentUseCase:
    api_config = _build_api_config("agent")
    api_config.headers["tenant-id"] = tenant_id
    repository = AgentApiRepository(api_config)
    return AgentUseCase(repository)


def build_tenant_use_case() -> TenantUseCase:
    repository = TenantApiRepository(_build_api_config("tenants"))
    return TenantUseCase(repository)


def build_team_use_case(tenant_id: str) -> TeamUseCase:
    api_config = _build_api_config("tenants/team")
    api_config.headers["tenant-id"] = tenant_id
    repository = TeamApiRepository(api_config)
    return TeamUseCase(repository)


def build_user_tenant_use_case() -> UserTenantUseCase:
    repository = UserTenantApiRepository(
        _build_api_config("users/me/tenants")
    )
    return UserTenantUseCase(repository)
