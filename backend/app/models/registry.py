"""
Model Registry handling supported models and their capabilities.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class ModelCapabilities:
    """Capabilities of an AI model."""
    supports_vision: bool
    supports_streaming: bool = True
    context_window: int = 128000

class ModelRegistry:
    """Registry of supported AI models."""
    
    # Provider: { ModelName: Capabilities }
    _MODELS: Dict[str, Dict[str, ModelCapabilities]] = {
        "openai": {
            "gpt-4o": ModelCapabilities(supports_vision=True),
            "gpt-4o-mini": ModelCapabilities(supports_vision=True),
            "gpt-4-turbo": ModelCapabilities(supports_vision=True),
        },
        "gemini": {
            "gemini-1.5-pro": ModelCapabilities(supports_vision=True),
            "gemini-1.5-flash": ModelCapabilities(supports_vision=True),
        },
        "claude": {
            "claude-3-5-sonnet-20241022": ModelCapabilities(supports_vision=True),
        },
        "groq": {
            # Text Only Models
            "llama-3.3-70b-versatile": ModelCapabilities(supports_vision=False),
            "openai/gpt-oss-120b": ModelCapabilities(supports_vision=False), 
            "meta-llama/llama-4-scout-17b-16e-instruct": ModelCapabilities(supports_vision=True),
        }
    }
    
    @classmethod
    def get_fallback_vision_model(cls, provider: str) -> str:
        """
        Get the best fallback vision model for a provider.
        Used when a text-only model is selected but images are uploaded.
        """
        provider = provider.lower()
        if provider == "groq":
            return "meta-llama/llama-4-scout-17b-16e-instruct" # Llama 4 Scout (Multimodal)
        elif provider == "openai":
            return "gpt-4o"
        elif provider == "gemini":
            return "gemini-1.5-flash" # Fast and efficient for extraction
        elif provider in ["claude", "anthropic"]:
            return "claude-3-5-sonnet-20241022"
        return "gpt-4o" # Ultimate fallback if provider unknown (might fail if no key)

    @classmethod
    def get_capabilities(cls, provider: str, model_name: str) -> ModelCapabilities:
        """
        Get capabilities for a specific model.
        Returns default (Vision=False) if model not found to be safe.
        """
        provider = provider.lower()
        
        # Internal Overrides for partial matching or hidden models
        if provider == "groq" and "vision" in model_name.lower():
             return ModelCapabilities(supports_vision=True)

        if provider not in cls._MODELS:
            return ModelCapabilities(supports_vision=False)
            
        # Try exact match
        if model_name in cls._MODELS[provider]:
            return cls._MODELS[provider][model_name]
            
        # Try partial match (e.g. if version suffix is omitted)
        # But be careful not to match "gpt-4" to "gpt-4-vision" incorrectly if strictness is needed.
        # For now, we return default if not explicitly supported.
        return ModelCapabilities(supports_vision=False)

    @classmethod
    def is_vision_supported(cls, provider: str, model_name: str) -> bool:
        """Check if model supports vision."""
        return cls.get_capabilities(provider, model_name).supports_vision

    @classmethod
    def get_supported_models(cls, provider: str) -> List[str]:
        """Get list of supported models for a provider."""
        provider = provider.lower()
        if provider in cls._MODELS:
            return list(cls._MODELS[provider].keys())
        return []
