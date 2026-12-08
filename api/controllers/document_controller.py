from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Path, Depends
from fastapi.security import HTTPAuthorizationCredentials

from api.schemas.document_schemas import CreateDocumentRequest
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
