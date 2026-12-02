import json

from fastapi import Request
from nicegui import ui

from application.container import build_tenant_use_case
from domain.model.tenant_model import Tenant
from infrastructure.web.config.catalogs import SUBSCRIPTION_STATUS
from infrastructure.web.config.route_catalog import ROUTES


tenant_use_case = build_tenant_use_case()


def _render_subscriptions(tenant: Tenant) -> None:
    rows = [
        {
            "id": subscription.id,
            "status": SUBSCRIPTION_STATUS.get(
                subscription.status, subscription.status
            ),
            "period_start": (
                subscription.period_start.strftime("%Y-%m-%d")
                if subscription.period_start
                else ""
            ),
            "period_end": (
                subscription.period_end.strftime("%Y-%m-%d")
                if subscription.period_end
                else "Sin fecha de término"
            ),
            "plan": (
                "BETA_TESTER"
            ),
        }
        for subscription in tenant.subscriptions
    ]

    columns = [
        {"name": "period_start", "label": "Inicia", "field": "period_start",
         "align": "left"},
        {"name": "period_end", "label": "Termina", "field": "period_end",
         "align": "left"},
        {"name": "plan", "label": "Plan", "field": "plan",
         "align": "left"},
        {"name": "status", "label": "Estado", "field": "status",
         "align": "left"},
    ]
    ui.table(columns=columns, rows=rows, row_key="id").props(
        "hide-no-data"
    ).classes("w-full")
    if not rows:
        ui.label("No hay suscripciones para mostrar.").classes("text-caption")


def render(request: Request) -> None:
    tenant_id = request.query_params.get("tenant_id")
    with ui.row().classes("w-full items-center gap-2"):
        ui.button(
            icon="arrow_back",
            on_click=lambda: ui.navigate.to(ROUTES["tenants"].path),
        ).props("flat round").tooltip("Volver a clientes")
        ui.label("Cliente").classes("text-h4 text-grey-9 text-weight-medium")

    tenant = tenant_use_case.get_by_id(tenant_id)
    if tenant is None:
        tenant = Tenant()

    with ui.grid(columns=4).classes("w-full gap-2"):
        name = ui.input(
            "Nombre de la empresa",
            placeholder="Ingrese el nombre de la empresa",
            value=tenant.name,
            validation={
                "Completa el nombre de la empresa.": lambda value: bool(value.strip())},
        ).props("maxlength=200").classes("col-span-3 w-full")
        status = ui.input(
            "Estado",
            value=tenant.status,
        ).props("disable").classes("col-span-1 w-full")

    ui.label("Suscripciones").classes("text-h6")
    _render_subscriptions(tenant)

    preview = ui.column().classes("w-full")

    def prepare_tenant_configuration() -> None:
        if not (name.value or "").strip():
            ui.notify("Completa el nombre de la empresa.", type="negative")
            return

        payload = {
            "name": name.value.strip(),
            "status": status.value,
        }
        payload_json = json.dumps(
            payload, ensure_ascii=False, indent=2)
        preview.clear()
        with preview:
            ui.label("La persistencia del cliente en el API aún no está conectada.").classes(
                "text-info"
            )
            ui.label("Configuración del cliente preparada").classes("text-h6")
            ui.code(payload_json, language="json").classes("w-full")

    ui.button(
        "Preparar configuración",
        on_click=prepare_tenant_configuration,
    ).props("color=primary")
