"""
Settings panel component.
"""
import streamlit as st
from utils.api_client import APIClient


def render_settings_panel(api_client: APIClient):
    """
    Render the settings panel.
    
    Args:
        api_client: API client instance
    """
    st.title("⚙️ Settings")
    
    # API Keys Section
    st.header("🔑 API Keys")
    st.info("API keys are encrypted and stored securely. They are never exposed in the UI.")
    
    # Show configured keys
    try:
        configured_keys = api_client.list_api_keys()
        
        if configured_keys:
            st.subheader("Configured Providers")
            for key in configured_keys:
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.text(f"✅ {key['provider'].upper()}")
                with col2:
                    if st.button("Validate", key=f"validate_{key['provider']}"):
                        with st.spinner("Validating..."):
                            try:
                                result = api_client.validate_api_key(key['provider'])
                                if result['valid']:
                                    st.success("Valid!")
                                else:
                                    st.error("Invalid!")
                            except Exception as e:
                                st.error(f"Error: {e}")
                with col3:
                    if st.button("Remove", key=f"remove_{key['provider']}"):
                        try:
                            api_client.delete_api_key(key['provider'])
                            st.success(f"Removed {key['provider']}")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
    except Exception as e:
        if not ("Connection" in str(e) or "Max retries exceeded" in str(e)):
            st.error(f"Error loading API keys: {e}")
    
    st.divider()
    
    # Add new API key
    st.subheader("Add New API Key")
    
    with st.form("api_key_form"):
        provider = st.selectbox(
            "Provider",
            ["openai", "claude", "gemini", "groq"],
            help="Select the AI provider"
        )
        
        api_key = st.text_input(
            "API Key",
            type="password",
            help="Enter your API key"
        )
        
        submitted = st.form_submit_button("Save API Key")
        
        if submitted:
            if not api_key:
                st.error("Please enter an API key")
            else:
                try:
                    api_client.save_api_key(provider, api_key)
                    st.success(f"API key for {provider} saved successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error saving API key: {e}")
    
    st.divider()
    
    # Model Settings
    st.header("🎛️ Model Settings")
    
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Higher values make output more random, lower values more deterministic"
    )
    st.session_state.temperature = temperature
    
    max_tokens = st.slider(
        "Max Tokens",
        min_value=500,
        max_value=16000,
        value=2000,
        step=100,
        help="Maximum number of tokens to generate"
    )
    st.session_state.max_tokens = max_tokens
    
    st.divider()
    
    # Export Settings
    st.header("📥 Export Settings")
    
    export_format = st.selectbox(
        "Default Export Format",
        ["excel", "csv", "json", "markdown"],
        help="Default format for exporting test artifacts"
    )
    st.session_state.export_format = export_format
    
    st.divider()
    
    # About
    st.header("ℹ️ About")
    st.markdown("""
    **AI Testing Agent** v1.0.0
    
    An intelligent QA assistant powered by multiple AI models.
    
    **Features:**
    - Multi-model AI support (OpenAI, Claude, Gemini)
    - RAG-powered context awareness
    - Test case generation
    - Automation script creation
    - Bug report drafting
    - Multiple export formats
    
    **Support:**
    - Documentation: [Link]
    - GitHub: [Link]
    - Issues: [Link]
    """)
