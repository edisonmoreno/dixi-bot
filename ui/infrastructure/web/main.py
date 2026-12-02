from dataclasses import asdict
import os
from pathlib import Path
import secrets
import urllib.parse

import httpx
from fastapi import Request
from nicegui import app, ui

from application.config import settings
from application.container import build_user_tenant_use_case
from application.exceptions import AuthenticationError
from infrastructure.auth.auth_service import get_user_from_token, get_id_token
from infrastructure.web.config.constants import (
    SITE_TYPE_WEB_ADMIN,
    SITE_TYPE_WEB_APP,
    STORAGE_ID_TOKEN,
    STORAGE_TENANT_ID,
    STORAGE_USER_PROFILE,
    STORAGE_USER_TENANTS,
)
from infrastructure.web.config.route_catalog import (
    ROUTES,
    is_route_authorized,
)
from infrastructure.web.pages import build_menu
from infrastructure.web.pages.agent import conversations as agent_conversations
from infrastructure.web.pages.account import profile as account_profile
from infrastructure.web.pages.platform import ingestion, tenants, tenants_form, usage
from infrastructure.web.pages.tenant import (
    agent,
    channels,
    company,
    conversations,
    dashboard,
    documents,
    team,
)


BASE_DIR = Path(__file__).resolve().parents[2]


def _site_type(request: Request) -> str:
    host = request.headers.get("host", "").split(":", maxsplit=1)[0]
    return (
        SITE_TYPE_WEB_ADMIN
        if host.startswith("admin.")
        else SITE_TYPE_WEB_APP
    )


def _get_cognito_config(site_type: str) -> dict[str, str]:
    if site_type == SITE_TYPE_WEB_ADMIN:
        return {
            "domain": settings.cognito_webadmin_domain,
            "client_id": settings.cognito_webadmin_client_id,
            "client_secret": (
                settings.cognito_webadmin_client_secret.get_secret_value()
            ),
            "redirect_uri": settings.cognito_webadmin_redirect_uri,
            "scope": settings.cognito_webadmin_scope,
        }
    return {
        "domain": settings.cognito_webapp_domain,
        "client_id": settings.cognito_webapp_client_id,
        "client_secret": settings.cognito_webapp_client_secret.get_secret_value(),
        "redirect_uri": settings.cognito_webapp_redirect_uri,
        "scope": settings.cognito_webapp_scope,
    }


def _login_url(config: dict) -> str:
    params = urllib.parse.urlencode({
        "client_id": config["client_id"],
        "response_type": "code",
        "scope": config["scope"],
        "redirect_uri": config["redirect_uri"],
    })
    return f"{config['domain']}/login?{params}"


def _logout_url(config: dict) -> str:
    params = urllib.parse.urlencode({
        "client_id": config["client_id"],
        "logout_uri": config["redirect_uri"],
    })
    return f"{config['domain']}/logout?{params}"


def _authenticate(request: Request) -> tuple[str, dict, dict] | None:
    site_type = _site_type(request)
    config = _get_cognito_config(site_type)

    profile = app.storage.user.get(STORAGE_USER_PROFILE)
    auth_code = request.query_params.get("code")
    if auth_code:
        try:
            id_token = get_id_token(auth_code, config)
            profile = get_user_from_token(id_token)
        except AuthenticationError as error:
            app.storage.user.pop(STORAGE_USER_PROFILE, None)
            ui.label(f"No se pudo completar el inicio de sesión: {error}").classes(
                "text-negative"
            )
            ui.button("Volver a iniciar sesión",
                      on_click=lambda: ui.navigate.to(_login_url(config)))
            return None
        app.storage.user[STORAGE_ID_TOKEN] = id_token
        app.storage.user[STORAGE_USER_PROFILE] = profile
        app.storage.user.pop(STORAGE_USER_TENANTS, None)
        app.storage.user.pop(STORAGE_TENANT_ID, None)
        ui.navigate.to(request.url.path)
        return None

    if profile is None:
        id_token = app.storage.user.get(STORAGE_ID_TOKEN)
        if id_token:
            try:
                profile = get_user_from_token(id_token)
            except AuthenticationError:
                app.storage.user.pop(STORAGE_ID_TOKEN, None)
            else:
                app.storage.user[STORAGE_USER_PROFILE] = profile

    if profile is None:
        ui.label("Inicia sesión para continuar.")
        ui.button(
            "Iniciar sesión",
            on_click=lambda: ui.navigate.to(_login_url(config)),
            icon="login",
        ).props("color=primary")
        return None

    return site_type, profile, config


def _get_user_tenants() -> list[dict[str, str]]:
    user_tenants = app.storage.user.get(STORAGE_USER_TENANTS)
    if user_tenants is not None:
        return user_tenants

    id_token = app.storage.user.get(STORAGE_ID_TOKEN)
    if not id_token:
        raise ValueError("No se encontró el token de sesión.")

    user_tenants = [
        asdict(tenant)
        for tenant in build_user_tenant_use_case().find_by_user(id_token)
    ]
    app.storage.user[STORAGE_USER_TENANTS] = user_tenants
    return user_tenants


def _select_tenant(
    tenant_id: str | None,
    current_path: str,
    tenant_ids: set[str],
) -> None:
    if not tenant_id or tenant_id not in tenant_ids:
        ui.notify(
            "La empresa seleccionada no está disponible.",
            type="negative",
        )
        return
    app.storage.user[STORAGE_TENANT_ID] = tenant_id
    ui.navigate.to(current_path)


def _render_navigation_item(
    label: str,
    icon: str,
    path: str,
    current_path: str,
    *,
    icon_only: bool = False,
) -> None:
    with ui.item(
        on_click=lambda: ui.navigate.to(path)
    ).props("clickable v-ripple dense").classes("rounded-lg") as item:
        if current_path == path:
            item.props("active")
        with ui.item_section().props("avatar"):
            ui.icon(icon).classes("text-grey-7")
        if icon_only:
            item.tooltip(label)
        else:
            with ui.item_section():
                ui.item_label(label)


def _render_shell(
    request: Request,
    render_page,
) -> None:
    authenticated = _authenticate(request)
    if authenticated is None:
        return

    site_type, profile, config = authenticated
    if site_type == SITE_TYPE_WEB_ADMIN:
        user_tenants = []
        active_tenant = None
    elif request.url.path == ROUTES["profile"].path:
        user_tenants = app.storage.user.get(STORAGE_USER_TENANTS, [])
        active_tenant_id = app.storage.user.get(STORAGE_TENANT_ID)
        active_tenant = next(
            (
                tenant
                for tenant in user_tenants
                if tenant["id"] == active_tenant_id
            ),
            None,
        )
    else:
        try:
            user_tenants = _get_user_tenants()
        except (httpx.HTTPError, ValueError) as error:
            ui.label(
                f"No se pudieron consultar los tenants del usuario: {error}"
            ).classes("text-negative")
            return

        if not user_tenants:
            ui.label("Tu usuario no tiene acceso a ninguna empresa.").classes(
                "text-negative"
            )
            return

        tenant_ids = {tenant["id"] for tenant in user_tenants}
        active_tenant_id = app.storage.user.get(STORAGE_TENANT_ID)
        if active_tenant_id not in tenant_ids:
            active_tenant_id = user_tenants[0]["id"]
            app.storage.user[STORAGE_TENANT_ID] = active_tenant_id
        active_tenant = next(
            tenant
            for tenant in user_tenants
            if tenant["id"] == active_tenant_id
        )

    role = active_tenant["role"] if active_tenant else None
    sections = build_menu.get_sections(site_type, role)
    menu_paths = {
        path
        for links in sections.values()
        for _, _, path in links
    }
    if not is_route_authorized(site_type, role, request.url.path):
        ui.label("No tienes permiso para acceder a esta página.").classes(
            "text-negative"
        )
        return

    sidebar_state = {"collapsed": False}
    menu_drawer = ui.left_drawer(value=True).classes(
        "bg-grey-1 border-r border-grey-3"
    )
    with ui.header().classes(
        "items-center justify-between bg-white text-grey-9 border-b border-grey-3 shadow-sm px-3"
    ):
        collapse_button = ui.button(
            icon="menu",
            on_click=lambda: toggle_sidebar(),
        ).props("flat round color=grey-8").tooltip("Contraer menú")
        with ui.row().classes("items-center gap-1"):
            ui.icon("smart_toy").classes("text-secondary text-2xl")
            ui.label("Dixi Bot").classes("text-h6 text-weight-medium")
        ui.space()
        with ui.row().classes("items-center gap-1"):
            if active_tenant and len(user_tenants) > 1:
                tenant_ids = {tenant["id"] for tenant in user_tenants}
                tenant_options = {
                    tenant["id"]: (
                        f"{tenant['name'] or tenant['id']} ({tenant['role']})"
                    )
                    for tenant in user_tenants
                }
                tenant_selector = ui.select(
                    options=tenant_options,
                    value=active_tenant["id"],
                    with_input=True,
                ).props("outlined dense options-dense").classes("w-64")
                tenant_selector.on_value_change(
                    lambda event: _select_tenant(
                        event.value,
                        request.url.path,
                        tenant_ids,
                    )
                )
            ui.separator().props("vertical").classes("q-mx-sm")
            with ui.dropdown_button(
                profile["given_name"],
                icon="account_circle",
                auto_close=True,
            ).props("flat text-color=grey-9").classes("normal-case rounded-borders"):
                ui.menu_item(
                    "Perfil",
                    on_click=lambda: ui.navigate.to(ROUTES["profile"].path),
                )
                ui.menu_item(
                    "Configuración",
                    on_click=lambda: ui.navigate.to(ROUTES["company"].path),
                ).set_enabled(ROUTES["company"].path in menu_paths)
                ui.menu_item(
                    "Cerrar sesión",
                    on_click=lambda: _logout(config),
                )

    def toggle_sidebar() -> None:
        sidebar_state["collapsed"] = not sidebar_state["collapsed"]
        menu_drawer.props.set_bool("mini", sidebar_state["collapsed"])
        collapse_button.props["icon"] = ("menu"
                                         if sidebar_state["collapsed"]
                                         else "menu")
        collapse_button.tooltip("Expandir menú"
                                if sidebar_state["collapsed"]
                                else "Contraer menú")

    with menu_drawer:
        with ui.list().props("padding dense").classes("w-full"):
            for section_name, links in sections.items():
                ui.label(section_name.upper()).classes(
                    "w-full px-4 pt-3 pb-1 text-caption text-weight-bold text-grey-6 tracking-widest")
                for label, icon, path in links:
                    _render_navigation_item(
                        label,
                        icon,
                        path,
                        request.url.path
                    )

    with menu_drawer.add_slot("mini"):
        with ui.list().props("padding dense").classes("w-full"):
            for links in sections.values():
                ui.label("\u00a0").classes(
                    "invisible w-full px-4 pt-3 pb-1 text-caption")
                for label, icon, path in links:
                    _render_navigation_item(
                        label,
                        icon,
                        path,
                        request.url.path,
                        icon_only=True,
                    )

    with ui.column().classes("w-full max-w-screen-xl mx-auto p-4"):
        render_page(request)

    with ui.footer().classes("justify-between bg-grey-1 text-grey-6 border-t border-grey-3 text-caption px-2"):
        ui.label(f"{site_type} | {profile['external_id']}")
        ui.label("© 2026 EdiService · Todos los derechos reservados")


def _logout(config: dict) -> None:
    app.storage.user.clear()
    ui.navigate.to(_logout_url(config))


@ui.page(ROUTES["home"].path)
def home(request: Request) -> None:
    authenticated = _authenticate(request)
    if authenticated is None:
        return

    site_type, _, _ = authenticated
    if site_type == SITE_TYPE_WEB_ADMIN:
        ui.navigate.to(ROUTES["tenants"].path)
        return

    try:
        user_tenants = _get_user_tenants()
    except (httpx.HTTPError, ValueError) as error:
        ui.label(
            f"No se pudieron consultar los tenants del usuario: {error}"
        ).classes("text-negative")
        return

    if not user_tenants:
        ui.navigate.to(ROUTES["profile"].path)
        return

    tenant_ids = {tenant["id"] for tenant in user_tenants}
    active_tenant_id = app.storage.user.get(STORAGE_TENANT_ID)
    if active_tenant_id not in tenant_ids:
        active_tenant_id = user_tenants[0]["id"]
        app.storage.user[STORAGE_TENANT_ID] = active_tenant_id
    active_tenant = next(
        tenant
        for tenant in user_tenants
        if tenant["id"] == active_tenant_id
    )
    sections = build_menu.get_sections(site_type, active_tenant["role"])
    destination = next(
        (
            path
            for links in sections.values()
            for _, _, path in links
        ),
        ROUTES["profile"].path,
    )
    ui.navigate.to(destination)


@ui.page(ROUTES["tenants"].path)
def tenants_page(request: Request) -> None:
    _render_shell(request, tenants.render)


@ui.page(ROUTES["tenant_form"].path)
def tenants_form_page(request: Request) -> None:
    _render_shell(request, tenants_form.render)


@ui.page(ROUTES["usage"].path)
def usage_page(request: Request) -> None:
    _render_shell(request, usage.render)


@ui.page(ROUTES["ingestion"].path)
def ingestion_page(request: Request) -> None:
    _render_shell(request, ingestion.render)


@ui.page(ROUTES["dashboard"].path)
def dashboard_page(request: Request) -> None:
    _render_shell(request, dashboard.render)


@ui.page(ROUTES["conversations"].path)
def conversations_page(request: Request) -> None:
    _render_shell(request, conversations.render)


@ui.page(ROUTES["documents"].path)
def documents_page(request: Request) -> None:
    _render_shell(request, documents.render)


@ui.page(ROUTES["company"].path)
def company_page(request: Request) -> None:
    _render_shell(request, company.render)


@ui.page(ROUTES["agent"].path)
def agent_page(request: Request) -> None:
    _render_shell(request, agent.render)


@ui.page(ROUTES["channels"].path)
def channels_page(request: Request) -> None:
    _render_shell(request, channels.render)


@ui.page(ROUTES["team"].path)
def team_page(request: Request) -> None:
    _render_shell(request, team.render)


@ui.page(ROUTES["my_conversations"].path)
def agent_conversations_page(request: Request) -> None:
    _render_shell(request, agent_conversations.render)


@ui.page(ROUTES["profile"].path)
def profile_page(request: Request) -> None:
    _render_shell(request, account_profile.render)


def main() -> None:
    cert_path = BASE_DIR / "certs" / "dixibot-https-cert.pem"
    key_path = BASE_DIR / "certs" / "dixibot-https-key.pem"
    icon_svg = '''<svg xmlns="http://www.w3.org/2000/svg" enable-background="new 0 0 24 24" height="24px" viewBox="0 0 24 24" width="24px" fill="#2854C5"><g><rect fill="none" height="24" width="24" y="0"/></g><g><g><path d="M20,9V7c0-1.1-0.9-2-2-2h-3c0-1.66-1.34-3-3-3S9,3.34,9,5H6C4.9,5,4,5.9,4,7v2c-1.66,0-3,1.34-3,3s1.34,3,3,3v4 c0,1.1,0.9,2,2,2h12c1.1,0,2-0.9,2-2v-4c1.66,0,3-1.34,3-3S21.66,9,20,9z M18,19L6,19V7h12V19z M9,13c-0.83,0-1.5-0.67-1.5-1.5 S8.17,10,9,10s1.5,0.67,1.5,1.5S9.83,13,9,13z M16.5,11.5c0,0.83-0.67,1.5-1.5,1.5s-1.5-0.67-1.5-1.5S14.17,10,15,10 S16.5,10.67,16.5,11.5z M8,15h8v2H8V15z"/></g></g></svg>'''
    ui.run(
        title="Dixi Bot | Tú asistente",
        favicon=icon_svg,
        host="0.0.0.0",
        port=8501,
        ssl_certfile=str(cert_path),
        ssl_keyfile=str(key_path),
        storage_secret=os.getenv(
            "NICEGUI_STORAGE_SECRET") or secrets.token_urlsafe(32),
        language="es",
    )
