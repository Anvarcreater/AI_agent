"""
RAG retriever for context augmentation.
"""
from typing import List, Dict, Optional
from app.rag.vector_store import VectorStore
from app.rag.embeddings import EmbeddingService


class RAGRetriever:
    """Retriever for RAG context."""
    
    def __init__(self, embedding_service: EmbeddingService, vector_store: VectorStore):
        """
        Initialize retriever.
        
        Args:
            embedding_service: Embedding service instance
            vector_store: Vector store instance
        """
        self.embedding_service = embedding_service
        self.vector_store = vector_store
    
    async def retrieve_context(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: Query text
            top_k: Number of results to retrieve
            filter_metadata: Optional metadata filter
            
        Returns:
            List of context dictionaries with text and metadata
        """
        # Generate query embedding
        query_embedding = await self.embedding_service.generate_embedding(query)
        
        # Search vector store
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            filter_metadata=filter_metadata
        )
        
        # Format results
        contexts = []
        for i in range(len(results["documents"])):
            contexts.append({
                "text": results["documents"][i],
                "metadata": results["metadatas"][i],
                "distance": results["distances"][i],
                "id": results["ids"][i]
            })
        
        return contexts
    
    def format_context_for_prompt(self, contexts: List[Dict]) -> str:
        """
        Format retrieved contexts for inclusion in prompt.
        
        Args:
            contexts: List of context dictionaries
            
        Returns:
            Formatted context string
        """
        if not contexts:
            return ""
        
        formatted = "### Relevant Context:\n\n"
        for i, ctx in enumerate(contexts, 1):
            source = ctx["metadata"].get("filename", "Unknown")
            formatted += f"**Source {i}** ({source}):\n{ctx['text']}\n\n"
        
        return formatted
