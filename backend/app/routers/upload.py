"""
Upload router for document uploads and RAG processing.
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_db
from app.schemas.document import DocumentResponse
from app.services.upload_service import UploadService
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore
from app.models.documents import Document
from app.config import settings
from sqlalchemy import select
import logging

# Setup logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/upload", tags=["upload"])


async def get_embedding_service(db: AsyncSession = Depends(get_db)) -> Optional[EmbeddingService]:
    """Dependency to get embedding service."""
    from app.models.api_keys import APIKey
    from app.services.encryption import encryption_service
    
    result = await db.execute(
        select(APIKey).where(APIKey.provider == "openai", APIKey.is_active == True)
    )
    api_key_record = result.scalar_one_or_none()
    
    if not api_key_record:
        # Return None instead of raising 400 to allow upload without embeddings
        return None
    
    api_key = encryption_service.decrypt(api_key_record.encrypted_key)
    return EmbeddingService(api_key)


@router.post("/document", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    embedding_service: Optional[EmbeddingService] = Depends(get_embedding_service)
):
    """
    Upload a document for RAG processing.
    
    Args:
        file: Uploaded file
        background_tasks: Background tasks for async processing
        db: Database session
        embedding_service: Embedding service
        
    Returns:
        Document record
    """
    # Validate file size
    content = await file.read()
    if len(content) > settings.max_upload_size:
        raise HTTPException(status_code=400, detail="File too large")
    
    # Validate file type
    allowed_extensions = ['.pdf', '.docx', '.txt', '.md', '.xlsx', '.csv', '.json']
    file_ext = file.filename.split('.')[-1].lower()
    if f'.{file_ext}' not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Save file
    filepath = UploadService.save_upload(content, file.filename)
    
    # Create document record
    document = await UploadService.create_document_record(
        db,
        filename=file.filename,
        file_path=filepath,
        file_type=file_ext
    )
    
    # Process in background if embedding service is available
    if embedding_service:
        vector_store = VectorStore()
        background_tasks.add_task(
            UploadService.process_document_for_rag,
            db,
            document.id,
            embedding_service,
            vector_store
        )
    else:
        logger.warning(f"Skipping RAG processing for {file.filename} as OpenAI key is not configured")
    
    return document


@router.get("/documents", response_model=List[DocumentResponse])
async def list_documents(db: AsyncSession = Depends(get_db)):
    """List all uploaded documents."""
    result = await db.execute(select(Document))
    documents = result.scalars().all()
    return documents


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get document details."""
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete a document and its embeddings."""
    vector_store = VectorStore()
    deleted = await UploadService.delete_document(db, document_id, vector_store)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document deleted successfully"}


@router.get("/documents/{document_id}/status")
async def get_document_status(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get document processing status."""
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "document_id": document.id,
        "filename": document.filename,
        "status": document.embedding_status,
        "chunk_count": document.chunk_count
    }
