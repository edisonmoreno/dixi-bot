import httpx

from application.exceptions import AuthenticationError
from utils.crypto import decode_base64


def get_user_from_token(id_token: str) -> dict[str, str]:
    """Decodificar un token para retornar external_id, email, y otros."""
    token_parts = id_token.split(".") if id_token else []
    if len(token_parts) != 3:
        raise AuthenticationError(
            "El token proporcionado está vacío o no es un JWT válido.")

    try:
        payload_claims = decode_base64(token_parts[1])
    except ValueError as error:
        raise AuthenticationError(
            "Formato de token corrupto o ilegible."
        ) from error
    if not isinstance(payload_claims, dict):
        raise AuthenticationError("El contenido del token no es válido.")

    def _get_claim(claim: str) -> str:
        value = payload_claims.get(claim, "")
        if value is None:
            return ""
        if not isinstance(value, str):
            raise AuthenticationError(
                f"El dato '{claim}' del token no es válido."
            )
        return value

    user_external_id = _get_claim("sub")
    user_email = _get_claim("email")
    given_name = _get_claim("given_name")
    family_name = _get_claim("family_name")
    user_full_name = (
        _get_claim("name")
        or f"{given_name} {family_name}".strip()
        or user_email.split("@")[0].lower()
    )

    return {
        "external_id": user_external_id,
        "email": user_email,
        "given_name": given_name,
        "family_name": family_name,
        "full_name": user_full_name,
    }


def get_id_token(code: str, config: dict[str, str]) -> str:
    """Obtener el token del usuario autenticado."""
    try:
        response = httpx.post(
            f"{config['domain']}/oauth2/token",
            data={
                "grant_type": "authorization_code",
                "client_id": config["client_id"],
                "client_secret": config["client_secret"],
                "code": code,
                "redirect_uri": config["redirect_uri"],
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        response.raise_for_status()
        response_payload = response.json()
    except (httpx.HTTPError, httpx.InvalidURL) as error:
        raise AuthenticationError(
            "No se pudo comunicar con Cognito."
        ) from error
    except (KeyError, ValueError) as error:
        raise AuthenticationError(
            "La configuración o respuesta de Cognito no es válida."
        ) from error

    if not isinstance(response_payload, dict):
        raise AuthenticationError("La respuesta de Cognito no es válida.")
    id_token = response_payload.get("id_token")
    if not isinstance(id_token, str) or not id_token:
        raise AuthenticationError("Cognito no devolvió un id_token válido.")
    return id_token
