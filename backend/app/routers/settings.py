"""
Settings router for API key management.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.settings import APIKeyCreate, APIKeyResponse
from app.models.api_keys import APIKey
from app.services.encryption import encryption_service
from app.ai_adapters.factory import AIAdapterFactory
from sqlalchemy import select

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.post("/api-keys", response_model=APIKeyResponse)
async def save_api_key(
    key_data: APIKeyCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Save or update an API key.
    
    Args:
        key_data: API key data
        db: Database session
        
    Returns:
        API key record (without exposing the key)
    """
    # Validate provider
    if key_data.provider not in AIAdapterFactory.get_supported_providers():
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported provider. Supported: {AIAdapterFactory.get_supported_providers()}"
        )
    
    # Encrypt the key
    encrypted_key = encryption_service.encrypt(key_data.api_key)
    
    # Check if key already exists
    result = await db.execute(
        select(APIKey).where(APIKey.provider == key_data.provider)
    )
    existing_key = result.scalar_one_or_none()
    
    if existing_key:
        # Update existing key
        existing_key.encrypted_key = encrypted_key
        existing_key.is_active = True
        await db.commit()
        await db.refresh(existing_key)
        return existing_key
    else:
        # Create new key
        new_key = APIKey(
            provider=key_data.provider,
            encrypted_key=encrypted_key,
            is_active=True
        )
        db.add(new_key)
        await db.commit()
        await db.refresh(new_key)
        return new_key


@router.get("/api-keys", response_model=List[APIKeyResponse])
async def list_api_keys(db: AsyncSession = Depends(get_db)):
    """List all configured API keys (without exposing the keys)."""
    result = await db.execute(select(APIKey))
    keys = result.scalars().all()
    return keys


@router.delete("/api-keys/{provider}")
async def delete_api_key(
    provider: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete an API key."""
    result = await db.execute(
        select(APIKey).where(APIKey.provider == provider)
    )
    key = result.scalar_one_or_none()
    
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    await db.delete(key)
    await db.commit()
    return {"message": "API key deleted successfully"}


@router.post("/api-keys/{provider}/validate")
async def validate_api_key(
    provider: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Validate an API key by making a test request.
    
    Args:
        provider: Provider name
        db: Database session
        
    Returns:
        Validation result
    """
    result = await db.execute(
        select(APIKey).where(APIKey.provider == provider, APIKey.is_active == True)
    )
    key_record = result.scalar_one_or_none()
    
    if not key_record:
        raise HTTPException(status_code=404, detail="API key not found")
    
    # Decrypt key
    api_key = encryption_service.decrypt(key_record.encrypted_key)
    
    # Create adapter and validate
    try:
        adapter = AIAdapterFactory.create_adapter(provider, api_key)
        is_valid = await adapter.validate_api_key()
        
        return {
            "provider": provider,
            "valid": is_valid,
            "message": "API key is valid" if is_valid else "API key is invalid"
        }
    except Exception as e:
        return {
            "provider": provider,
            "valid": False,
            "message": f"Validation error: {str(e)}"
        }
