from typing import Any

import httpx

from domain.model.team_model import Team, TeamInvitation, TeamMember
from infrastructure.api.api_config_model import ApiConfig
from infrastructure.api.util_format import Format


class TeamApiRepository:
    def __init__(self, api_config: ApiConfig):
        self._api_config = api_config

    def get_team(self) -> Team:
        response = httpx.get(
            url=self._api_config.url,
            headers=self._api_config.headers,
            timeout=self._api_config.timeout,
        )
        response.raise_for_status()

        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
            raise ValueError(
                "La respuesta del API no contiene un objeto 'data' válido."
            )

        data: dict[str, Any] = payload["data"]
        members_payload = data.get("members", [])
        invitations_payload = data.get("invitations", [])
        if (
            not isinstance(members_payload, list)
            or not isinstance(invitations_payload, list)
        ):
            raise ValueError("La respuesta del API contiene listas de equipo inválidas.")

        members = [
            TeamMember(
                id=item.get("id", ""),
                external_id=item.get("externalId", ""),
                email=item.get("email", ""),
                full_name=item.get("fullName", ""),
                role=item.get("role", ""),
                availability=item.get("availability", ""),
            )
            for item in members_payload
            if isinstance(item, dict)
        ]
        invitations = [
            TeamInvitation(
                id=item.get("id", ""),
                email=item.get("email", ""),
                status=item.get("status", ""),
                role=item.get("role", ""),
                expires_at=Format.toDatetime(item.get("expiresAt")),
                created_at=Format.toDatetime(item.get("createdAt")),
                updated_at=Format.toDatetime(item.get("updatedAt")),
            )
            for item in invitations_payload
            if isinstance(item, dict)
        ]
        if (
            len(members) != len(members_payload)
            or len(invitations) != len(invitations_payload)
        ):
            raise ValueError("Cada miembro e invitación debe ser un objeto.")

        return Team(members=members, invitations=invitations)
