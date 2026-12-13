from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from sqlalchemy.orm import selectinload

from core.models.document import Document
from core.models.document_collaboration import DocumentCollaboration

class DocumentRepository:
    def __init__(self, db_session: AsyncSession):
        self._db = db_session

    async def post(
            self,
            document_id: UUID,
            project_id: UUID,
            document_name: str,
            document_path: str,
            user_id: UUID,
            room_id: str,
            initial_update_path=str
    ) -> tuple[Document, DocumentCollaboration]:
        new_document = Document(
            id=document_id,
            project_id=project_id,
            name=document_name,
            document_path=document_path,
            created_at=datetime.now(timezone.utc),
            created_by=user_id,
        )
        self._db.add(new_document)
        new_document_collaboration = DocumentCollaboration(
            document_id=document_id,
            room_id=room_id,
            initial_update_path=initial_update_path
        )
        self._db.add(new_document_collaboration)
        await self._db.commit()
        return new_document, new_document_collaboration

    async def get_by_project_id(self, project_id: UUID, page: int, size: int) -> tuple[list[Document], int]:
        offset = (page - 1) * size

        total = await self._db.scalar(
            select(func.count(Document.id))
            .where(Document.project_id == project_id)
        )

        result = await self._db.execute(
            select(Document)
            .options(
                selectinload(Document.creator)
            )
            .where(Document.project_id == project_id)
            .order_by(Document.created_at.desc(), Document.id)
            .limit(size)
            .offset(offset)
        )

        return list(result.scalars().all()), int(total or 0)

    async def get_by_document_id_with_collaboration(self, project_id: UUID, document_id: UUID) -> Document | None:
        result = await self._db.execute(
            select(Document)
            .options(
                selectinload(Document.collaboration)
            )
            .where(
                Document.id == document_id,
                Document.project_id == project_id
            )
        )

        return result.scalar_one_or_none()
