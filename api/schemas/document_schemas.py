from pydantic import BaseModel, Field

class CreateDocumentRequest(BaseModel):
    document_name: str = Field(min_length=1, max_length=100, description="Название документа")
