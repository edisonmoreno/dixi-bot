from nicegui import ui


def render(request) -> None:
    ui.label(
        "Tokens por Cliente (tenant) y por modelo "
        "(messages.tokens_input/output, model)"
    )
