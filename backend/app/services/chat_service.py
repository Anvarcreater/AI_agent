"""
Chat service for managing sessions and messages.
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.chat_sessions import ChatSession
from app.models.messages import Message, MessageRole
from app.schemas.chat import ChatSessionCreate, MessageCreate
from datetime import datetime


class ChatService:
    """Service for chat operations."""
    
    @staticmethod
    async def create_session(
        db: AsyncSession,
        session_data: ChatSessionCreate
    ) -> ChatSession:
        """
        Create a new chat session.
        
        Args:
            db: Database session
            session_data: Session creation data
            
        Returns:
            Created chat session
        """
        session = ChatSession(
            title=session_data.title,
            model_provider=session_data.model_provider,
            model_name=session_data.model_name
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session
    
    @staticmethod
    async def get_session(db: AsyncSession, session_id: str) -> Optional[ChatSession]:
        """Get a chat session by ID."""
        result = await db.execute(
            select(ChatSession).where(ChatSession.id == session_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_sessions(
        db: AsyncSession,
        limit: int = 50,
        offset: int = 0
    ) -> List[ChatSession]:
        """List all chat sessions."""
        result = await db.execute(
            select(ChatSession)
            .order_by(desc(ChatSession.updated_at))
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()
    
    @staticmethod
    async def delete_session(db: AsyncSession, session_id: str) -> bool:
        """Delete a chat session."""
        session = await ChatService.get_session(db, session_id)
        if session:
            await db.delete(session)
            await db.commit()
            return True
        return False

    @staticmethod
    async def delete_message(db: AsyncSession, message_id: str) -> bool:
        """Soft delete a message."""
        result = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        message = result.scalar_one_or_none()
        if message:
            message.is_deleted = True
            await db.commit()
            return True
        return False
    
    @staticmethod
    async def add_message(
        db: AsyncSession,
        session_id: str,
        role: MessageRole,
        content: str,
        token_count: int = 0
    ) -> Message:
        """Add a message to a session."""
        message = Message(
            session_id=session_id,
            role=role,
            content=content,
            token_count=token_count
        )
        db.add(message)
        
        # Update session timestamp
        session = await ChatService.get_session(db, session_id)
        if session:
            session.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(message)
        return message

    @staticmethod
    async def update_session_title(db: AsyncSession, session_id: str, title: str) -> Optional[ChatSession]:
        """Update the title of a chat session."""
        session = await ChatService.get_session(db, session_id)
        if session:
            session.title = title
            session.updated_at = datetime.utcnow()
            await db.commit()
            await db.refresh(session)
            return session
        return None
    
    @staticmethod
    async def get_messages(
        db: AsyncSession,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[Message]:
        """Get messages for a session."""
        query = select(Message).where(
            Message.session_id == session_id,
            Message.is_deleted == False
        ).order_by(Message.timestamp)
        
        if limit:
            query = query.limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def update_session_ui_context(
        db: AsyncSession,
        session_id: str,
        ui_description: Optional[str] = None,
        ui_summary: Optional[str] = None,
        coverage_summary: Optional[str] = None
    ) -> Optional[ChatSession]:
        """Update the UI context for a session."""
        session = await ChatService.get_session(db, session_id)
        if session:
            if ui_description is not None:
                session.ui_description = ui_description
            if ui_summary is not None:
                session.ui_summary = ui_summary
            if coverage_summary is not None:
                session.coverage_summary = coverage_summary
            
            session.updated_at = datetime.utcnow()
            await db.commit()
            await db.refresh(session)
            return session
        return None
    
    @staticmethod
    async def get_conversation_history(
        db: AsyncSession,
        session_id: str,
        max_messages: int = 20,
        slim: bool = False
    ) -> List[dict]:
        """
        Get conversation history formatted for AI models.
        
        Args:
            db: Database session
            session_id: Session ID
            max_messages: Maximum number of messages to retrieve
            slim: Whether to prune large data blocks (token optimization)
            
        Returns:
            List of message dictionaries with role and content
        """
        messages = await ChatService.get_messages(db, session_id, limit=max_messages)
        formatted_messages = []
        
        import re
        total_msgs = len(messages)
        for i, msg in enumerate(messages):
            content = msg.content
            
            # Ultra-Slim Logic: Keep last 2 turns (4 messages) in full
            # Prune everything else aggressively
            is_recent = (total_msgs - i) <= 4
            
            if slim and not is_recent:
                if msg.role == MessageRole.ASSISTANT:
                    # Prune ALL assistant messages except recent ones
                    if "<EXPORT_DATA" in content and "</EXPORT_DATA>" in content:
                        def prune_tag(match):
                            tag_start = match.group(1)
                            body = match.group(2)
                            tcids = re.findall(r'"TC\d+"', body) or re.findall(r'TC\d+', body)
                            summary_ids = ", ".join(list(set(tcids))[:5])
                            if len(tcids) > 5:
                                summary_ids += "..."
                            return f"{tag_start}\n[Previous Data: {summary_ids}. Omitted to save tokens.]\n</EXPORT_DATA>"
                        content = re.sub(r'(<EXPORT_DATA[^>]*>)(.*?)(</EXPORT_DATA>)', prune_tag, content, flags=re.DOTALL)
                    
                    # More aggressive truncation for old history (150 chars instead of 300)
                    if len(content) > 150:
                        content = content[:150] + "... [History Truncated]"
                elif msg.role == MessageRole.USER:
                    # Truncate old user messages (100 chars instead of 200)
                    if len(content) > 100:
                        content = content[:100] + "... [Old Query Truncated]"
            
            elif slim and is_recent and msg.role == MessageRole.ASSISTANT:
                # Moderate pruning for recent assistant messages to save room for 30 TCs
                if "<EXPORT_DATA" in content and "</EXPORT_DATA>" in content:
                    def prune_tag_moderate(match):
                        tag_start = match.group(1)
                        body = match.group(2)
                        tcids = re.findall(r'"TC\d+"', body) or re.findall(r'TC\d+', body)
                        summary_ids = ", ".join(list(set(tcids))[:10])
                        if len(tcids) > 10:
                            summary_ids += "..."
                        return f"{tag_start}\n[Recent Test Cases: {summary_ids}. Data hidden to prioritize new generation.]\n</EXPORT_DATA>"
                    content = re.sub(r'(<EXPORT_DATA[^>]*>)(.*?)(</EXPORT_DATA>)', prune_tag_moderate, content, flags=re.DOTALL)

            formatted_messages.append({
                "role": msg.role.value,
                "content": content
            })
            
        return formatted_messages
