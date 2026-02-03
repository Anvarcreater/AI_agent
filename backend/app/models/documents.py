"""
Document model for RAG.
"""
from sqlalchemy import Column, String, DateTime, Integer, Enum
from datetime import datetime
import uuid
import enum
from app.database import Base


class EmbeddingStatus(str, enum.Enum):
    """Embedding status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(Base):
    """Document model for uploaded files."""
    
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    chunk_count = Column(Integer, default=0)
    embedding_status = Column(Enum(EmbeddingStatus), default=EmbeddingStatus.PENDING, nullable=False)
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename={self.filename}, status={self.embedding_status})>"
