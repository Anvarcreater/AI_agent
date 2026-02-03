"""
Artifact-related Pydantic schemas.
"""
from pydantic import BaseModel
from datetime import datetime
from app.models.artifacts import ArtifactType


class ArtifactCreate(BaseModel):
    """Schema for creating an artifact."""
    session_id: str
    artifact_type: ArtifactType
    content: str
    format: str = "text"


class ArtifactResponse(BaseModel):
    """Schema for artifact response."""
    id: str
    session_id: str
    artifact_type: ArtifactType
    content: str
    format: str
    created_at: datetime
    
    class Config:
        from_attributes = True
