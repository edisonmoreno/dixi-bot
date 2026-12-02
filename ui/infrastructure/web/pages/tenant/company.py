import json
from datetime import date, time
from zoneinfo import available_timezones

from nicegui import app, ui

from infrastructure.web.config.catalogs import WEEKDAYS
from infrastructure.web.config.constants import STORAGE_TENANT_ID

TIMEZONES = sorted(available_timezones())


def render(request) -> None:
    current_time_zone = "America/Bogota"
    tenant_id = app.storage.user.get(STORAGE_TENANT_ID, "")
    ui.input(
        "Nombre de la empresa",
        value=tenant_id,
        placeholder="Ingresa el nombre de la empresa",
        validation={"Este campo es obligatorio.": lambda value: bool(value.strip())},
    ).props("maxlength=200").classes("w-full")
    with ui.grid(columns=4).classes("w-full items-end gap-3"):
        ui.input("Estado", value="Activo").props("disable").classes("col-span-1")
        ui.input("Plan", value="Gratis").props("disable").classes("col-span-1")
        timezone = ui.select(
            options=TIMEZONES,
            value=current_time_zone if current_time_zone in TIMEZONES else None,
            label="Zona horaria",
        ).classes("col-span-2")

    weekly_controls = {}
    with ui.expansion("Configuración del horario semanal").classes("w-full"):
        ui.label("Activa cada día y define su horario.").classes("text-caption")
        with ui.grid(columns=9).classes("w-full items-center gap-x-2"):
            ui.label("Día").classes("col-span-3 text-weight-bold")
            for label in ("Abierto", "Apertura", "Cierre"):
                ui.label(label).classes("col-span-2 text-weight-bold")
        for day_code, day_label in WEEKDAYS:
            with ui.grid(columns=9).classes("w-full items-center gap-x-2"):
                ui.label(day_label).classes("col-span-3")
                is_open = ui.checkbox(
                    "Abierto",
                    value=day_code not in ("6", "7"),
                ).classes("col-span-2")
                opens_at = ui.time_input(value="09:00").classes("col-span-2")
                closes_at = ui.time_input(value="17:00").classes("col-span-2")
                opens_at.bind_enabled_from(is_open, "value")
                closes_at.bind_enabled_from(is_open, "value")
                weekly_controls[day_code] = (is_open, opens_at, closes_at)

    weekly_summary = ui.label().classes("text-info")
    validation_message = ui.label().classes("text-warning")

    def get_weekly_schedule() -> tuple[dict, list[str], list[str]]:
        schedule = {}
        summary = []
        invalid_days = []
        for day_code, day_label in WEEKDAYS:
            is_open, opens_at, closes_at = weekly_controls[day_code]
            if not is_open.value:
                schedule[day_code] = []
                continue
            try:
                opening_time = time.fromisoformat(opens_at.value)
                closing_time = time.fromisoformat(closes_at.value)
            except ValueError:
                invalid_days.append(day_label)
                schedule[day_code] = None
            else:
                if opening_time >= closing_time:
                    invalid_days.append(day_label)
                    schedule[day_code] = None
                    continue
                schedule[day_code] = [{
                    "start": opening_time.strftime("%H:%M"),
                    "end": closing_time.strftime("%H:%M"),
                }]
                summary.append(
                    f"{day_label}: {opening_time.strftime('%H:%M')}–"
                    f"{closing_time.strftime('%H:%M')}"
                )
        return schedule, invalid_days, summary

    def update_weekly_summary() -> None:
        _, invalid_days, summary = get_weekly_schedule()
        if invalid_days:
            weekly_summary.set_text(
                "Corrige los horarios de: " + ", ".join(invalid_days) + "."
            )
        elif summary:
            weekly_summary.set_text("Resumen semanal · " + " · ".join(summary))
        else:
            weekly_summary.set_text("No hay horarios laborales configurados.")

    for day_controls in weekly_controls.values():
        for control in day_controls:
            control.on_value_change(lambda _: update_weekly_summary())
    update_weekly_summary()

    exceptions = {}
    with ui.expansion("Excepciones y festivos").classes("w-full"):
        ui.label("Una excepción sustituye el horario de esa fecha.").classes(
            "text-caption"
        )
        with ui.grid(columns=17).classes("w-full items-end gap-x-3"):
            exception_date = ui.date_input(
                "Fecha",
                value=date.today().isoformat(),
            ).classes("col-span-4")
            exception_open = ui.checkbox("Abierto").classes("col-span-2")
            exception_start = ui.time_input(value="09:00").classes("col-span-4")
            exception_end = ui.time_input(value="17:00").classes("col-span-4")
            exception_start.bind_enabled_from(exception_open, "value")
            exception_end.bind_enabled_from(exception_open, "value")
            ui.button("Agregar", icon="add", on_click=lambda: add_exception()).classes(
                "col-span-3"
            )

        exceptions_view = ui.column().classes("w-full")

        def refresh_exceptions() -> None:
            exceptions_view.clear()
            with exceptions_view:
                for date_key, intervals in sorted(exceptions.items()):
                    with ui.grid(columns=11).classes("w-full items-center gap-2"):
                        ui.label(date_key).classes("col-span-3")
                        ui.label(
                            "Cerrado"
                            if not intervals
                            else f'{intervals[0]["start"]}–{intervals[0]["end"]}'
                        ).classes("col-span-7")
                        ui.button(
                            "Quitar",
                            icon="delete",
                            on_click=lambda date_key=date_key: remove_exception(date_key),
                        ).props("flat").classes("col-span-1")

        def remove_exception(date_key: str) -> None:
            exceptions.pop(date_key, None)
            refresh_exceptions()

        def add_exception() -> None:
            try:
                date.fromisoformat(exception_date.value)
            except ValueError:
                ui.notify("Selecciona una fecha válida.", type="negative")
                return
            if exception_open.value:
                try:
                    opening_time = time.fromisoformat(exception_start.value)
                    closing_time = time.fromisoformat(exception_end.value)
                except ValueError:
                    ui.notify("Ingresa horas válidas en formato HH:MM.", type="negative")
                    return
                if opening_time >= closing_time:
                    ui.notify(
                        "La hora de cierre debe ser posterior a la de apertura.",
                        type="negative",
                    )
                    return
            intervals = (
                [{
                    "start": opening_time.strftime("%H:%M"),
                    "end": closing_time.strftime("%H:%M"),
                }]
                if exception_open.value
                else []
            )
            exceptions[exception_date.value] = intervals
            refresh_exceptions()

        refresh_exceptions()

    output = ui.column().classes("w-full")

    def generate_json() -> None:
        schedule, invalid_days, _ = get_weekly_schedule()
        if invalid_days:
            validation_message.set_text(
                "Corrige los horarios semanales antes de generar el JSON."
            )
            return
        validation_message.set_text("")
        business_hours = {
            "version": 1,
            "weekly": schedule,
            "exceptions": exceptions.copy(),
        }
        schedule_json = json.dumps(
            {
                "timezone": timezone.value,
                "business_hours": business_hours,
            },
            ensure_ascii=False,
            indent=2,
        )
        output.clear()
        with output:
            ui.button(
                "Descargar horario JSON",
                icon="download",
                on_click=lambda: ui.download.content(
                    schedule_json,
                    "horario_empresa.json",
                    "application/json",
                ),
            )
            with ui.expansion("Ver JSON generado").classes("w-full"):
                ui.code(schedule_json, language="json").classes("w-full")

    ui.button("Generar JSON", on_click=generate_json).props("color=primary")
