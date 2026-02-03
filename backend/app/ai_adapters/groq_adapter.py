"""
Groq adapter implementation.
"""
from typing import AsyncIterator, List, Dict
from openai import AsyncOpenAI
from app.ai_adapters.openai_adapter import OpenAIAdapter


class GroqAdapter(OpenAIAdapter):
    """Adapter for Groq models (using OpenAI-compatible API)."""
    
    def __init__(self, api_key: str, model_name: str = "openai/gpt-oss-120b"):
        # Initialize BaseAIAdapter parameters
        super().__init__(api_key, model_name)
        
        # Override the client to use Groq base URL
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
