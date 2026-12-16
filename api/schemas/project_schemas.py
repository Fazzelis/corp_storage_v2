from uuid import UUID
from pydantic import BaseModel, EmailStr


class CreateProjectRequest(BaseModel):
    project_title: str


class ProjectTitleAndIdResponse(BaseModel):
    project_title: str
    project_id: UUID

class ProjectTitlesAndIdsResponse(BaseModel):
    projects: list[ProjectTitleAndIdResponse]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_previous: bool

class ProjectFilter(BaseModel):
    filter_name: str
    filter_enum_value: str

class ProjectFiltersResponse(BaseModel):
    filters: list[ProjectFilter]

class ProjectInviteRequest(BaseModel):
    invited_employee_email: EmailStr
    project_id: UUID
