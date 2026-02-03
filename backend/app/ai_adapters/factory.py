"""
Factory for creating AI adapters.
"""
from typing import Optional
from app.ai_adapters.base import BaseAIAdapter
from app.ai_adapters.openai_adapter import OpenAIAdapter
from app.ai_adapters.claude_adapter import ClaudeAdapter
from app.ai_adapters.gemini_adapter import GeminiAdapter
from app.ai_adapters.groq_adapter import GroqAdapter


class AIAdapterFactory:
    """Factory for creating AI model adapters."""
    
    @staticmethod
    def create_adapter(
        provider: str,
        api_key: str,
        model_name: Optional[str] = None
    ) -> BaseAIAdapter:
        """
        Create an AI adapter based on provider.
        
        Args:
            provider: Provider name (openai, claude, gemini)
            api_key: API key for the provider
            model_name: Optional model name override
            
        Returns:
            AI adapter instance
            
        Raises:
            ValueError: If provider is not supported
        """
        provider = provider.lower()
        
        if provider == "openai":
            model = model_name or "gpt-4o"
            return OpenAIAdapter(api_key, model)
        elif provider in ["claude", "anthropic"]:
            model = model_name or "claude-3-5-sonnet-20241022"
            return ClaudeAdapter(api_key, model)
        elif provider in ["gemini", "google"]:
            model = model_name or "gemini-pro"
            return GeminiAdapter(api_key, model)
        elif provider == "groq":
            model = model_name or "openai/gpt-oss-120b"
            return GroqAdapter(api_key, model)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    @staticmethod
    def get_supported_providers() -> list:
        """Get list of supported providers."""
        return ["openai", "claude", "anthropic", "gemini", "google", "groq"]
