from typing import Protocol

from domain.model.team_model import Team


class TeamRepository(Protocol):
    def get_team(self) -> Team:
        ...
