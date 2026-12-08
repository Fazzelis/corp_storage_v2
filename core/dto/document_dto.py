from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

@dataclass
class DocumentDto:
    document_id: UUID
    document_name: str
    created_at: datetime
    # created_by: str

@dataclass
class DocumentsDto:
    documents: list[DocumentDto]
    total: int
    page: int
    size: int
    pages: int
    has_next: bool
    has_previous: bool
