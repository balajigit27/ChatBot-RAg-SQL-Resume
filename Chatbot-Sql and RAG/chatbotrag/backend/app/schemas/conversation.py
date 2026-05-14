from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Any


class ConversationMessageBase(BaseModel):
    role: str = Field(..., description="Role: user, assistant, or system")
    content: str = Field(..., min_length=1)
    metadata: Optional[dict] = None


class ConversationMessageCreate(ConversationMessageBase):
    pass


class ConversationMessageResponse(ConversationMessageBase):
    id: int
    conversation_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class ConversationCreate(ConversationBase):
    pass


class ConversationUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class ConversationResponse(ConversationBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationDetailResponse(ConversationResponse):
    messages: List[ConversationMessageResponse] = []


class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str = Field(..., min_length=1, max_length=10000)
    knowledge_base_id: Optional[int] = None
    use_rag: bool = True
    use_sql: bool = False
    include_sources: bool = True


class ChatResponse(BaseModel):
    conversation_id: int
    message_id: int
    response: str
    sources: Optional[List[dict]] = None
    execution_time: float
    tokens_used: Optional[dict] = None

    class Config:
        from_attributes = True
