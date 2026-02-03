"""
Sidebar component for chat history and navigation.
"""
import streamlit as st
from utils.api_client import APIClient


def render_sidebar(api_client: APIClient):
    """
    Render the sidebar with chat history and controls.
    
    Args:
        api_client: API client instance
    """
    with st.sidebar:
        st.title("🤖 AI Testing Agent")
        
        # New chat button
        if st.button("➕ New Chat", use_container_width=True):
            try:
                session = api_client.create_session(title="New Chat")
                st.session_state.current_session_id = session["id"]
                st.session_state.messages = []
                st.rerun()
            except Exception as e:
                st.error(f"Error creating session: {e}")
        
        st.divider()
        
        # Chat history
        st.subheader("💬 Chat History")
        
        try:
            sessions = api_client.list_sessions()
            
            if not sessions:
                st.info("No chat sessions yet. Create a new chat to get started!")
            else:
                for session in sessions:
                    # Create columns for session title and actions
                    col1, col2, col3 = st.columns([6, 1, 1])
                    
                    with col1:
                        title_display = session["title"]
                        if len(title_display) > 25:
                            title_display = title_display[:22] + "..."
                            
                        if st.button(
                            title_display,
                            key=f"session_{session['id']}",
                            use_container_width=True,
                            type="secondary" if st.session_state.get("current_session_id") != session["id"] else "primary"
                        ):
                            st.session_state.current_session_id = session["id"]
                            # Load messages for this session
                            messages = api_client.get_messages(session["id"])
                            st.session_state.messages = messages
                            st.rerun()
                    
                    with col2:
                        if st.button("✏️", key=f"rename_{session['id']}", help="Rename chat"):
                            st.session_state.renaming_session_id = session["id"]
                            st.rerun()

                    with col3:
                        if st.button("🗑️", key=f"delete_{session['id']}", help="Delete chat"):
                            try:
                                api_client.delete_session(session["id"])
                                if st.session_state.get("current_session_id") == session["id"]:
                                    st.session_state.current_session_id = None
                                    st.session_state.messages = []
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error deleting session: {e}")
                    
                    # Rename Input Field
                    if st.session_state.get("renaming_session_id") == session["id"]:
                        with st.container():
                            new_title = st.text_input(
                                "New Title", 
                                value=session["title"], 
                                key=f"rename_input_{session['id']}",
                                label_visibility="collapsed"
                            )
                            r_col1, r_col2 = st.columns(2)
                            with r_col1:
                                if st.button("💾", key=f"save_title_{session['id']}", help="Save"):
                                    api_client.rename_session(session["id"], new_title)
                                    st.session_state.renaming_session_id = None
                                    st.rerun()
                            with r_col2:
                                if st.button("✖️", key=f"cancel_title_{session['id']}", help="Cancel"):
                                    st.session_state.renaming_session_id = None
                                    st.rerun()
        
        except Exception as e:
            if "Connection" in str(e) or "Max retries exceeded" in str(e):
                st.error("🔌 **Backend Connection Refused**")
                st.warning("The backend API is not responding. Please make sure the backend server is running.")
                st.info("💡 **How to fix:** Run `start_backend.bat` in the project root.")
                if st.button("🔄 Retry Connection"):
                    st.rerun()
            else:
                st.error(f"Error loading sessions: {e}")
        
        st.divider()
        
        # Documents section
        st.subheader("📄 Documents")
        
        try:
            documents = api_client.list_documents()
            
            if documents:
                for doc in documents:
                    status_emoji = {
                        "completed": "✅",
                        "processing": "⏳",
                        "pending": "⏸️",
                        "failed": "❌"
                    }.get(doc["embedding_status"], "❓")
                    
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.caption(f"{status_emoji} {doc['filename'][:25]}")
                    with col2:
                        if st.button("🗑️", key=f"del_doc_{doc['id']}"):
                            try:
                                api_client.delete_document(doc["id"])
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {e}")
            else:
                st.caption("No documents uploaded")
        
        except Exception as e:
            if not ("Connection" in str(e) or "Max retries exceeded" in str(e)):
                 st.error(f"Error loading documents: {e}")
