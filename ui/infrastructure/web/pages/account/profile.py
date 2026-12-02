from nicegui import app, ui

from infrastructure.web.config.constants import STORAGE_USER_PROFILE


def render(request) -> None:
    profile = app.storage.user.get(STORAGE_USER_PROFILE, {})
    ui.label("Perfil y cerrar sesión")
    ui.markdown(f"**Id:** {profile.get('external_id', '')}")
    ui.markdown(f"**Nombre:** {profile.get('full_name', '')}")
    ui.markdown(f"**Correo:** {profile.get('email', '')}")
    ui.markdown(f"**Nombres:** {profile.get('given_name', '')}")
    ui.markdown(f"**Apellidos:** {profile.get('family_name', '')}")
