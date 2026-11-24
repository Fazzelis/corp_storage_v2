from core.repositories.project_repository import ProjectRepository
from core.repositories.user_repository import UserRepository
from core.exceptions.user_exceptions import (
    UserNotFound
)
from core.dto.default_dto import DefaultDto

from uuid import UUID

class ProjectService:
    def __init__(self, project_repo: ProjectRepository, user_repo: UserRepository):
        self._project_repository = project_repo
        self._user_repository = user_repo

    async def create_project(self, project_title: str, user_id: UUID) -> DefaultDto:
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            UserNotFound()
        await self._project_repository.post(project_title=project_title, user_id=user_id)

        return DefaultDto(message="Проект успешно создан")
