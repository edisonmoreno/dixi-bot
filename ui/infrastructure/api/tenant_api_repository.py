from typing import Any
import httpx
from domain.model.plan_model import Plan
from domain.model.tenant_model import Tenant
from domain.model.subcription_model import Subscription
from infrastructure.api.api_config_model import ApiConfig
from infrastructure.api.util_format import Format


class TenantApiRepository:
    def __init__(self, api_config: ApiConfig):
        self._api_config = api_config

    @staticmethod
    def _build_plan(plans_payload: dict[str, Any] | None) -> Plan:
        if not isinstance(plans_payload, dict):
            return Plan()

        return Plan(
            id=plans_payload.get("id"),
            name=plans_payload.get("name"),
            description=plans_payload.get("description"),
            status=plans_payload.get("status")
        )

    @staticmethod
    def _build_subscription(subscriptions_payload: list[dict[str, Any]],) -> list[Subscription]:
        if not isinstance(subscriptions_payload, list):
            return []

        subscriptions: list[Subscription] = []

        for item in subscriptions_payload:
            subscriptions.append(
                Subscription(
                    id=item["id"],
                    status=item.get("status", ""),
                    period_start=Format.toDatetime(item["periodStart"]),
                    period_end=Format.toDatetime(item["periodEnd"]),
                    plan=TenantApiRepository._build_plan(item.get("plan"))
                )
            )

        return subscriptions

    def get_by_id(self, tenant_id: str) -> Tenant:
        # TODO: Quitar find_all y consumir httpx.get por id
        tenants: list[Subscription] = self.find_all()
        tenant = next((item for item in tenants if item.id == tenant_id), None)
        return tenant

    def find_all(self) -> list[Tenant]:
        response = httpx.get(
            url=self._api_config.url,
            headers=self._api_config.headers,
            timeout=self._api_config.timeout
        )
        response.raise_for_status()

        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise ValueError(
                "La respuesta del API no contiene un objeto 'data' válido.")

        tenants: list[Tenant] = []
        for item in payload["data"]:
            if not isinstance(item, dict):
                raise ValueError("Cada elemento de 'data' debe ser un objeto.")
            tenants.append(
                Tenant(
                    id=item["id"],
                    name=item["name"],
                    status=item["status"],
                    created_at=Format.toDatetime(item["createdAt"]),
                    updated_at=Format.toDatetime(item["updatedAt"]),
                    subscriptions=TenantApiRepository._build_subscription(
                        item.get("subscriptions")),
                )
            )

        return tenants
