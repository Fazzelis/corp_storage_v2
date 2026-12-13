from uuid import UUID, uuid4
from io import BytesIO
from docx import Document as DocxDocument
from pathlib import Path
import asyncio

from core.dto.document_dto import DocumentsDto, DocumentDto, DocumentOpenDto, DocumentContentDto
from core.exceptions.project_exceptions import ProjectNotFoundException
from core.exceptions.user_exceptions import UserNotFound
from core.repositories.user_repository import UserRepository
from core.repositories.project_repository import ProjectRepository
from core.repositories.document_repository import DocumentRepository
from configuration import settings
from core.dto.default_dto import DefaultDto
from core.exceptions.document_exceptions import DocumentNotFoundException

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
        seed_path = project_dir/f"{str(document_id)}.bin"

        room_id = f"docx:{document_id}"

        generate_seed_script_path = (
            Path(settings.betteroffice_dir)
            / "apps"
            / "demo"
            / "scripts"
            / "build-docx-seed.ts"
        )

        try:
            with document_path.open("xb") as file:
                file.write(create_empty_docx())
                process = await asyncio.create_subprocess_exec(
                    "cmd.exe",
                    "/c",
                    settings.bun_exe,
                    "run",
                    str(generate_seed_script_path.resolve()),
                    str(document_path.resolve()),
                    str(seed_path.resolve()),
                    str(document_id),
                    cwd=settings.betteroffice_dir,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, stderr = await process.communicate()
                if process.returncode != 0:
                    raise RuntimeError(
                        f"Seed generation failed:\n"
                        f"{stderr.decode(errors='replace')}"
                    )
                if not seed_path.is_file():
                    raise RuntimeError("Seed file was not created")

                await self._document_repository.post(
                    document_id=document_id,
                    project_id=project.id,
                    document_name=document_name,
                    document_path=document_path.as_posix(),
                    user_id=user.id,
                    room_id=room_id,
                    initial_update_path=seed_path.as_posix()
                )
        except Exception as e:
            for path in (document_path, seed_path):
                if path.exists():
                    path.unlink()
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
                    created_at=document.created_at,
                    created_by=document.creator.email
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

    async def open_document(self, project_id: UUID, document_id: UUID, user_id: UUID) -> DocumentOpenDto:
        user = await self._user_repository.get_by_id(user_id=user_id)
        if not user:
            raise UserNotFound()

        project = await self._project_repository.get_by_id(project_id=project_id, user_id=user_id)
        if not project:
            raise ProjectNotFoundException()

        document = await self._document_repository.get_by_document_id_with_collaboration(
            project_id=project_id,
            document_id=document_id
        )
        if not document:
            raise DocumentNotFoundException()

        return DocumentOpenDto(
            document_id=document.id,
            document_name=document.name,
            room_id=document.collaboration.room_id
        )

    async def get_document_content(self, project_id: UUID, document_id: UUID, user_id: UUID):
        user = await self._user_repository.get_by_id(user_id=user_id)
        if not user:
            raise UserNotFound()

        project = await self._project_repository.get_by_id(project_id=project_id, user_id=user_id)
        if not project:
            raise ProjectNotFoundException()

        document = await self._document_repository.get_by_document_id_with_collaboration(
            project_id=project_id,
            document_id=document_id
        )
        if not document:
            raise DocumentNotFoundException()

        document_path = Path(document.document_path)
        if not document_path.is_file():
            raise DocumentNotFoundException()

        return DocumentContentDto(
            document_path=document_path,
            document_name=document.name,
        )

    async def get_initial_state(self, project_id: UUID, document_id: UUID, user_id: UUID) -> bytes:
        user = await self._user_repository.get_by_id(user_id=user_id)
        if not user:
            raise UserNotFound()

        project = await self._project_repository.get_by_id(project_id=project_id, user_id=user_id)
        if not project:
            raise ProjectNotFoundException()

        document = await self._document_repository.get_by_document_id_with_collaboration(
            project_id=project_id,
            document_id=document_id
        )
        if not document:
            raise DocumentNotFoundException()

        initial_state_path = Path(document.collaboration.initial_update_path)
        if not initial_state_path.is_file():
            raise DocumentNotFoundException()

        return initial_state_path.read_bytes()
