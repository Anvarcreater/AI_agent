"""
Settings-related Pydantic schemas.
"""
from pydantic import BaseModel
from datetime import datetime


class APIKeyCreate(BaseModel):
    """Schema for creating/updating an API key."""
    provider: str
    api_key: str


class APIKeyResponse(BaseModel):
    """Schema for API key response (without exposing the key)."""
    id: str
    provider: str
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True
