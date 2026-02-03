"""
Anthropic Claude adapter implementation.
"""
from typing import AsyncIterator, List, Dict
from anthropic import AsyncAnthropic
from app.ai_adapters.base import BaseAIAdapter


class ClaudeAdapter(BaseAIAdapter):
    """Adapter for Anthropic Claude models."""
    
    def __init__(self, api_key: str, model_name: str = "claude-3-5-sonnet-20241022"):
        super().__init__(api_key, model_name)
        self.client = AsyncAnthropic(api_key=api_key)
    
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = True,
        images: List[str] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Generate response using Claude API."""
        try:
            # Extract system message if present
            system_message = None
            user_messages = []
            
            # Format messages for Claude
            for i, msg in enumerate(messages):
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    # Claude requires roles to be 'user' or 'assistant'
                    # If this is the last message and we have images, or it's a message that should have images
                    # In our case, AIService appends the current user message at the end.
                    if images and i == len(messages) - 1 and msg["role"] == "user":
                        content_blocks = []
                        
                        # Add images
                        for img_str in images:
                            media_type = "image/jpeg"
                            img_data = img_str
                            
                            if img_str.startswith("data:"):
                                try:
                                    header, img_data = img_str.split(",", 1)
                                    media_type = header.split(";")[0].split(":")[1]
                                except Exception:
                                    pass

                            content_blocks.append({
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": img_data
                                }
                            })
                        
                        # Add text block
                        content_blocks.append({
                            "type": "text",
                            "text": msg["content"]
                        })
                        
                        user_messages.append({
                            "role": "user",
                            "content": content_blocks
                        })
                    else:
                        # Anthropic doesn't like 'system' role in messages list
                        # It also doesn't like dictionaries if content is just text in some versions
                        # but standard API accepts {"role": "user", "content": "text"}
                        user_messages.append({
                            "role": "user" if msg["role"] == "user" else "assistant",
                            "content": msg["content"]
                        })
            
            # Build request parameters
            request_params = {
                "model": self.model_name,
                "messages": user_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                **kwargs
            }
            
            if system_message:
                request_params["system"] = system_message
            
            if stream:
                async with self.client.messages.stream(**request_params) as stream:
                    async for text in stream.text_stream:
                        yield text
            else:
                response = await self.client.messages.create(**request_params)
                yield response.content[0].text
                
        except Exception as e:
            yield f"Error: {str(e)}"
    
    def count_tokens(self, text: str) -> int:
        """
        Approximate token count for Claude.
        Claude uses ~4 characters per token on average.
        """
        return len(text) // 4
    
    async def validate_api_key(self) -> bool:
        """Validate API key by making a test request."""
        try:
            await self.client.messages.create(
                model=self.model_name,
                messages=[{"role": "user", "content": "Hi"}],
                max_tokens=10
            )
            return True
        except Exception:
            return False
