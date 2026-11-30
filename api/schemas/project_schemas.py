from uuid import UUID
from pydantic import BaseModel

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
