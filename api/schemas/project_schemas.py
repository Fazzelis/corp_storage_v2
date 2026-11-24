from pydantic import BaseModel

class CreateProjectRequest(BaseModel):
    project_title: str
