"""
API client for backend communication.
"""
import requests
from typing import List, Dict, Optional, Iterator
import json


class APIClient:
    """Client for communicating with the FastAPI backend."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize API client.
        
        Args:
            base_url: Base URL of the backend API
        """
        self.base_url = base_url
        self.session = requests.Session()
    
    # Chat endpoints
    def create_session(self, title: str = "New Chat", provider: str = "openai", model: str = "gpt-4o") -> Dict:
        """Create a new chat session."""
        response = self.session.post(
            f"{self.base_url}/api/chat/sessions",
            json={"title": title, "model_provider": provider, "model_name": model}
        )
        response.raise_for_status()
        return response.json()
    
    def list_sessions(self, limit: int = 50) -> List[Dict]:
        """List all chat sessions."""
        response = self.session.get(
            f"{self.base_url}/api/chat/sessions",
            params={"limit": limit}
        )
        response.raise_for_status()
        return response.json()
    
    def get_session(self, session_id: str) -> Dict:
        """Get a specific session."""
        response = self.session.get(f"{self.base_url}/api/chat/sessions/{session_id}")
        response.raise_for_status()
        return response.json()
    
    def delete_session(self, session_id: str) -> Dict:
        """Delete a session."""
        response = self.session.delete(f"{self.base_url}/api/chat/sessions/{session_id}")
        response.raise_for_status()
        return response.json()
    
    def get_messages(self, session_id: str) -> List[Dict]:
        """Get messages for a session."""
        response = self.session.get(f"{self.base_url}/api/chat/sessions/{session_id}/messages")
        response.raise_for_status()
        return response.json()
    
    def send_message(
        self,
        session_id: str,
        message: str,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        use_rag: bool = True,
        stream: bool = True,
        images: Optional[List[str]] = None,
        url: Optional[str] = None
    ) -> Iterator[str]:
        """
        Send a message and stream the response.
        
        Yields:
            Response chunks
        """
        payload = {
            "session_id": session_id,
            "message": message,
            "model_provider": provider,
            "model_name": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "use_rag": use_rag,
            "stream": stream,
            "images": images,
            "url": url
        }
        
        response = self.session.post(
            f"{self.base_url}/api/chat/message",
            json=payload,
            stream=True
        )
        response.raise_for_status()
        
        for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
            if chunk:
                yield chunk
    
    def delete_message(self, message_id: str) -> Dict:
        """Delete a message."""
        response = self.session.delete(f"{self.base_url}/api/chat/messages/{message_id}")
        response.raise_for_status()
        return response.json()
    
    def rename_session(self, session_id: str, title: str) -> Dict:
        """Rename a session."""
        response = self.session.patch(
            f"{self.base_url}/api/chat/sessions/{session_id}",
            json={"title": title}
        )
        response.raise_for_status()
        return response.json()
    
    # Settings endpoints
    def save_api_key(self, provider: str, api_key: str) -> Dict:
        """Save an API key."""
        response = self.session.post(
            f"{self.base_url}/api/settings/api-keys",
            json={"provider": provider, "api_key": api_key}
        )
        response.raise_for_status()
        return response.json()
    
    def list_api_keys(self) -> List[Dict]:
        """List configured API keys."""
        response = self.session.get(f"{self.base_url}/api/settings/api-keys")
        response.raise_for_status()
        return response.json()
    
    def delete_api_key(self, provider: str) -> Dict:
        """Delete an API key."""
        response = self.session.delete(f"{self.base_url}/api/settings/api-keys/{provider}")
        response.raise_for_status()
        return response.json()
    
    def validate_api_key(self, provider: str) -> Dict:
        """Validate an API key."""
        response = self.session.post(f"{self.base_url}/api/settings/api-keys/{provider}/validate")
        response.raise_for_status()
        return response.json()
    
    # Upload endpoints
    def upload_document(self, file_path: str) -> Dict:
        """Upload a document."""
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = self.session.post(
                f"{self.base_url}/api/upload/document",
                files=files
            )
        response.raise_for_status()
        return response.json()
    
    def list_documents(self) -> List[Dict]:
        """List uploaded documents."""
        response = self.session.get(f"{self.base_url}/api/upload/documents")
        response.raise_for_status()
        return response.json()
    
    def delete_document(self, document_id: str) -> Dict:
        """Delete a document."""
        response = self.session.delete(f"{self.base_url}/api/upload/documents/{document_id}")
        response.raise_for_status()
        return response.json()
    
    def get_document_status(self, document_id: str) -> Dict:
        """Get document processing status."""
        response = self.session.get(f"{self.base_url}/api/upload/documents/{document_id}/status")
        response.raise_for_status()
        return response.json()
    
    # Export endpoints
    def generate_export(self, data: List[Dict], format: str = "excel", export_type: str = "test_cases") -> Dict:
        """
        Generate export file.
        
        Returns:
            Response dict with download_url
        """
        response = self.session.post(
            f"{self.base_url}/api/export/generate",
            json={"data": data, "format": format, "export_type": export_type}
        )
        response.raise_for_status()
        return response.json()
