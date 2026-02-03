"""
API Key model for secure storage.
"""
from sqlalchemy import Column, String, DateTime, Boolean
from datetime import datetime
import uuid
from app.database import Base


class APIKey(Base):
    """API Key model for storing encrypted API keys."""
    
    __tablename__ = "api_keys"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    provider = Column(String, nullable=False, unique=True)  # openai, anthropic, google
    encrypted_key = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    def __repr__(self):
        return f"<APIKey(id={self.id}, provider={self.provider}, active={self.is_active})>"
