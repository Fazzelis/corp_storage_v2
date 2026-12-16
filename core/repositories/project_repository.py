from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from core.models.project import Project
from core.models.project_member import ProjectMember

class ProjectRepository:
    def __init__(self, db_session: AsyncSession):
        self._db = db_session
    async def post(self, project_title: str, user_id: UUID) -> Project:
        now = datetime.now(timezone.utc)
        new_project = Project(
            title=project_title,
            created_at=now,
            owner_id=user_id,
        )
        self._db.add(new_project)
        await self._db.flush()

        new_project_member = ProjectMember(
            project_id=new_project.id,
            user_id=user_id,
            joined_at=now,
        )
        self._db.add(new_project_member)
        await self._db.commit()
        await self._db.refresh(new_project)
        return new_project

    async def get_by_id(self, project_id: UUID, user_id: UUID) -> Project | None:
        result = await self._db.execute(
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                Project.id == project_id,
                ProjectMember.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_all(self, user_id: UUID, page: int, size: int) -> tuple[list[Project], int]:
        offset =  (page - 1) * size

        total = await self._db.scalar(
            select(func.count(Project.id))
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                ProjectMember.user_id == user_id
            )
        )

        result = await self._db.execute(
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                ProjectMember.user_id == user_id
            )
            .order_by(Project.created_at.desc(), Project.id.desc())
            .limit(size)
            .offset(offset)
        )
        return list(result.scalars().all()), int(total or 0)

    async def get_mine(self, user_id: UUID, page: int, size: int) -> tuple[list[Project], int]:
        offset = (page - 1) * size

        total = await self._db.scalar(
            select(func.count(Project.id))
            .where(
                Project.owner_id == user_id
            )
        )

        result = await self._db.execute(
            select(Project)
            .where(
                Project.owner_id == user_id
            )
            .order_by(Project.created_at.desc(), Project.id.desc())
            .limit(size)
            .offset(offset)
        )
        return list(result.scalars().all()), int(total or 0)

    async def get_joined(self, user_id: UUID, page: int, size: int) -> tuple[list[Project], int]:
        offset = (page - 1) * size

        total = await self._db.scalar(
            select(func.count(Project.id))
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                ProjectMember.user_id == user_id,
                Project.owner_id != user_id,
            )
        )

        result = await self._db.execute(
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                ProjectMember.user_id == user_id,
                Project.owner_id != user_id,
            )
            .order_by(Project.created_at.desc(), Project.id.desc())
            .limit(size)
            .offset(offset)
        )
        return list(result.scalars().all()), int(total or 0)

    async def add_user_into_project(self, user_id: UUID, project_id: UUID) -> ProjectMember:
        new_member = ProjectMember(
            project_id=project_id,
            user_id=user_id,
            joined_at=datetime.now(timezone.utc),
        )

        self._db.add(new_member)
        await self._db.commit()
        await self._db.refresh(new_member)
        return new_member
