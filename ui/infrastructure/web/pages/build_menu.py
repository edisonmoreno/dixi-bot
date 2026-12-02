from infrastructure.web.config.route_catalog import (
    ROUTES,
    is_route_authorized,
)


def get_sections(
    site_type: str,
    role: str | None,
) -> dict[str, list[tuple[str, str, str]]]:
    sections: dict[str, list[tuple[str, str, str]]] = {}
    for route in ROUTES.values():
        menu_item = route.menu_item
        if menu_item is None or not is_route_authorized(
            site_type,
            role,
            route.path,
        ):
            continue
        sections.setdefault(menu_item.section, []).append(
            (menu_item.label, menu_item.icon, route.path)
        )
    return sections
