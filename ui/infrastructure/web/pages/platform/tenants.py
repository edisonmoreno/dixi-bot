from urllib.parse import quote

import httpx
from nicegui import ui

from application.container import build_tenant_use_case
from infrastructure.web.config.catalogs import TENANT_STATUS
from infrastructure.web.config.route_catalog import ROUTES


def render(request) -> None:
    ui.label("Clientes").classes("text-h4 text-grey-9 text-weight-medium")
    ui.button(
        "Nuevo cliente",
        icon="add_circle",
        on_click=lambda: ui.navigate.to(ROUTES["tenant_form"].path),
    ).props("color=primary")
    tenant_use_case = build_tenant_use_case()
    try:
        tenants = tenant_use_case.find_all()
    except (httpx.HTTPError, ValueError) as error:
        ui.label(f"No se pudieron cargar los clientes: {error}").classes(
            "text-negative")
        return

    with ui.row().classes("w-full items-end"):
        search_input = ui.input(
            "Buscar",
            placeholder="Nombre o código",
        ).classes("grow")
        status_filter = ui.select(
            options={"Todos": "Todos", **TENANT_STATUS},
            value="Todos",
            label="Estado",
        ).classes("w-48")

    columns = [
        {"name": "name", "label": "Organización", "field": "name",
            "align": "left", "sortable": True},
        {"name": "status", "label": "Estado", "field": "status",
            "sortable": True},
        {"name": "subscriptions", "label": "Subscriptions", "field": "subscriptions",
            "sortable": True},
        {"name": "created_at", "label": "Creado en", "field": "created_at",
            "sortable": True},
        {"name": "action", "label": "Acciones", "field": "action",
            "align": "center", "sortable": False},
    ]
    rows = [
        {
            "id": tenant.id,
            "name": tenant.name,
            "status": TENANT_STATUS.get(
                tenant.status, tenant.status
            ),
            "tenant_status": tenant.status,
            "subscriptions": len(tenant.subscriptions),
            "created_at": (
                tenant.created_at.strftime("%Y-%m-%d")
                if tenant.created_at
                else ""
            ),
            "action": "",
        }
        for tenant in tenants
    ]
    table = ui.table(
        columns=columns,
        rows=rows,
        row_key="id",
        pagination={"rowsPerPage": 5},
    ).props("hide-no-data").classes("w-full")
    with table.add_slot("body-cell-action"):
        with table.cell("action"):
            ui.button(icon="edit").props("flat round dense").tooltip("Editar cliente").on(
                "click",
                js_handler="() => emit(props.row.id)",
                handler=lambda event: ui.navigate.to(
                    f"{ROUTES['tenant_form'].path}?tenant_id={quote(str(event.args))}"
                ),
            )

    empty_message = ui.label().classes("text-caption")

    def update(reset_page: bool = False) -> None:
        search = (search_input.value or "").strip().casefold()
        status = status_filter.value
        visible_rows = [
            row
            for row in rows
            if search in f"{row['name']} {row['id']}".casefold()
            and (status == "Todos" or row["tenant_status"] == status)
        ]
        table.rows = visible_rows
        table.update()
        if not rows:
            empty_message.set_text("No hay clientes para mostrar.")
            empty_message.set_visibility(True)
        elif not visible_rows:
            empty_message.set_text(
                "No hay resultados con los filtros aplicados."
            )
            empty_message.set_visibility(True)
        else:
            empty_message.set_visibility(False)

        if reset_page:
            table.pagination = {**table.pagination, "page": 1}

    for control in (search_input, status_filter):
        control.on_value_change(lambda _: update(reset_page=True))
    update()
