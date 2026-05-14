from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class DocumentChunkResponse(BaseModel):
    id: int
    chunk_index: int
    content: str
    metadata: Optional[str] = None
    similarity_score: Optional[float] = None

    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    filename: str
    file_type: str


class DocumentResponse(DocumentBase):
    id: int
    knowledge_base_id: int
    file_size: int
    is_processed: bool
    processing_error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentDetailResponse(DocumentResponse):
    chunks: List[DocumentChunkResponse] = []


class KnowledgeBaseBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    is_public: bool = False


class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass


class KnowledgeBaseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    is_public: Optional[bool] = None


class KnowledgeBaseResponse(KnowledgeBaseBase):
    id: int
    creator_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class KnowledgeBaseDetailResponse(KnowledgeBaseResponse):
    documents: List[DocumentResponse] = []


class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    file_size: int
    is_processing: bool
    message: str
