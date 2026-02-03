"""
AI service for orchestrating AI model interactions.
"""
from typing import AsyncIterator, Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai_adapters.factory import AIAdapterFactory
from app.services.chat_service import ChatService
from app.models.messages import MessageRole
from app.models.api_keys import APIKey
from app.services.encryption import encryption_service
from app.rag.retriever import RAGRetriever
from sqlalchemy import select


class AIService:
    """Service for AI operations."""
    
    def __init__(self, db: AsyncSession, rag_retriever: Optional[RAGRetriever] = None):
        """
        Initialize AI service.
        
        Args:
            db: Database session
            rag_retriever: Optional RAG retriever instance
        """
        self.db = db
        self.rag_retriever = rag_retriever
    
    async def get_api_key(self, provider: str) -> Optional[str]:
        """
        Get decrypted API key for a provider.
        
        Args:
            provider: Provider name
            
        Returns:
            Decrypted API key or None
        """
        result = await self.db.execute(
            select(APIKey).where(
                APIKey.provider == provider,
                APIKey.is_active == True
            )
        )
        api_key_record = result.scalar_one_or_none()
        
        if api_key_record:
            return encryption_service.decrypt(api_key_record.encrypted_key)
        return None
    
    async def save_message(
        self,
        session_id: str,
        role: MessageRole,
        content: str,
        provider: str,
        model_name: Optional[str] = None
    ) -> None:
        """Save a message to database with token count."""
        api_key = await self.get_api_key(provider)
        if not api_key:
            token_count = 0
        else:
            try:
                adapter = AIAdapterFactory.create_adapter(provider, api_key, model_name)
                token_count = adapter.count_tokens(content)
            except ValueError:
                token_count = 0
                
        await ChatService.add_message(
            self.db,
            session_id,
            role,
            content,
            token_count
        )
    
    async def generate_response(
        self,
        session_id: str,
        user_message: str,
        provider: str,
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        use_rag: bool = True,
        stream: bool = True,
        system_prompt: Optional[str] = None,
        images: Optional[List[str]] = None,
        save_user_message: bool = True,
        is_continuation: bool = False
    ) -> AsyncIterator[str]:
        """
        Generate AI response with optional RAG context.
        
        Args:
            session_id: Chat session ID
            user_message: User's message
            provider: AI provider
            model_name: Model name
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            use_rag: Whether to use RAG
            stream: Whether to stream response
            system_prompt: Optional system prompt
            
        Yields:
            Response chunks
        """
        # DEBUG: Log image presence in AI service
        if images:
            print(f"DEBUG AIService: ✅ Received {len(images)} image(s)")
            try:
                print(f"DEBUG AIService: Image preview: {images[0][:50]}...")
            except:
                pass
        else:
            print(f"DEBUG AIService: ❌ No images received")
        
        # Get API key
        api_key = await self.get_api_key(provider)
        if not api_key:
            error_msg = f"Error: No API key configured for {provider}"
            # CRITICAL FIX: Save error to history so it persists if frontend reloads
            await ChatService.add_message(
                self.db,
                session_id,
                MessageRole.ASSISTANT,
                error_msg,
                0
            )
            yield error_msg
            return
        
        # Create adapter
        try:
            adapter = AIAdapterFactory.create_adapter(provider, api_key, model_name)
            print(f"DEBUG AIService: Created adapter for provider={provider}, model={model_name}")
        except ValueError as e:
            error_msg = f"Error: {str(e)}"
            # CRITICAL FIX: Save error to history
            await ChatService.add_message(
                self.db,
                session_id,
                MessageRole.ASSISTANT,
                error_msg,
                0
            )
            yield error_msg
            return
        
        # Get conversation history (Pruned/Slim for token optimization)
        history = await ChatService.get_conversation_history(self.db, session_id, slim=True)
        
        # Get Session for UI context
        session = await ChatService.get_session(self.db, session_id)
        ui_context_prompt = ""
        if session and session.ui_description:
            # Use short summary for regular requests, maybe full for first vision-driven one?
            # Requirement 3: Optimizing Continuation context
            # If it's a continuation, we ONLY use the coverage summary and UI summary.
            # We explicitly skip the full UI description if it was injected elsewhere.
            
            ctx_label = "CONTINUATION CONTEXT" if is_continuation else "PROMPT CONTEXT"
            ui_context_prompt = (
                f"\n\n[{ctx_label}]\n"
                f"UI Summary: {session.ui_summary or 'Analyzed'}\n"
                f"Current Coverage: {session.coverage_summary or 'Initial'}\n"
                f"\n[INSTRUCTION]: This is a continuation. Focus ONLY on missing scenarios. "
                "Do NOT repeat previous test cases. Target 25-30 NEW cases."
            )

        # Add system prompt if provided
        messages = []
        if system_prompt:
            # Inject UI context into system prompt if available
            augmented_system_prompt = f"{system_prompt}{ui_context_prompt}"
            messages.append({"role": "system", "content": augmented_system_prompt})
        
        # Add RAG context if enabled
        # CRITICAL: When images are present, prioritize image analysis over RAG context
        rag_context = ""
        if use_rag and self.rag_retriever and not images:
            # Only use RAG when NO images are present
            try:
                contexts = await self.rag_retriever.retrieve_context(user_message)
                if contexts:
                    rag_context = self.rag_retriever.format_context_for_prompt(contexts)
                    # Prepend context to user message
                    user_message_with_context = f"{rag_context}\n\n### User Question:\n{user_message}"
                else:
                    user_message_with_context = user_message
            except Exception as e:
                print(f"RAG error: {e}")
                user_message_with_context = user_message
        elif images:
            # When images are present, add explicit instruction to prioritize image analysis
            user_message_with_context = f"[IMPORTANT: ANALYZE THE PROVIDED IMAGES FIRST. Generate test cases based on the visible UI elements, buttons, inputs, forms, and user flows shown in the images.]\n\n{user_message}"
            print(f"DEBUG: Image analysis mode activated. Skipping RAG context to prioritize visual analysis.")
        else:
            user_message_with_context = user_message
        
        # Add conversation history
        messages.extend(history)
        
        # Add current user message
        messages.append({"role": "user", "content": user_message_with_context})
        
        # Save user message to database
        if save_user_message:
            await ChatService.add_message(
                self.db,
                session_id,
                MessageRole.USER,
                user_message,
                adapter.count_tokens(user_message)
            )
        
        # --- HIGH-DENSITY TOKEN BUDGETING (Groq 8000 Limit) ---
        # 1. Calculate input tokens
        est_system = adapter.count_tokens(augmented_system_prompt if system_prompt else "")
        est_history = sum([adapter.count_tokens(m["content"]) for m in history])
        est_user = adapter.count_tokens(user_message_with_context)
        est_images = len(images) * 1105 if images else 0 
        
        total_in_tokens = est_system + est_history + est_user + est_images
        print(f"DEBUG: Input Tokens: {total_in_tokens}")
        
        # 2. Enforce Input Budget (Max 3500 to leave room for 4500 output)
        INPUT_LIMIT = 3500
        if total_in_tokens > INPUT_LIMIT:
             # If history still makes it too large, drop history except last message
             print("WARNING: Input tokens exceeding limit for high-density batch. Pruning history further.")
             history = history[-1:] if history else []
             est_history = sum([adapter.count_tokens(m["content"]) for m in history])
             total_in_tokens = est_system + est_history + est_user + est_images
             
             # Re-verify after aggressive pruning
             if total_in_tokens > 7000: # Absolute danger zone
                  error_msg = "⚠️ Session too large for high-density generation. Please export and reset."
                  yield error_msg
                  await ChatService.add_message(self.db, session_id, MessageRole.ASSISTANT, error_msg, 0)
                  return

        # 3. Dynamic Max Tokens Calculation
        # Safety Margin: 500 tokens
        # Groq Total Limit: 8000
        available_output = 8000 - total_in_tokens - 500
        
        # We need at least 2500 tokens for 25-30 test cases
        if available_output < 2000:
             error_msg = "⚠️ Insufficient token budget for a large batch. Try a specific shorter request."
             yield error_msg
             await ChatService.add_message(self.db, session_id, MessageRole.ASSISTANT, error_msg, 0)
             return

        # Use the dynamic limit to prevent API-side cutoff
        final_max_tokens = min(max_tokens, available_output)
        # -----------------------------------------------------
        
        # Generate response
        full_response = ""
        try:
            # DEBUG: Confirm images being passed to adapter
            if images:
                print(f"DEBUG AIService: ✅ Passing {len(images)} image(s) to adapter.generate_response")
            else:
                print(f"DEBUG AIService: ❌ No images being passed to adapter")
            
            async for chunk in adapter.generate_response(
                messages=messages,
                temperature=temperature,
                max_tokens=final_max_tokens,
                stream=stream,
                images=images
            ):
                full_response += chunk
                yield chunk
        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            yield error_msg
            full_response = error_msg
        
        # Save assistant response to database
        await ChatService.add_message(
            self.db,
            session_id,
            MessageRole.ASSISTANT,
            full_response,
            adapter.count_tokens(full_response)
        )

        # Requirement 4: Duplicate Prevention
        # Extract coverage summary from response if it mentions test cases
        if "TC" in full_response or "Test Case" in full_response:
             # We ask a small internal model (or just use slicing/regex for now) 
             # to summarize what was covered to avoid duplicate generation next time.
             # For a robust fix, we'll use a regex to extract test case IDs or headers.
             import re
             found_tcs = re.findall(r"TC\d+|Test Case \d+", full_response)
             if found_tcs:
                 # Requirement 2 & 4: Refined Coverage Summary
                 # We'll pull from the description to identify 'Remaining' if possible, 
                 # but for now we'll maintain a smart list of generated TCIDs.
                 new_tcids = list(set(found_tcs))
                 
                 existing_coverage = session.coverage_summary if session else ""
                 # Extract already covered IDs from existing summary
                 already_covered = re.findall(r"TC\d+|Test Case \d+", existing_coverage)
                 
                 all_covered = list(set(already_covered + new_tcids))
                 all_covered.sort()
                 
                 # Look for potential Gaps in the UI description (Simplified)
                 # In a real RAG scenario, we'd compare the UI elements list with generated TCs.
                 # For now, we'll use a placeholder or extract keywords.
                 
                 combined_coverage = f"Covered: {', '.join(all_covered[:30])}"
                 if len(all_covered) > 30:
                     combined_coverage += f" (Total: {len(all_covered)})"
                 
                 await ChatService.update_session_ui_context(
                     self.db,
                     session_id=session_id,
                     coverage_summary=combined_coverage[:500] 
                 )

    async def analyze_image_ui(
        self,
        images: List[str],
        provider: str,
        model_name: str
    ) -> Dict[str, str]:
        """
        Stage 1: Internal extraction of UI description from images.
        Returns a dict with 'description' and 'summary'.
        """
        print(f"DEBUG AIService: Stage 1 Analysis with {model_name} ({provider})")
        
        api_key = await self.get_api_key(provider)
        if not api_key:
             raise ValueError(f"No API key for {provider}")

        adapter = AIAdapterFactory.create_adapter(provider, api_key, model_name)
        
        prompt = (
            "Analyze the provided UI image(s). \n"
            "Provide two things in your response, separated by '|---SUMMARY-DESC-SEPARATOR---|':\n"
            "1. A SHORT (1-2 sentences) summary of what this UI is (e.g., 'A login screen with email, password, and social login buttons').\n"
            "2. A detailed, structured text description for a text-only AI to understand all visual elements, layout, and logic.\n"
            "Include:\n"
            "- Layout structure (header, sidebar, main content)\n"
            "- Input fields (labels, types, placeholders)\n"
            "- Buttons (names, colors, locations)\n"
            "- Navigation elements\n"
            "- Any visible data or text content\n"
            "Do NOT generate test cases. Just describe the visual elements clearly."
        )
        
        messages = [{"role": "user", "content": prompt}]
        
        # Non-streaming call for internal usage
        response_text = ""
        async for chunk in adapter.generate_response(
            messages=messages,
            stream=False,
            images=images,
            max_tokens=2000
        ):
            response_text += chunk
        
        if "|---SUMMARY-DESC-SEPARATOR---|" in response_text:
            parts = response_text.split("|---SUMMARY-DESC-SEPARATOR---|")
            summary = parts[0].strip()
            description = parts[1].strip()
        else:
            # Fallback if model ignores format
            summary = response_text[:200] + "..."
            description = response_text
            
        return {
            "summary": summary,
            "description": description
        }
