from dataclasses import asdict
import httpx
from domain.model.agent_model import Agent
from infrastructure.api.api_config_model import ApiConfig


class AgentApiRepository:
    def __init__(self, api_config: ApiConfig):
        self._api_config = api_config

    def get_by_id(self, agent_id: str) -> Agent:
        response = httpx.get(
            url=self._api_config.url,
            headers=self._api_config.headers,
            timeout=self._api_config.timeout
        )
        response.raise_for_status()

        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
            raise ValueError(
                "La respuesta del API no contiene un objeto 'data' válido.")

        data = payload["data"]
        defaults = Agent()

        return Agent(
            id=data.get("id", defaults.id),
            name=data.get("name", defaults.name),
            description=data.get("description", defaults.description),
            instructions=data.get("instructions", defaults.instructions),
            tone=data.get("tone", defaults.tone),
            language=data.get("language", defaults.language),
            temperature=float(data.get("temperature", defaults.temperature)),
            max_tokens=int(data.get("max_tokens", defaults.max_tokens)),
        )

    def save(self, agent: Agent) -> None:
        response = httpx.put(
            url=self._api_config.url,
            headers=self._api_config.headers,
            timeout=self._api_config.timeout,
            json={"data": asdict(agent)}
        )
        response.raise_for_status()
