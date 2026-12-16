from typing import Annotated
from fastapi import APIRouter, Depends
from fastapi.params import Query
from fastapi.security import HTTPAuthorizationCredentials

from api.schemas.project_schemas import (
    CreateProjectRequest, ProjectTitlesAndIdsResponse, ProjectTitleAndIdResponse, ProjectFiltersResponse, ProjectFilter,
    ProjectInviteRequest,
)
from api.schemas.default_schema import DefaultResponse
from configuration import settings
from core.dependencies import get_jwt_codec
from core.enums.jwt_type import TokenType
from core.enums.project_scope import ProjectFilterEnum
from core.utils.jwt_util import JwtCodec
from core.services.project_service import ProjectService
from core.dependencies import get_project_service

router = APIRouter(
    prefix="/projects",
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


@router.get("", response_model=ProjectTitlesAndIdsResponse)
async def get_projects(
        filter: Annotated[ProjectFilterEnum, Query()] = ProjectFilterEnum.ALL,
        page: Annotated[int, Query(ge=1, description="Номер страницы")] = 1,
        size: Annotated[int, Query(ge=1, le=100, description="Количество элементов на странице")] = 20,
        project_service: ProjectService = Depends(get_project_service),
        credentials: HTTPAuthorizationCredentials = Depends(settings.http_bearer),
        jwt_codec: JwtCodec = Depends(get_jwt_codec)
) -> ProjectTitlesAndIdsResponse:
    access_token = jwt_codec.decode(credentials.credentials, expected_type=TokenType.ACCESS)
    result = await project_service.get_projects(user_id=access_token.sub, filter=filter, page=page, size=size)

    return ProjectTitlesAndIdsResponse(
        projects=[
            ProjectTitleAndIdResponse(
                project_title=project.title,
                project_id=project.id
            )
            for project in result.projects
        ],
        total=result.total,
        page=result.page,
        size=result.size,
        pages=result.pages,
        has_next=result.has_next,
        has_previous=result.has_previous,
    )


@router.get("/filters")
async def get_project_filters(
        project_service: ProjectService = Depends(get_project_service)
):
    result = await project_service.get_project_filters()

    return ProjectFiltersResponse(
        filters=[
            ProjectFilter(filter_name=project_filter.filter_name, filter_enum_value=project_filter.filter_enum)
            for project_filter in result
        ]
    )


@router.post("/invite", response_model=DefaultResponse)
async def invite_into_project(
        payload: ProjectInviteRequest,
        project_service: ProjectService = Depends(get_project_service),
        credentials: HTTPAuthorizationCredentials = Depends(settings.http_bearer),
        jwt_codec: JwtCodec = Depends(get_jwt_codec)
) -> DefaultResponse:
    access_token = jwt_codec.decode(credentials.credentials, expected_type=TokenType.ACCESS)
    result = await project_service.invite_into_project(
        user_id=access_token.sub,
        project_id=payload.project_id,
        invited_employee_email=payload.invited_employee_email
    )

    return DefaultResponse(message=result.message)
