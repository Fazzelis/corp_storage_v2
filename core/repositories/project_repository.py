from uuid import UUID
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
