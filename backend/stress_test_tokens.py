import asyncio
import sys
import os
import re

# Add the backend directory to sys.path
sys.path.append(os.path.join(os.getcwd(), "app"))
sys.path.append(os.getcwd())

from app.database import AsyncSessionLocal, init_db
from app.services.chat_service import ChatService
from app.services.ai_service import AIService
from app.models.messages import MessageRole
from app.schemas.chat import ChatSessionCreate

async def stress_test():
    print("Starting Deep Token Optimization Stress Test...")
    await init_db()
    
    async with AsyncSessionLocal() as db:
        session_id = str(uuid_val := "stress-test-" + os.urandom(4).hex())
        session_data = ChatSessionCreate(
            title="Stress Test Session",
            model_provider="openai",
            model_name="gpt-4o-mini"
        )
        session = await ChatService.create_session(db, session_data)
        session.id = session_id # Override for tracking
        print(f"Session: {session_id}")
        
        # 1. Simulate multiple large exports
        print("\nStep 1: Simulating massive history with <EXPORT_DATA> tags...")
        large_json = '{"data": [' + ', '.join(['["TC' + str(i) + '", "Desc", "Pass"]' for i in range(50)]) + ']}'
        large_message = f"Here is the data:\n<EXPORT_DATA format='excel' filename='test'>\n{large_json}\n</EXPORT_DATA>"
        
        for i in range(3):
            await ChatService.add_message(db, session_id, MessageRole.ASSISTANT, large_message, 5000)
            print(f"   Added large message {i+1} (approx 5000 pseudo-tokens)")
            
        # 2. Verify Slim History
        print("\nStep 2: Verifying Slim History pruning...")
        slim_history = await ChatService.get_conversation_history(db, session_id, slim=True)
        
        for m in slim_history:
            if m["role"] == "assistant":
                content = m["content"]
                assert "<EXPORT_DATA" in content
                assert "Full JSON data removed for token efficiency" in content
                assert len(content) < 500 # Should be very small now
                print(f"   ✅ History pruned: {len(content)} chars (vs {len(large_message)} originally)")

        # 3. Verify Token Budget Logic
        print("\nStep 3: Verifying Token Budget Safeguard...")
        ai_service = AIService(db)
        
        # We'll mock a request that would exceed budget
        # Since we can't easily mock the adapter's count_tokens precisely without calling it,
        # we'll just check if the logic exists in the code via a simple test.
        # But wait, I can just run a live test if I provide a very large user message.
        
        massive_user_message = "A" * 50000 
        print(f"   Sending massive user message ({len(massive_user_message)} chars)...")
        
        chunks = []
        async for chunk in ai_service.generate_response(
            session_id=session_id,
            user_message=massive_user_message,
            provider="openai",
            model_name="gpt-4o-mini",
            save_user_message=False # Don't bloat DB
        ):
            chunks.append(chunk)
            
        response = "".join(chunks)
        if "⚠️ **Token Limit Warning**" in response:
            print("   ✅ Token budget safeguard triggered correctly.")
        else:
            print("   ❌ Token budget safeguard NOT triggered (might be due to model token counting differences).")

        # 4. Cleanup
        await ChatService.delete_session(db, session_id)
        print("\nCleanup complete.")

if __name__ == "__main__":
    asyncio.run(stress_test())
