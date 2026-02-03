"""
Chat-related Pydantic schemas.
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import List, Optional
from app.models.messages import MessageRole


class MessageCreate(BaseModel):
    """Schema for creating a message."""
    role: MessageRole
    content: str


class MessageResponse(BaseModel):
    """Schema for message response."""
    id: str
    session_id: str
    role: MessageRole
    content: str
    timestamp: datetime
    token_count: int
    
    model_config = ConfigDict(from_attributes=True)


class ChatSessionCreate(BaseModel):
    """Schema for creating a chat session."""
    title: Optional[str] = "New Chat"
    model_provider: str = "openai"
    model_name: str = "gpt-4o"
    
    model_config = ConfigDict(protected_namespaces=())


class ChatSessionResponse(BaseModel):
    """Schema for chat session response."""
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    model_provider: str
    model_name: str
    
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())


class ChatRequest(BaseModel):
    """Schema for chat request."""
    session_id: str
    message: str
    model_provider: Optional[str] = None
    model_name: Optional[str] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2000
    use_rag: Optional[bool] = True
    stream: Optional[bool] = True
    images: Optional[List[str]] = Field(default=None, description="List of base64 encoded images")
    url: Optional[str] = Field(default=None, description="URL for web page analysis")
    
    model_config = ConfigDict(protected_namespaces=())


class SessionRename(BaseModel):
    """Schema for renaming a session."""
    title: str


class ChatResponse(BaseModel):
    """Schema for chat response."""
    message_id: str
    content: str
    token_count: int
    sources: Optional[List[dict]] = None

