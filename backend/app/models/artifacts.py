"""
Artifact model for generated test artifacts.
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum
from app.database import Base


class ArtifactType(str, enum.Enum):
    """Artifact type enumeration."""
    TEST_CASE = "test_case"
    AUTOMATION_SCRIPT = "automation_script"
    BUG_REPORT = "bug_report"
    TEST_DATA = "test_data"
    REPORT = "report"


class Artifact(Base):
    """Artifact model for generated content."""
    
    __tablename__ = "artifacts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    artifact_type = Column(Enum(ArtifactType), nullable=False)
    content = Column(Text, nullable=False)
    format = Column(String, nullable=False, default="text")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    session = relationship("ChatSession", back_populates="artifacts")
    
    def __repr__(self):
        return f"<Artifact(id={self.id}, type={self.artifact_type}, session_id={self.session_id})>"
