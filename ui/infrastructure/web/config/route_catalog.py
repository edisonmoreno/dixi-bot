from dataclasses import dataclass

from infrastructure.web.config.constants import (
    SITE_TYPE_WEB_ADMIN,
    SITE_TYPE_WEB_APP,
)


@dataclass(frozen=True)
class MenuItem:
    section: str
    label: str
    icon: str


@dataclass(frozen=True)
class RouteDefinition:
    path: str
    site_types: frozenset[str]
    roles: frozenset[str] | None = None
    menu_item: MenuItem | None = None


ADMIN_SITE = frozenset({SITE_TYPE_WEB_ADMIN})
APP_SITE = frozenset({SITE_TYPE_WEB_APP})
ALL_SITES = frozenset({SITE_TYPE_WEB_ADMIN, SITE_TYPE_WEB_APP})
OWNER_ADMIN_ROLES = frozenset({"OWNER", "ADMIN"})

ROUTES = {
    "home": RouteDefinition("/", ALL_SITES),
    "tenants": RouteDefinition(
        "/tenants",
        ADMIN_SITE,
        menu_item=MenuItem("Plataforma", "Clientes", "business"),
    ),
    "tenant_form": RouteDefinition("/tenant-form", ADMIN_SITE),
    "usage": RouteDefinition(
        "/usage",
        ADMIN_SITE,
        menu_item=MenuItem("Plataforma", "Uso y consumo", "bar_chart"),
    ),
    "ingestion": RouteDefinition(
        "/ingestion",
        ADMIN_SITE,
        menu_item=MenuItem("Plataforma", "Ingesta", "error_outline"),
    ),
    "dashboard": RouteDefinition(
        "/dashboard",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Chatbot", "Dashboard", "dashboard"),
    ),
    "conversations": RouteDefinition(
        "/conversations",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Chatbot", "Conversaciones", "chat"),
    ),
    "documents": RouteDefinition(
        "/documents",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Chatbot", "Documentos", "menu_book"),
    ),
    "company": RouteDefinition(
        "/company",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Configuración", "Empresa", "store"),
    ),
    "agent": RouteDefinition(
        "/agent",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Configuración", "Agente", "smart_toy"),
    ),
    "channels": RouteDefinition(
        "/channels",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Configuración", "Canales", "forum"),
    ),
    "team": RouteDefinition(
        "/team",
        APP_SITE,
        OWNER_ADMIN_ROLES,
        MenuItem("Configuración", "Equipo", "group"),
    ),
    "my_conversations": RouteDefinition(
        "/my-conversations",
        APP_SITE,
        frozenset({"AGENT"}),
        MenuItem("Atención", "Mis conversaciones", "chat"),
    ),
    "profile": RouteDefinition("/profile", ALL_SITES),
}

ROUTES_BY_PATH = {
    route.path: route
    for route in ROUTES.values()
}


def is_route_authorized(
    site_type: str,
    role: str | None,
    path: str,
) -> bool:
    route = ROUTES_BY_PATH.get(path)
    if route is None or site_type not in route.site_types:
        return False
    return route.roles is None or role in route.roles
