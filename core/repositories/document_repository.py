from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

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
            room_id: str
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
        await self._db.flush()
        new_document_collaboration = DocumentCollaboration(
            document_id=new_document.id,
            room_id=room_id,
            initial_update_path=None
        )
        self._db.add(new_document_collaboration)
        await self._db.commit()
        return new_document, new_document_collaboration
