"""
OpenAI adapter implementation.
"""
from typing import AsyncIterator, List, Dict
from openai import AsyncOpenAI
import tiktoken
from app.ai_adapters.base import BaseAIAdapter


class OpenAIAdapter(BaseAIAdapter):
    """Adapter for OpenAI models (GPT-4, GPT-4o, etc.)."""
    
    def __init__(self, api_key: str, model_name: str = "gpt-4o"):
        super().__init__(api_key, model_name)
        self.client = AsyncOpenAI(api_key=api_key)
        
        # Initialize tokenizer
        try:
            self.encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            # Fallback to cl100k_base for newer models
            self.encoding = tiktoken.get_encoding("cl100k_base")
    
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = True,
        images: List[str] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Generate response using OpenAI API."""
        try:
            # DEBUG: Log incoming request
            print(f"DEBUG OpenAI Adapter: generate_response called")
            print(f"DEBUG OpenAI Adapter: Model={self.model_name}, Stream={stream}")
            print(f"DEBUG OpenAI Adapter: Messages count={len(messages)}")
            if images:
                print(f"DEBUG OpenAI Adapter: ✅ Images received: {len(images)} image(s)")
            else:
                print(f"DEBUG OpenAI Adapter: ❌ No images received")
            
            # Handle images if present
            formatted_messages = []
            
            # If images are provided, they should be attached to the latest user message
            if images:
                # Basic validation (Router should have already validated this)
                # We trust the Router to catch unsupported models, but if we are here with images,
                # we proceed to construct the payload.
                
                # Find the last user message

                # Find the last user message
                last_user_msg_idx = -1
                for i in range(len(messages) - 1, -1, -1):
                    if messages[i]["role"] == "user":
                        last_user_msg_idx = i
                        break
                
                # Reconstruct messages
                for i, msg in enumerate(messages):
                    if i == last_user_msg_idx:
                        # Construct multimodal payload
                        content_parts = [{"type": "text", "text": msg["content"]}]
                        for img_str in images:
                            image_url = img_str
                            if not img_str.startswith("data:") and not img_str.startswith("http"):
                                image_url = f"data:image/jpeg;base64,{img_str}"
                                
                            content_parts.append({
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url
                                }
                            })
                        
                        
                        # Logging payload (truncated) for debugging
                        print(f"DEBUG OpenAI Adapter: ✅ Attaching {len(images)} images to message at index {i}")
                        print(f"DEBUG OpenAI Adapter: Content parts count: {len(content_parts)}")
                        print(f"DEBUG OpenAI Adapter: Message text preview: {msg['content'][:100]}...")
                        
                        formatted_messages.append({
                            "role": "user",
                            "content": content_parts
                        })
                    else:
                        # Ensure content is string for all messages if no images
                        formatted_messages.append({
                            "role": msg["role"],
                            "content": str(msg["content"])
                        })
            else:
                # Ensure content is string for all messages if no images
                for msg in messages:
                    formatted_messages.append({
                        "role": msg["role"],
                        "content": str(msg["content"])
                    })

            # DEBUG: Log formatted messages structure
            print(f"DEBUG OpenAI Adapter: Sending {len(formatted_messages)} formatted messages to API")
            print(f"DEBUG OpenAI Adapter: Calling OpenAI API with model={self.model_name}")
            
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
                **kwargs
            )
            
            print(f"DEBUG OpenAI Adapter: ✅ API call successful, streaming response...")
            
            if stream:
                chunk_count = 0
                async for chunk in response:
                    if chunk.choices[0].delta.content:
                        chunk_count += 1
                        yield chunk.choices[0].delta.content
                print(f"DEBUG OpenAI Adapter: ✅ Streamed {chunk_count} chunks")
            else:
                yield response.choices[0].message.content
                
        except Exception as e:
            error_msg = f"❌ OpenAI API Error: {str(e)}"
            print(f"DEBUG OpenAI Adapter: {error_msg}")
            print(f"DEBUG OpenAI Adapter: Error type: {type(e).__name__}")
            import traceback
            print(f"DEBUG OpenAI Adapter: Traceback:\n{traceback.format_exc()}")
            yield error_msg
    
    def count_tokens(self, text: str) -> int:
        """Count tokens using tiktoken."""
        return len(self.encoding.encode(text))
    
    async def validate_api_key(self) -> bool:
        """Validate API key by making a test request."""
        try:
            await self.client.models.list()
            return True
        except Exception:
            return False
