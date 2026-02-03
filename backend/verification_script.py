import requests
import json
import time

BASE_URL = "http://localhost:8000"

def create_session(title="New Chat"):
    response = requests.post(f"{BASE_URL}/api/chat/sessions", json={"title": title})
    return response.json()["id"]

def send_message(session_id, message):
    url = f"{BASE_URL}/api/chat/message"
    print(f"DEBUG: Hitting POST {url}")
    response = requests.post(
        url,
        json={
            "session_id": session_id,
            "message": message,
            "model_provider": "openai",
            "stream": True
        },
        stream=True
    )
    full_response = ""
    for chunk in response.iter_content(chunk_size=None):
        if chunk:
            full_response += chunk.decode()
    return full_response

def get_messages(session_id):
    response = requests.get(f"{BASE_URL}/api/chat/sessions/{session_id}/messages")
    return response.json()

def get_session(session_id):
    response = requests.get(f"{BASE_URL}/api/chat/sessions/{session_id}")
    return response.json()

def main():
    print("🚀 Starting Verification...")

    # 1. Create Session
    print("\n1. Creating Session...")
    session_id = create_session("Test Session")
    print(f"✅ Session created: {session_id}")

    # 2. Sending Message
    print("\n2. Sending Message...")
    response_text = send_message(session_id, "Hello, verify persistence please!")
    print(f"✅ Message sent. Response: '{response_text}' (len: {len(response_text)})")

    # 3. Checking Persistence
    print("\n3. Checking Message Persistence...")
    time.sleep(1)
    messages = get_messages(session_id)
    print(f"DEBUG: Internal message report: {messages}")
    if len(messages) >= 1:
        print(f"✅ Found {len(messages)} messages.")
        for m in messages:
            print(f"   [{m['role']}] {m['content'][:30]}...")
    else:
        print(f"❌ Found 0 messages. Persistence issue!")

    # 4. Testing Manual Rename
    print("\n4. Testing Manual Rename...")
    new_title = "Manual Renamed Title"
    rename_response = requests.patch(
        f"{BASE_URL}/api/chat/sessions/{session_id}",
        json={"title": new_title}
    )
    if rename_response.status_code == 200:
        updated_session = get_session(session_id)
        if updated_session.get("title") == new_title:
            print(f"✅ Rename successful: '{updated_session.get('title')}'")
        else:
            print(f"❌ Title mismatch: '{updated_session.get('title')}'")
    else:
        print(f"❌ Rename API failed: {rename_response.status_code}")

    # 5. Testing Delete Message
    print("\n5. Testing Message Deletion...")
    if messages:
        # Find the user message
        user_msg = next((m for m in messages if m["role"] == "user"), None)
        if user_msg:
            msg_id = user_msg["id"]
            del_response = requests.delete(f"{BASE_URL}/api/chat/messages/{msg_id}")
            if del_response.status_code == 200:
                messages_after = get_messages(session_id)
                # Check if it was filtered out
                if not any(m["id"] == msg_id for m in messages_after):
                    print("✅ Message deleted successfully (filtered from list).")
                else:
                    print("❌ Message still exists after deletion.")
            else:
                print(f"❌ Delete API failed: {del_response.status_code}")
        else:
            print("❌ No user message found to delete.")

    print("\n🚀 Verification Complete!")

if __name__ == "__main__":
    main()
