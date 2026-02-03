"""
Base adapter class for AI models.
"""
from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional, Dict, Any, List


class BaseAIAdapter(ABC):
    """Abstract base class for AI model adapters."""
    
    def __init__(self, api_key: str, model_name: str):
        """
        Initialize the adapter.
        
        Args:
            api_key: API key for the model provider
            model_name: Name of the model to use
        """
        self.api_key = api_key
        self.model_name = model_name
    
    @abstractmethod
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = True,
        images: Optional[List[str]] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """
        Generate a response from the AI model.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            **kwargs: Additional model-specific parameters
            
        Yields:
            Response chunks if streaming, else full response
        """
        pass
    
    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in a text string.
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Number of tokens
        """
        pass
    
    @abstractmethod
    async def validate_api_key(self) -> bool:
        """
        Validate the API key.
        
        Returns:
            True if valid, False otherwise
        """
        pass
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get model information.
        
        Returns:
            Dictionary with model metadata
        """
        return {
            "provider": self.__class__.__name__.replace("Adapter", "").lower(),
            "model_name": self.model_name
        }
