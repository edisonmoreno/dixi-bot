import httpx
from nicegui import app, ui

from application.container import build_agent_use_case
from domain.model.agent_model import Agent
from infrastructure.web.config.catalogs import LANGUAGES, TONES
from infrastructure.web.config.constants import STORAGE_TENANT_ID


def render(request) -> None:
    tenant_id = app.storage.user.get(STORAGE_TENANT_ID)
    if not tenant_id:
        ui.label(
            "Selecciona una empresa para continuar."
        ).classes("text-negative")
        return

    agent_use_case = build_agent_use_case(tenant_id)
    try:
        agent_model = agent_use_case.get_by_id(agent_id="1")
    except (httpx.HTTPError, ValueError) as error:
        ui.label(f"No se pudo cargar el agente: {error}").classes(
            "text-negative")
        return

    name = ui.input(
        "Nombre del agente",
        value=agent_model.name,
        placeholder="Ingresa el nombre del agente",
        validation={"Máximo 100 caracteres": lambda value: len(value) <= 100},
    ).classes("w-full")
    description = ui.textarea(
        "Descripción",
        value=agent_model.description,
        placeholder="Describe tu agente",
    ).props("maxlength=250").classes("w-full")
    instructions = ui.textarea(
        "Instrucciones",
        value=agent_model.instructions,
        placeholder="Cómo debe comportarse el agente, indique las tareas y cómo las completa.",
    ).props("maxlength=8000").classes("w-full")

    with ui.grid(columns=2).classes("w-full gap-3"):
        tone = ui.select(
            options=TONES,
            value=agent_model.tone if agent_model.tone in TONES else None,
            label="Tono",
            with_input=True,
            new_value_mode="add-unique",
        ).classes("w-full")
        language = ui.select(
            options=LANGUAGES,
            value=agent_model.language or None,
            label="Idioma",
        ).classes("w-full")

    with ui.grid(columns=2).classes("w-full gap-4"):
        with ui.column().classes("w-full"):
            ui.label("Temperatura")
            temperature = ui.slider(
                min=0.0,
                max=2.0,
                step=0.1,
                value=agent_model.temperature,
            ).props("label-always").classes("w-full")

        with ui.column().classes("w-full"):
            ui.label("Máximo de tokens")
            max_tokens = ui.slider(
                min=1,
                max=4000,
                step=1,
                value=agent_model.max_tokens,
            ).props("label-always").classes("w-full")

    def save() -> None:
        if not name.value.strip():
            ui.notify("Completa el nombre del agente.", type="negative")
            return
        updated_agent = Agent(
            id=agent_model.id,
            name=name.value,
            description=description.value or "",
            instructions=instructions.value or "",
            tone=tone.value or "",
            language=language.value or "",
            temperature=float(temperature.value),
            max_tokens=int(max_tokens.value),
        )
        ui.notify(f"Info: {updated_agent}", type="positive")

    ui.button("Guardar cambios", on_click=save).props("color=primary")
