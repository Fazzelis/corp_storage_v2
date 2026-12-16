from core.dto.project_dto import ProjectTitleAndId, ProjectTitlesAndIds, ProjectFilterDto
from core.enums.project_scope import ProjectFilterEnum
from core.exceptions.project_exceptions import ProjectScopeNotFoundException, ProjectNotFoundException, \
    ProjectInviteAccessDeniedException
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
            raise UserNotFound()
        await self._project_repository.post(project_title=project_title, user_id=user_id)

        return DefaultDto(message="Проект успешно создан")

    async def get_projects(self, user_id: UUID, filter: ProjectFilterEnum, page: int, size: int) -> ProjectTitlesAndIds:
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFound()
        if filter == ProjectFilterEnum.ALL:
            projects, total = await self._project_repository.get_all(user_id=user_id, page=page, size=size)
        elif filter == ProjectFilterEnum.MY:
            projects, total = await self._project_repository.get_mine(user_id=user_id, page=page, size=size)
        elif filter == ProjectFilterEnum.OTHERS:
            projects, total = await self._project_repository.get_joined(user_id=user_id, page=page, size=size)
        else:
            raise ProjectScopeNotFoundException()

        pages = (total + size - 1) // size

        return ProjectTitlesAndIds(
            projects=[
                ProjectTitleAndId(
                    title=project.title,
                    id=project.id,
                )
                for project in projects
            ],
            total=total,
            page=page,
            size=size,
            pages=pages,
            has_next=page < pages,
            has_previous=page > 1,
        )

    async def get_project_filters(self) -> list[ProjectFilterDto]:
        return [
            ProjectFilterDto(filter_enum=scope.value, filter_name=scope.label)
            for scope in ProjectFilterEnum
        ]

    async def invite_into_project(
            self,
            user_id: UUID,
            project_id: UUID,
            invited_employee_email: str,
    ) -> DefaultDto:
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFound()
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise ProjectNotFoundException()
        if project.owner_id != user_id:
            raise ProjectInviteAccessDeniedException()

        invited_user = await self._user_repository.get_by_email(email=invited_employee_email)
        if not invited_user:
            raise UserNotFound()

        new_project_member = await self._project_repository.add_user_into_project(
            user_id=invited_user.id,
            project_id=project.id,
        )

        return DefaultDto(message="Приглашение успешно отправлено!")
