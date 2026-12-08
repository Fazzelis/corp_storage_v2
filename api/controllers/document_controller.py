from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Path, Depends
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.params import Query

from api.schemas.document_schemas import CreateDocumentRequest, DocumentsResponse, DocumentShortInfo
from configuration import settings
from core.dependencies import get_jwt_codec
from core.enums.jwt_type import TokenType
from core.services.document_service import DocumentService
from core.utils.jwt_util import JwtCodec
from core.dependencies import get_document_service
from api.schemas.default_schema import DefaultResponse

router = APIRouter(
    prefix="/projects/{project_id}/document",
    tags=["Document"]
)

@router.post("", response_model=DefaultResponse)
async def create_document(
        project_id: Annotated[UUID, Path(description="ID проекта")],
        payload: CreateDocumentRequest,
        document_service: DocumentService = Depends(get_document_service),
        credentials: HTTPAuthorizationCredentials = Depends(settings.http_bearer),
        jwt_codec: JwtCodec = Depends(get_jwt_codec)
) -> DefaultResponse:
    access_token = jwt_codec.decode(credentials.credentials, expected_type=TokenType.ACCESS)
    result = await document_service.create_document(
        project_id=project_id,
        document_name=payload.document_name,
        user_id=access_token.sub
    )

    return DefaultResponse(
        message=result.message
    )

@router.get("", response_model=DocumentsResponse)
async def get_documents(
        project_id: UUID,
        page: Annotated[int, Query(ge=1, description="Номер страницы")] = 1,
        size: Annotated[int, Query(ge=1, le=100, description="Количество элементов на странице")] = 20,
        document_service: DocumentService = Depends(get_document_service),
        credentials: HTTPAuthorizationCredentials = Depends(settings.http_bearer),
        jwt_codec: JwtCodec = Depends(get_jwt_codec)
) -> DocumentsResponse:
    access_token = jwt_codec.decode(credentials.credentials, expected_type=TokenType.ACCESS)
    result = await document_service.get_documents(user_id=access_token.sub, page=page, size=size, project_id=project_id)

    return DocumentsResponse(
        documents=[
            DocumentShortInfo(
                document_id=document.document_id,
                document_name=document.document_name,
                created_at=document.created_at
            )
            for document in result.documents
        ],
        total=result.total,
        page=result.page,
        size=result.size,
        pages=result.pages,
        has_next=result.has_next,
        has_previous=result.has_previous,
    )
