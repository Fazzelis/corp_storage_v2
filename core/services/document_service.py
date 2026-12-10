from uuid import UUID, uuid4
from io import BytesIO
from docx import Document as DocxDocument
from pathlib import Path

from core.dto.document_dto import DocumentsDto, DocumentDto
from core.exceptions.project_exceptions import ProjectNotFoundException
from core.exceptions.user_exceptions import UserNotFound
from core.repositories.user_repository import UserRepository
from core.repositories.project_repository import ProjectRepository
from core.repositories.document_repository import DocumentRepository
from configuration import settings
from core.dto.default_dto import DefaultDto

def create_empty_docx() -> bytes:
    doc = DocxDocument()

    buffer = BytesIO()
    doc.save(buffer)

    return buffer.getvalue()


class DocumentService:
    def __init__(self, user_repo: UserRepository, project_repo: ProjectRepository, document_repo: DocumentRepository):
        self._user_repository = user_repo
        self._project_repository = project_repo
        self._document_repository = document_repo

    async def create_document(self, project_id: UUID, document_name: str, user_id: UUID):
        user = await self._user_repository.get_by_id(user_id=user_id)
        if not user:
            raise UserNotFound()

        project = await self._project_repository.get_by_id(project_id=project_id, user_id=user_id)
        if not project:
            raise ProjectNotFoundException()

        project_dir = (Path(settings.project_dir)/"projects"/str(project.id))
        project_dir.mkdir(parents=True, exist_ok=True)

        document_id = uuid4()
        document_path = project_dir/f"{str(document_id)}.docx"

        # room_id = str(uuid4())
        room_id = f"docx:{document_id}"

        try:
            with document_path.open("xb") as file:
                file.write(create_empty_docx())
                await self._document_repository.post(
                    document_id=document_id,
                    project_id=project.id,
                    document_name=document_name,
                    document_path=document_path.as_posix(),
                    user_id=user.id,
                    room_id=room_id
                )
        except Exception as e:
            if document_path.exists():
                document_path.unlink()
            raise e

        return DefaultDto(
            message="Документ успешно создался"
        )

    async def get_documents(self, user_id: UUID, project_id: UUID, page: int, size: int):
        user = await self._user_repository.get_by_id(user_id=user_id)
        if not user:
            raise UserNotFound()

        project = await self._project_repository.get_by_id(project_id=project_id, user_id=user_id)
        if not project:
            raise ProjectNotFoundException()

        documents, total = await self._document_repository.get_by_project_id(project_id=project.id, page=page, size=size)
        pages = (total + size - 1) // size

        return DocumentsDto(
            documents=[
                DocumentDto(
                    document_id=document.id,
                    document_name=document.name,
                    created_at=document.created_at
                )
                for document in documents
            ],
            total=total,
            page=page,
            pages=pages,
            size=size,
            has_next=page < pages,
            has_previous= page > 1
        )
