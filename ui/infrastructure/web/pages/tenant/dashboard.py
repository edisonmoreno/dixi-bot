from nicegui import ui


def render(request) -> None:
    ui.label(
        "Conversaciones, mensajes, handoffs, tokens, tiempos de respuesta, "
        "consumo y plan (solo OWNER)"
    )
