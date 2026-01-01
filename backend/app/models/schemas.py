from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


# Document schemas
class DocumentUpload(BaseModel):
    filename: str
    status: str = "processing"


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    status: str
    page_count: Optional[int] = None
    chunk_count: Optional[int] = None
    created_at: datetime
    processed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int


# Source reference for citations
class SourceReference(BaseModel):
    document_name: str
    page_number: Optional[int] = None
    content_snippet: str = Field(..., max_length=500)
    relevance_score: float


# Chat schemas
class ChatMessage(BaseModel):
    role: MessageRole
    content: str
    sources: Optional[List[SourceReference]] = None
    created_at: Optional[datetime] = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None


class ChatResponse(BaseModel):
    message: str
    sources: List[SourceReference]
    conversation_id: int
    model_used: str


# Conversation schemas
class ConversationCreate(BaseModel):
    title: Optional[str] = None


class ConversationResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class ConversationDetailResponse(BaseModel):
    id: int
    title: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Health check
class HealthResponse(BaseModel):
    status: str
    database: str
    vector_store: str
    documents_count: int
