from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

class CreateDocumentRequest(BaseModel):
    document_name: str = Field(min_length=1, max_length=100, description="Название документа")

class DocumentShortInfo(BaseModel):
    document_id: UUID
    document_name: str
    created_at: datetime
    created_by: str

class DocumentsResponse(BaseModel):
    documents: list[DocumentShortInfo]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_previous: bool

class DocumentOpenResponse(BaseModel):
    document_id: UUID
    document_name: str
    room_id: str
