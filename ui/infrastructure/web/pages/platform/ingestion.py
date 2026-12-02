from nicegui import ui


def render(request) -> None:
    ui.label("Documentos en FAILED de todos los tenants, con error_detail")
