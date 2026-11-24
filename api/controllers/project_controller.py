from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials

from api.schemas.project_schemas import (
    CreateProjectRequest,
)
from api.schemas.default_schema import DefaultResponse
from configuration import settings
from core.dependencies import get_jwt_codec
from core.enums.jwt_type import TokenType
from core.utils.jwt_util import JwtCodec
from core.services.project_service import ProjectService
from core.dependencies import get_project_service

router = APIRouter(
    prefix="/project",
    tags=["Project"]
)

@router.post("", response_model=DefaultResponse)
async def create_project(
        payload: CreateProjectRequest,
        project_service: ProjectService = Depends(get_project_service),
        credentials: HTTPAuthorizationCredentials = Depends(settings.http_bearer),
        jwt_codec: JwtCodec = Depends(get_jwt_codec)
) -> DefaultResponse:
    access_token = jwt_codec.decode(credentials.credentials, expected_type=TokenType.ACCESS)
    result = await project_service.create_project(project_title=payload.project_title, user_id=access_token.sub)
    return DefaultResponse(message=result.message)
