"""
Vector store using ChromaDB.
"""
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from app.config import settings as app_settings


class VectorStore:
    """Vector store for document embeddings using ChromaDB."""
    
    def __init__(self, collection_name: str = "documents"):
        """
        Initialize vector store.
        
        Args:
            collection_name: Name of the collection
        """
        self.client = chromadb.PersistentClient(
            path=app_settings.chroma_db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict],
        ids: List[str]
    ):
        """
        Add documents to the vector store.
        
        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: List of unique IDs
        """
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filter_metadata: Optional metadata filter
            
        Returns:
            Search results with documents, distances, and metadata
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_metadata
        )
        
        return {
            "documents": results["documents"][0],
            "distances": results["distances"][0],
            "metadatas": results["metadatas"][0],
            "ids": results["ids"][0]
        }
    
    def delete_by_document_id(self, document_id: str):
        """
        Delete all chunks for a document.
        
        Args:
            document_id: Document ID to delete
        """
        self.collection.delete(
            where={"document_id": document_id}
        )
    
    def get_collection_stats(self) -> Dict:
        """
        Get collection statistics.
        
        Returns:
            Dictionary with collection stats
        """
        return {
            "count": self.collection.count(),
            "name": self.collection.name
        }
