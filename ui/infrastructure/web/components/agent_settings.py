from typing import Any
from nicegui import ui

from infrastructure.web.config.catalogs import PROVIDERS


def render_agent_settings(
    *,
    provider: str,
    model: str,
    temperature: float,
    timeout: int,
    max_tokens: int,
    max_retries: int
) -> dict[str, Any]:
    with ui.grid(columns=2).classes("w-full gap-4"):
        with ui.column().classes("w-full"):
            provider_control = ui.select(
                options=PROVIDERS,
                value=provider or None,
                label="Proveedor",
            ).classes("w-full")

            ui.label("Temperatura")
            temperature_control = ui.slider(
                min=0.0,
                max=2.0,
                step=0.1,
                value=temperature,
            ).props("label-always").classes("w-full")
            value_label = ui.label(f"{temperature:.1f}").classes("text-grey-7")
            temperature_control.on_value_change(
                lambda event: value_label.set_text(f"{event.value:.1f}")
            )

            ui.label("Tiempo de espera (en segundos)")
            timeout_control = ui.slider(
                min=1,
                max=300,
                step=1,
                value=timeout,
            ).props("label-always").classes("w-full")

        with ui.column().classes("w-full"):
            model_control = ui.input(
                "Nombre del modelo",
                value=model,
                placeholder="Ingresa el nombre del modelo",
            ).classes("w-full")

            ui.label("Máximo de tokens")
            max_tokens_control = ui.slider(
                min=50,
                max=10000,
                step=50,
                value=max_tokens,
            ).props("label-always").classes("w-full")

            ui.label("Reintentos")
            max_retries_control = ui.slider(
                min=1,
                max=10,
                step=1,
                value=max_retries,
            ).props("label-always").classes("w-full")
            ui.label().bind_text_from(max_retries_control, 'value')

    return {
        "provider": provider_control,
        "temperature": temperature_control,
        "timeout": timeout_control,
        "model": model_control,
        "max_tokens": max_tokens_control,
        "max_retries": max_retries_control,
    }
