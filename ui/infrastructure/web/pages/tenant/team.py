import httpx
from nicegui import app, ui

from application.container import build_team_use_case
from infrastructure.web.config.constants import STORAGE_TENANT_ID


def render(request) -> None:
    ui.label("Equipo").classes("text-h4 text-grey-9 text-weight-medium")

    tenant_id = app.storage.user.get(STORAGE_TENANT_ID)
    if not tenant_id:
        ui.label(
            "Selecciona una empresa para continuar."
        ).classes("text-negative")
        return

    try:
        team = build_team_use_case(tenant_id).get_team()
    except (httpx.HTTPError, ValueError) as error:
        ui.label(
            f"No se pudo cargar el equipo: {error}"
        ).classes("text-negative")
        return

    members_rows = [
        {
            "id": member.id,
            "full_name": member.full_name,
            "email": member.email,
            "external_id": member.external_id,
            "role": member.role,
        }
        for member in team.members
    ]
    invitations_rows = [
        {
            "id": invitation.id,
            "email": invitation.email,
            "status": invitation.status,
            "role": invitation.role,
            "expires_at": (
                invitation.expires_at.strftime("%Y-%m-%d")
                if invitation.expires_at
                else ""
            ),
        }
        for invitation in team.invitations
    ]

    with ui.tabs().classes("w-full").props("align=left") as tabs:
        members_tab = ui.tab("Miembros")
        invitations_tab = ui.tab("Invitaciones")
    with ui.tab_panels(tabs, value=members_tab).classes("w-full"):
        with ui.tab_panel(members_tab):
            with ui.row().classes("w-full items-end"):
                members_search = ui.input(
                    "Buscar",
                    placeholder="Nombre, correo o external ID",
                ).classes("grow")
                member_roles = sorted(
                    {row["role"] for row in members_rows if row["role"]}
                )
                members_role_filter = ui.select(
                    options=["Todos", *member_roles],
                    value="Todos",
                    label="Rol",
                ).classes("w-40")

            members_table = ui.table(
                columns=[
                    {"name": "full_name", "label": "Nombre", "field": "full_name",
                     "align": "left", "sortable": True},
                    {"name": "email", "label": "Correo", "field": "email",
                     "align": "left", "sortable": True},
                    {"name": "external_id", "label": "External ID",
                     "field": "external_id", "align": "left", "sortable": True},
                    {"name": "role", "label": "Rol", "field": "role",
                     "align": "left", "sortable": True},
                ],
                rows=members_rows,
                row_key="id",
                pagination={"rowsPerPage": 5},
            ).props("hide-no-data").classes("w-full")
            members_empty_message = ui.label().classes("text-caption")

            def update_members(reset_page: bool = False) -> None:
                search = (members_search.value or "").strip().casefold()
                role = members_role_filter.value
                visible_rows = [
                    row
                    for row in members_rows
                    if search in (
                        f"{row['full_name']} {row['email']} "
                        f"{row['external_id']}"
                    ).casefold()
                    and (role == "Todos" or row["role"] == role)
                ]
                members_table.rows = visible_rows
                members_table.update()
                if not members_rows:
                    members_empty_message.set_text(
                        "No hay miembros para mostrar."
                    )
                    members_empty_message.set_visibility(True)
                elif not visible_rows:
                    members_empty_message.set_text(
                        "No hay resultados con los filtros aplicados."
                    )
                    members_empty_message.set_visibility(True)
                else:
                    members_empty_message.set_visibility(False)
                if reset_page:
                    members_table.pagination = {
                        **members_table.pagination,
                        "page": 1,
                    }

            for control in (members_search, members_role_filter):
                control.on_value_change(
                    lambda _: update_members(reset_page=True)
                )
            update_members()

        with ui.tab_panel(invitations_tab):
            with ui.row().classes("w-full items-end"):
                invitations_search = ui.input(
                    "Buscar",
                    placeholder="Correo",
                ).classes("grow")
                invitation_roles = sorted(
                    {row["role"] for row in invitations_rows if row["role"]}
                )
                invitations_role_filter = ui.select(
                    options=["Todos", *invitation_roles],
                    value="Todos",
                    label="Rol",
                ).classes("w-40")
                invitation_statuses = sorted(
                    {
                        row["status"]
                        for row in invitations_rows
                        if row["status"]
                    }
                )
                invitations_status_filter = ui.select(
                    options=["Todos", *invitation_statuses],
                    value="Todos",
                    label="Estado",
                ).classes("w-40")

            invitations_table = ui.table(
                columns=[
                    {"name": "email", "label": "Correo", "field": "email",
                     "align": "left", "sortable": True},
                    {"name": "role", "label": "Rol", "field": "role",
                     "align": "left", "sortable": True},
                    {"name": "status", "label": "Estado", "field": "status",
                     "align": "left", "sortable": True},
                    {"name": "expires_at", "label": "Fecha de expiración",
                     "field": "expires_at", "align": "left", "sortable": True},
                ],
                rows=invitations_rows,
                row_key="id",
                pagination={"rowsPerPage": 5},
            ).props("hide-no-data").classes("w-full")
            invitations_empty_message = ui.label().classes("text-caption")

            def update_invitations(reset_page: bool = False) -> None:
                search = (invitations_search.value or "").strip().casefold()
                role = invitations_role_filter.value
                status = invitations_status_filter.value
                visible_rows = [
                    row
                    for row in invitations_rows
                    if search in row["email"].casefold()
                    and (role == "Todos" or row["role"] == role)
                    and (status == "Todos" or row["status"] == status)
                ]
                invitations_table.rows = visible_rows
                invitations_table.update()
                if not invitations_rows:
                    invitations_empty_message.set_text(
                        "No hay invitaciones para mostrar."
                    )
                    invitations_empty_message.set_visibility(True)
                elif not visible_rows:
                    invitations_empty_message.set_text(
                        "No hay resultados con los filtros aplicados."
                    )
                    invitations_empty_message.set_visibility(True)
                else:
                    invitations_empty_message.set_visibility(False)
                if reset_page:
                    invitations_table.pagination = {
                        **invitations_table.pagination,
                        "page": 1,
                    }

            for control in (
                invitations_search,
                invitations_role_filter,
                invitations_status_filter,
            ):
                control.on_value_change(
                    lambda _: update_invitations(reset_page=True)
                )
            update_invitations()
