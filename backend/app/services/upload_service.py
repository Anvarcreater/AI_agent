"""
Upload service for handling file uploads.
"""
import os
import uuid
from typing import Optional
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.documents import Document, EmbeddingStatus
from app.config import settings
from app.rag.document_processor import DocumentProcessor
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore


class UploadService:
    """Service for handling file uploads and RAG processing."""
    
    @staticmethod
    def save_upload(file_content: bytes, filename: str) -> str:
        """
        Save uploaded file to disk.
        
        Args:
            file_content: File content bytes
            filename: Original filename
            
        Returns:
            Path to saved file
        """
        # Generate unique filename
        file_ext = Path(filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        filepath = os.path.join(settings.upload_dir, unique_filename)
        
        with open(filepath, 'wb') as f:
            f.write(file_content)
        
        return filepath
    
    @staticmethod
    async def create_document_record(
        db: AsyncSession,
        filename: str,
        file_path: str,
        file_type: str
    ) -> Document:
        """
        Create document record in database.
        
        Args:
            db: Database session
            filename: Original filename
            file_path: Path to saved file
            file_type: File type/extension
            
        Returns:
            Created document record
        """
        document = Document(
            filename=filename,
            file_path=file_path,
            file_type=file_type,
            embedding_status=EmbeddingStatus.PENDING
        )
        db.add(document)
        await db.commit()
        await db.refresh(document)
        return document
    
    @staticmethod
    async def process_document_for_rag(
        db: AsyncSession,
        document_id: str,
        embedding_service: EmbeddingService,
        vector_store: VectorStore
    ):
        """
        Process document for RAG (extract, chunk, embed, store).
        
        Args:
            db: Database session
            document_id: Document ID
            embedding_service: Embedding service instance
            vector_store: Vector store instance
        """
        from sqlalchemy import select
        
        # Get document
        result = await db.execute(
            select(Document).where(Document.id == document_id)
        )
        document = result.scalar_one_or_none()
        
        if not document:
            return
        
        try:
            # Update status to processing
            document.embedding_status = EmbeddingStatus.PROCESSING
            await db.commit()
            
            # Extract text
            text = DocumentProcessor.extract_text(document.file_path)
            
            # Chunk text
            chunks = DocumentProcessor.semantic_chunk(text, max_chunk_size=settings.chunk_size)
            
            # Generate embeddings
            chunk_texts = [chunk["text"] for chunk in chunks]
            embeddings = await embedding_service.generate_embeddings_batch(chunk_texts)
            
            # Prepare metadata
            metadatas = [
                {
                    "document_id": document.id,
                    "filename": document.filename,
                    "chunk_index": chunk["chunk_index"]
                }
                for chunk in chunks
            ]
            
            # Generate IDs
            ids = [f"{document.id}_chunk_{i}" for i in range(len(chunks))]
            
            # Store in vector database
            vector_store.add_documents(
                documents=chunk_texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            # Update document record
            document.chunk_count = len(chunks)
            document.embedding_status = EmbeddingStatus.COMPLETED
            await db.commit()
            
        except Exception as e:
            print(f"Error processing document: {e}")
            document.embedding_status = EmbeddingStatus.FAILED
            await db.commit()
    
    @staticmethod
    async def process_content_for_rag(
        db: AsyncSession,
        content: str,
        filename: str,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
        metadata: Optional[dict] = None
    ) -> Document:
        """
        Process raw text content (e.g. from URL) for RAG.
        Creates a virtual document record and indexes it.
        """
        # Create virtual document record
        document = Document(
            filename=filename,
            file_path="URL_CONTENT", # Indicates no physical file
            file_type="web",
            embedding_status=EmbeddingStatus.PROCESSING
        )
        db.add(document)
        await db.commit()
        await db.refresh(document)
        
        try:
            # Chunk text
            chunks = DocumentProcessor.chunk_text(content, chunk_size=settings.chunk_size)
            
            # Generate embeddings
            chunk_texts = [chunk["text"] for chunk in chunks]
            embeddings = await embedding_service.generate_embeddings_batch(chunk_texts)
            
            # Prepare metadata
            base_metadata = {
                "document_id": document.id,
                "filename": filename,
            }
            if metadata:
                base_metadata.update(metadata)
                
            metadatas = [
                {**base_metadata, "chunk_index": chunk["chunk_index"]}
                for chunk in chunks
            ]
            
            # Generate IDs
            ids = [f"{document.id}_chunk_{i}" for i in range(len(chunks))]
            
            # Store in vector database
            vector_store.add_documents(
                documents=chunk_texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            # Update document record
            document.chunk_count = len(chunks)
            document.embedding_status = EmbeddingStatus.COMPLETED
            await db.commit()
            
            return document
            
        except Exception as e:
            print(f"Error processing content: {e}")
            document.embedding_status = EmbeddingStatus.FAILED
            await db.commit()
            return document
    
    @staticmethod
    async def delete_document(
        db: AsyncSession,
        document_id: str,
        vector_store: VectorStore
    ) -> bool:
        """
        Delete document and its embeddings.
        
        Args:
            db: Database session
            document_id: Document ID
            vector_store: Vector store instance
            
        Returns:
            True if deleted, False otherwise
        """
        from sqlalchemy import select
        
        result = await db.execute(
            select(Document).where(Document.id == document_id)
        )
        document = result.scalar_one_or_none()
        
        if document:
            # Delete file
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
            
            # Delete from vector store
            try:
                vector_store.delete_by_document_id(document_id)
            except:
                pass
            
            # Delete record
            await db.delete(document)
            await db.commit()
            return True
        
        return False
