"""
Document-related Pydantic schemas.
"""
from pydantic import BaseModel
from datetime import datetime
from app.models.documents import EmbeddingStatus


class DocumentUpload(BaseModel):
    """Schema for document upload."""
    filename: str
    file_type: str


class DocumentResponse(BaseModel):
    """Schema for document response."""
    id: str
    filename: str
    file_path: str
    file_type: str
    uploaded_at: datetime
    chunk_count: int
    embedding_status: EmbeddingStatus
    
    class Config:
        from_attributes = True
