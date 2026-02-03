"""
Main Streamlit application for AI Testing Agent.
"""
import streamlit as st
from utils.api_client import APIClient
from components.sidebar import render_sidebar
from components.chat_interface import render_chat_interface, render_model_selector
from components.settings_panel import render_settings_panel
from components.file_upload import render_file_upload

# Page configuration
st.set_page_config(
    page_title="AI Testing Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None

if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient(base_url="http://localhost:8000")

if "selected_provider" not in st.session_state:
    st.session_state.selected_provider = "openai"

if "selected_model" not in st.session_state:
    st.session_state.selected_model = "gpt-4o"

if "temperature" not in st.session_state:
    st.session_state.temperature = 0.7

if "max_tokens" not in st.session_state:
    st.session_state.max_tokens = 8000

if "use_rag" not in st.session_state:
    st.session_state.use_rag = True

if "export_format" not in st.session_state:
    st.session_state.export_format = "excel"

# Get API client
api_client = st.session_state.api_client

# Render sidebar
render_sidebar(api_client)

# Main content area
# Add tabs for different sections
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📤 Upload Documents", "⚙️ Settings"])

with tab1:
    # Model selector at the top
    render_model_selector()
    st.divider()
    
    # Chat interface
    render_chat_interface(api_client)

with tab2:
    render_file_upload(api_client)

with tab3:
    render_settings_panel(api_client)

# Footer
st.divider()
st.caption("AI Testing Agent v1.0.0 | Powered by OpenAI, Anthropic, and Google")
