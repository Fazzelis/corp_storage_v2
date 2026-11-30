from uuid import UUID
from pydantic import BaseModel

class ProjectTitleAndId(BaseModel):
    title: str
    id: UUID

class ProjectTitlesAndIds(BaseModel):
    projects: list[ProjectTitleAndId]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_previous: bool

class ProjectFilterDto(BaseModel):
    filter_name: str
    filter_enum: str
