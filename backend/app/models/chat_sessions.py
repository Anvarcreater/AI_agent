"""
Chat session model.
"""
from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


class ChatSession(Base):
    """Chat session model."""
    
    __tablename__ = "chat_sessions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False, default="New Chat")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    model_provider = Column(String, nullable=False, default="openai")
    model_name = Column(String, nullable=False, default="gpt-4o")
    
    # Relationships
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="session", cascade="all, delete-orphan")
    
    # Internal UI context
    ui_description = Column(String, nullable=True)
    ui_summary = Column(String, nullable=True)
    coverage_summary = Column(String, nullable=True)
    
    def __repr__(self):
        return f"<ChatSession(id={self.id}, title={self.title})>"
