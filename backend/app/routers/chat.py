"""
Chat router for chat session and message endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    MessageResponse,
    ChatRequest,
    SessionRename
)
from app.services.chat_service import ChatService
from app.services.ai_service import AIService
from app.services.url_service import URLService
from app.services.upload_service import UploadService
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore
from app.rag.retriever import RAGRetriever
from app.config import settings

router = APIRouter(prefix="/api/chat", tags=["chat"])







@router.post("/sessions", response_model=ChatSessionResponse)
async def create_session(
    session_data: ChatSessionCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new chat session."""
    session = await ChatService.create_session(db, session_data)
    return session


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_sessions(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """List all chat sessions."""
    sessions = await ChatService.list_sessions(db, limit, offset)
    return sessions


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific chat session."""
    session = await ChatService.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete a chat session."""
    deleted = await ChatService.delete_session(db, session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Session deleted successfully"}


@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_messages(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get messages for a session."""
    messages = await ChatService.get_messages(db, session_id)
    return messages


@router.post("/message")
async def send_message(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """Send a message and get AI response (streaming)."""
    # Verify session exists
    session = await ChatService.get_session(db, request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    print(f"DEBUG: Found session with title: {session.title}")
    
    # Initialize RAG Retriever Lazily
    rag_retriever = None
    if request.use_rag and settings.rag_enabled:
        from app.models.api_keys import APIKey
        from app.services.encryption import encryption_service
        from sqlalchemy import select
        
        # Check if OpenAI key is available for embeddings (RAG currently depends on OpenAI)
        result = await db.execute(
            select(APIKey).where(APIKey.provider == "openai", APIKey.is_active == True)
        )
        api_key_record = result.scalar_one_or_none()
        
        if api_key_record:
            try:
                api_key = encryption_service.decrypt(api_key_record.encrypted_key)
                embedding_service = EmbeddingService(api_key)
                vector_store = VectorStore()
                rag_retriever = RAGRetriever(embedding_service, vector_store)
                print("DEBUG: RAG initialized successfully with OpenAI key")
            except Exception as e:
                print(f"WARNING: Failed to initialize RAG: {e}")
        else:
            print("DEBUG: OpenAI key missing. RAG skipped for this request.")

    
    # DEBUG: Log image presence
    if request.images:
        print(f"DEBUG: ✅ Images received in router: {len(request.images)} image(s)")
        print(f"DEBUG: First image preview: {request.images[0][:100]}...")
    else:
        print(f"DEBUG: ❌ No images in request")
    
    # Handle URL analysis if provided
    # CRITICAL: If images are present, prioritize image analysis over URL context
    if request.url and not request.images:
        try:
            # Fetch and sanitize
            page_data = await URLService.fetch_page_content(request.url)
            
            # Process for RAG if retriever is available
            if rag_retriever:
                await UploadService.process_content_for_rag(
                    db,
                    content=page_data["text"],
                    filename=f"Web: {page_data['title']}",
                    embedding_service=rag_retriever.embedding_service,
                    vector_store=rag_retriever.vector_store,
                    metadata={"url": request.url, "type": "web_page"}
                )
            
            # Inject immediate context into the message for better analysis
            # We add a summary of elements to help the AI understand UI structure
            elements_desc = "\n".join([str(e) for e in page_data["elements"][:15]])
            request.message += f"\n\n[CONTEXT FROM URL: {request.url}]\nTitle: {page_data['title']}\nKey Elements:\n{elements_desc}\n\n[Please use this context for generating test cases.]"
            
        except Exception as e:
            # We don't fail the whole request, but we could log it
            print(f"URL Analysis Error: {e}")
            request.message += f"\n\n[Note: Failed to analyze URL {request.url}. Error: {str(e)}]"
    # Detect if this is a continuation request
    continuation_keywords = ["more", "continue", "next", "another batch", "keep going"]
    is_continuation = any(kw in request.message.lower() for kw in continuation_keywords) and len(request.message) < 50
    
    if is_continuation:
        print(f"DEBUG: Continuation request detected. Optimizing context for high-density generation.")

    # Get conversation history (Use slim mode if it's a continuation to save max tokens)
    history = await ChatService.get_conversation_history(db, request.session_id, slim=True)
    
    # Extract needed values before stream starts to avoid session closure issues
    provider = request.model_provider or session.model_provider
    model_name = request.model_name or session.model_name
    
    # Two-Stage Pipeline for Non-Vision Models
    if request.images and len(request.images) > 0:
        from app.models.registry import ModelRegistry
        
        # Check if selected model supports vision
        if not ModelRegistry.is_vision_supported(provider, model_name):
            print(f"INFO: Two-Stage Pipeline Activated for {model_name} ({provider})")
            
            # Temporary AIService for extraction
            ai_service_extractor = AIService(db, rag_retriever)
            
            try:
                # Stage 1: Internal Vision Extraction (One-Time)
                # Check if session already has UI context
                if not session.ui_description:
                    fallback_model = ModelRegistry.get_fallback_vision_model(provider)
                    print(f"DEBUG: Using fallback vision model: {fallback_model} for extraction")
                    
                    ui_data = await ai_service_extractor.analyze_image_ui(
                        images=request.images,
                        provider=provider,
                        model_name=fallback_model
                    )
                    
                    # Store UI context in session
                    await ChatService.update_session_ui_context(
                        db,
                        session_id=request.session_id,
                        ui_description=ui_data["description"],
                        ui_summary=ui_data["summary"]
                    )
                    
                    # Refresh session to get updated values
                    session = await ChatService.get_session(db, request.session_id)
                    description_to_use = ui_data["description"]
                    extraction_source = fallback_model
                else:
                    print("DEBUG: Reusing existing UI context from session")
                    description_to_use = session.ui_description
                    extraction_source = "Stored Context"

                # Stage 2: Prepare Request for Text Model
                # Instead of prepending to the user's permanent message, 
                # we only inject it for the CURRENT AI call to avoid history bloat.
                # Requirement 2 & 3: DO NOT re-inject full UI description into messages.
                
                context_header = (
                    f"[SYSTEM NOTE: The user uploaded an image. "
                    f"Here is the description of the UI extracted by {extraction_source}:]\n"
                    f"{description_to_use}\n\n"
                    f"[User Request Follows:]\n"
                )
                
                # NOTE: We do NOT modify request.message permanently here anymore
                # because we will pass it specifically to the generator.
                # However, for the TWO-STAGE PIPELINE specifically, the adapter 
                # needs the description. We'll pass it as a temporary prefix 
                # that doesn't get saved to the DB by AIService.
                
                temp_message = f"{context_header}{request.message}"
                
                # IMPORTANT: Clear images so the text model adapter doesn't fail/warn
                request.images = []
                print("DEBUG: Stage 1/Context Reuse Complete. Text payload prepared.")
                
            except Exception as e:
                # If extraction fails, we MUST notify the user but we can try to proceed or fail.
                # Given strict requirements to not break, we fail with a helpful message (since we can't analyze the image).
                print(f"ERROR: Stage 1 Analysis Failed: {e}")
                error_msg = f"❌ Error analyzing image with fallback model ({fallback_model}): {str(e)}"
                
                async def error_generator():
                    yield error_msg
                    # Save error to history
                    await ai_service_extractor.save_message(
                        session_id=request.session_id,
                        role=MessageRole.ASSISTANT,
                        content=error_msg,
                        provider=provider,
                        model_name=model_name
                    )
                
                return StreamingResponse(error_generator(), media_type="text/plain")

    
    # Create AI service for initial saving
    ai_service_initial = AIService(db, rag_retriever)
    from app.models.messages import MessageRole
    
    # Save User Message synchronously via initial service
    await ai_service_initial.save_message(
        session_id=request.session_id,
        role=MessageRole.USER,
        content=request.message,
        provider=provider,
        model_name=model_name
    )
    
    from app.prompts.system import SYSTEM_PROMPT
    from datetime import datetime
    
    # Inject current date into system prompt
    current_date = datetime.now().strftime("%Y-%m-%d")
    system_prompt_with_date = f"{SYSTEM_PROMPT}\n\nCurrent Date: {current_date}"
    
    async def generate():
        # Create a new session for the streaming context
        from app.database import AsyncSessionLocal
        async with AsyncSessionLocal() as db_session:
            stream_ai_service = AIService(db_session, rag_retriever)
            
            # DEBUG: Confirm images are being passed to AI service
            if request.images:
                print(f"DEBUG: ✅ Passing {len(request.images)} image(s) to AIService.generate_response")
            else:
                print(f"DEBUG: ❌ No images being passed to AIService")
            
            async for chunk in stream_ai_service.generate_response(
                session_id=request.session_id,
                user_message=temp_message if 'temp_message' in locals() else request.message,
                system_prompt=system_prompt_with_date,
                provider=provider,
                model_name=model_name,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                use_rag=request.use_rag,
                stream=request.stream,
                images=request.images,
                save_user_message=False,  # Already saved original message
                is_continuation=is_continuation
            ):
                yield chunk
    
    return StreamingResponse(generate(), media_type="text/plain")


@router.patch("/sessions/{session_id}", response_model=ChatSessionResponse)
async def rename_session(
    session_id: str,
    rename_data: SessionRename,
    db: AsyncSession = Depends(get_db)
):
    """Rename a chat session."""
    print(f"DEBUG: Renaming session {session_id} to '{rename_data.title}'")
    session = await ChatService.update_session_title(db, session_id, rename_data.title)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/messages/{message_id}")
async def delete_message(
    message_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete a message."""
    deleted = await ChatService.delete_message(db, message_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Message deleted successfully"}
