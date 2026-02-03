"""
Google Gemini adapter implementation.
"""
from typing import AsyncIterator, List, Dict
import google.generativeai as genai
from app.ai_adapters.base import BaseAIAdapter


class GeminiAdapter(BaseAIAdapter):
    """Adapter for Google Gemini models."""
    
    def __init__(self, api_key: str, model_name: str = "gemini-pro"):
        super().__init__(api_key, model_name)
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
    
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = True,
        images: List[str] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Generate response using Gemini API."""
        try:
            # Extract system message
            system_instruction = None
            filtered_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    system_instruction = msg["content"]
                else:
                    filtered_messages.append(msg)

            # If system instruction exists, we should use a model that supports it
            # or prepend to first user message. 
            # In google-generativeai, GenerativeModel takes system_instruction.
            if system_instruction:
                self.model = genai.GenerativeModel(
                    self.model_name,
                    system_instruction=system_instruction
                )

            # Construct content parts for the final message
            last_msg = filtered_messages[-1] if filtered_messages else {"content": ""}
            last_msg_content = last_msg["content"]
            
            content_parts = [last_msg_content]
            
            if images:
                import base64
                from io import BytesIO
                from PIL import Image
                
                for img_str in images:
                    try:
                        img_data_b64 = img_str
                        if img_str.startswith("data:"):
                             img_data_b64 = img_str.split(",", 1)[1]
                             
                        image_data = base64.b64decode(img_data_b64)
                        image = Image.open(BytesIO(image_data))
                        content_parts.append(image)
                    except Exception as img_err:
                        print(f"Error processing image for Gemini: {img_err}")

            # Generate config
            generation_config = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
                **kwargs
            }
            
            if images:
                # With images, we often include history context manually
                full_prompt = []
                for msg in filtered_messages[:-1]:
                    full_prompt.append(msg["content"])
                
                full_prompt.extend(content_parts)
                
                if stream:
                    response = self.model.generate_content(
                        full_prompt,
                        generation_config=generation_config,
                        stream=True
                    )
                    for chunk in response:
                        if chunk.text:
                            yield chunk.text
                else:
                    response = self.model.generate_content(
                        full_prompt,
                        generation_config=generation_config
                    )
                    yield response.text
                    
            else:
                # Text only - use chat
                chat_history = []
                for msg in filtered_messages[:-1]:
                    role = "user" if msg["role"] == "user" else "model"
                    chat_history.append({
                        "role": role,
                        "parts": [msg["content"]]
                    })

                chat = self.model.start_chat(history=chat_history)
                
                if stream:
                    response = chat.send_message(
                        last_msg_content,
                        generation_config=generation_config,
                        stream=True
                    )
                    for chunk in response:
                        if chunk.text:
                            yield chunk.text
                else:
                    response = chat.send_message(
                        last_msg_content,
                        generation_config=generation_config
                    )
                    yield response.text

                
        except Exception as e:
            yield f"Error: {str(e)}"
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens using Gemini's token counter.
        Approximate if API call fails.
        """
        try:
            result = self.model.count_tokens(text)
            return result.total_tokens
        except:
            # Fallback approximation
            return len(text) // 4
    
    async def validate_api_key(self) -> bool:
        """Validate API key by making a test request."""
        try:
            response = self.model.generate_content("Hi")
            return True
        except Exception:
            return False
