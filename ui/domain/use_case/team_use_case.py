from domain.model.team_model import Team
from domain.ports.team_repository import TeamRepository


class TeamUseCase:
    def __init__(self, repository: TeamRepository):
        self._repository = repository

    def get_team(self) -> Team:
        return self._repository.get_team()
