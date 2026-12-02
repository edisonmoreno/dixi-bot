from typing import Any

import httpx

from domain.model.user_tenant_model import UserTenant
from infrastructure.api.api_config_model import ApiConfig


class UserTenantApiRepository:
    def __init__(self, api_config: ApiConfig):
        self._api_config = api_config

    def find_by_user(self, id_token: str) -> list[UserTenant]:
        headers = {
            **self._api_config.headers,
            "Authorization": f"Bearer {id_token}",
        }
        response = httpx.get(
            url=self._api_config.url,
            headers=headers,
            timeout=self._api_config.timeout,
        )
        response.raise_for_status()

        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(
            payload.get("data"), dict
        ):
            raise ValueError(
                "La respuesta del API no contiene un objeto 'data' válido."
            )

        tenants_payload: Any = payload["data"].get("tenants")
        if not isinstance(tenants_payload, list):
            raise ValueError(
                "La respuesta del API no contiene una lista 'data.tenants'."
            )

        tenants = []
        for item in tenants_payload:
            if not isinstance(item, dict):
                raise ValueError("Cada tenant del usuario debe ser un objeto.")
            tenant_id = item.get("id")
            if not isinstance(tenant_id, str) or not tenant_id:
                raise ValueError("Cada tenant del usuario debe tener un 'id'.")
            tenants.append(
                UserTenant(
                    id=tenant_id,
                    name=item.get("name", ""),
                    role=item.get("role", ""),
                    status=item.get("status", ""),
                )
            )

        return tenants
