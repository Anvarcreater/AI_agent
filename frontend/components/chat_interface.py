"""
Chat interface component.
"""
import streamlit as st
import re
import json
from utils.api_client import APIClient


def process_export_tags(content: str, api_client: APIClient, is_final: bool = True) -> str:
    """
    Process <EXPORT_DATA> tags in content and replace them with internal download markers.
    The markers look like: [DOWNLOAD_BUTTON:Label|URL|Format]
    """
    if '<EXPORT_DATA' not in content.upper():
        return content
        
    # Case-insensitive tag matching using backreference for closing tag
    tag_pattern = re.compile(r'<(EXPORT_DATA)\s*([^>]*)>(.*?)</\1>', re.DOTALL | re.IGNORECASE)
    replacements = []
    
    # Check for unclosed tags (truncation) - upper case for check
    if is_final and '</EXPORT_DATA>' not in content.upper() and '<EXPORT_DATA' in content.upper():
        tag_start = content.upper().find('<EXPORT_DATA')
        truncation_msg = """
<div style="padding: 15px; background-color: #fff3cd; border-radius: 0.5rem; border: 1px solid #ffeeba; color: #856404; margin: 10px 0;">
    <strong>⚠️ Export Truncated</strong><br>
    The export could not be completed due to response length limits. 
    Please retry export, reduce dataset size, or export in smaller batches.
</div>
"""
        return content[:tag_start] + truncation_msg

    for match in tag_pattern.finditer(content):
        attrs_str = match.group(2)
        json_content = match.group(3)
        
        def get_attr(s, name):
            # Handle potential spaces around = and quotes
            m = re.search(fr'{name}\s*=\s*["\']([^"\']*)["\']', s, re.IGNORECASE)
            return m.group(1) if m else None

        fmt = get_attr(attrs_str, "format") or "excel"
        filename = get_attr(attrs_str, "filename") or "export"
        
        try:
            # Robust JSON extraction: look for the first '{' and last '}'
            start_idx = json_content.find('{')
            end_idx = json_content.rfind('}')
            
            if start_idx != -1 and end_idx != -1:
                cleaned_json = json_content[start_idx:end_idx+1]
            else:
                cleaned_json = json_content.strip().replace("```json", "").replace("```", "").strip()
            
            raw_data = json.loads(cleaned_json)
            
            # Handle Compact Format
            if isinstance(raw_data, dict) and "columns" in raw_data and "data" in raw_data:
                columns = raw_data["columns"]
                rows = raw_data["data"]
                data = [dict(zip(columns, row)) for row in rows]
            else:
                data = raw_data
            
            # Generate export (Cached in Streamlit session to avoid multiple calls)
            export_key = f"export_{hash(cleaned_json)}_{fmt}"
            if export_key not in st.session_state:
                result = api_client.generate_export(data, format=fmt, export_type=filename)
                st.session_state[export_key] = result.get("download_url")
                    
            download_url = st.session_state[export_key]
            
            # New Marker format for internal rendering
            # We use a unique separator | that likely won't be in the label or URL
            label = f"📥 Download {filename.replace('_', ' ').title()} ({fmt.upper()})"
            marker = f"[DOWNLOAD_BUTTON:{label}|{download_url}|{fmt}]"
            
            replacements.append((match.start(), match.end(), f"\n{marker}\n"))
            
        except Exception as e:
            replacements.append((match.start(), match.end(), f"\n\n🚨 **Export Error**: {str(e)}\n\n"))

    processed_content = content
    # Sort backwards to replace without affecting indices
    for start, end, text in sorted(replacements, key=lambda x: x[0], reverse=True):
        processed_content = processed_content[:start] + text + processed_content[end:]
        
    return processed_content


def render_message_content(content: str):
    """
    Renders message content, parsing internal markers into Streamlit components.
    """
    if "[DOWNLOAD_BUTTON:" not in content:
        st.markdown(content, unsafe_allow_html=True)
        return

    # Split content by markers to render markdown and buttons sequentially
    # Marker format: [DOWNLOAD_BUTTON:Label|URL|Format]
    parts = re.split(r'(\[DOWNLOAD_BUTTON:[^\]]+\])', content)
    
    for part in parts:
        if part.startswith("[DOWNLOAD_BUTTON:") and part.endswith("]"):
            try:
                # Extract inner content
                inner = part[17:-1]
                label, url, fmt = inner.split('|')
                
                # Render native streamlit button
                st.link_button(label, url, use_container_width=False, type="primary")
            except Exception as e:
                st.error(f"Error rendering download button: {e}")
        elif part.strip():
            st.markdown(part, unsafe_allow_html=True)


def render_chat_interface(api_client: APIClient):
    """
    Render the main chat interface.
    
    Args:
        api_client: API client instance
    """
    # Check if we have a current session
    if not st.session_state.get("current_session_id"):
        st.info("👈 Create a new chat or select an existing one from the sidebar to get started!")
        
        # Show quick start guide
        st.markdown("""
        ## 🚀 Quick Start Guide
        
        ### 1️⃣ Configure API Keys
        Go to **Settings** (in the sidebar below) and add your API keys.
        
        ### 2️⃣ Upload Documents (Optional)
        Upload requirements or specs to enable RAG.
        
        ### 3️⃣ Start Testing!
        Ask for test cases, automation scripts, or bug reports.
        """)
        return
    
    # Initialize editing state
    if "editing_msg_id" not in st.session_state:
        st.session_state.editing_msg_id = None
        st.session_state.editing_text = ""

    # Display chat messages
    for idx, message in enumerate(st.session_state.messages):
        role = message["role"]
        content = message["content"]
        images = message.get("images")
        msg_id = message.get("id")
        
        with st.chat_message(role):
            # Display content
            if role == "assistant":
                # Process export tags for history messages
                processed_content = process_export_tags(content, api_client)
                render_message_content(processed_content)
                
                # Check if content looks like test cases but no export tag exists
                if ("Test Case" in content or "TC0" in content) and "<EXPORT_DATA" not in content:
                    if st.button("📊 Quick Export to Excel", key=f"quick_exp_{idx}"):
                        st.info("Attempting to extract data for export...")
                        st.session_state.temp_prompt = "Please export the test cases you just generated into an Excel file using the EXPORT_DATA tag."
                        st.rerun()
            else:
                st.markdown(content)
                if images:
                    cols = st.columns(len(images))
                    for i, img_data in enumerate(images):
                        with cols[i]:
                            st.image(img_data, width=150)
            
            # Action Buttons (Only for saved messages)
            if msg_id:
                cols = st.columns([1, 1, 15]) # Tiny columns for buttons
                with cols[0]:
                    if st.button("🗑️", key=f"del_{msg_id}", help="Delete message"):
                        api_client.delete_message(msg_id)
                        # Remove from local state and rerun
                        st.session_state.messages.pop(idx)
                        st.rerun()
                
                if role == "user":
                    with cols[1]:
                        if st.button("✏️", key=f"edit_{msg_id}", help="Edit message"):
                            st.session_state.editing_msg_id = msg_id
                            st.session_state.editing_text = content
                            st.rerun()

    # Image & File upload section (Only show if not editing)
    # CRITICAL FIX: Store images in session state to persist across rerenders
    if "uploaded_images_temp" not in st.session_state:
        st.session_state.uploaded_images_temp = []
    
    doc_success_msgs = []
    if not st.session_state.editing_msg_id:
        with st.expander("📁 Add Images / Files (Requirements, Test Cases, UI)", expanded=False):
            uploaded_files = st.file_uploader(
                "Upload images or documents for analysis",
                type=["png", "jpg", "jpeg", "pdf", "docx", "xlsx", "csv", "json", "txt"],
                accept_multiple_files=True,
                key="chat_file_upload"
            )
            
            if uploaded_files:
                import base64
                import tempfile
                import os
                
                # Clear previous images when new files are uploaded
                st.session_state.uploaded_images_temp = []
                
                for file in uploaded_files:
                    file_ext = file.name.split('.')[-1].lower()
                    if file_ext in ["png", "jpg", "jpeg"]:
                        file.seek(0)
                        b64_encoded = base64.b64encode(file.read()).decode('utf-8')
                        mime_type = file.type
                        st.session_state.uploaded_images_temp.append(f"data:{mime_type};base64,{b64_encoded}")
                        st.success(f"✅ Image ready: {file.name}")
                    else:
                        # Document/Spreadsheet - Upload to RAG
                        # check if already uploaded in this session to avoid duplicates
                        session_upload_key = f"uploaded_{file.name}_{file.size}"
                        if session_upload_key not in st.session_state:
                            with st.spinner(f"Uploading {file.name} to knowledge base..."):
                                try:
                                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_ext}") as tmp:
                                        tmp.write(file.getvalue())
                                        tmp_path = tmp.name
                                    
                                    api_client.upload_document(tmp_path)
                                    os.unlink(tmp_path)
                                    st.session_state[session_upload_key] = True
                                    doc_success_msgs.append(f"✅ Indexed: {file.name}")
                                except Exception as e:
                                    st.error(f"Failed to upload {file.name}: {e}")
                
                for msg in doc_success_msgs:
                    st.toast(msg)
            
            # Show currently loaded images
            if st.session_state.uploaded_images_temp:
                st.info(f"📸 {len(st.session_state.uploaded_images_temp)} image(s) ready for analysis")
                if st.button("🗑️ Clear Images"):
                    st.session_state.uploaded_images_temp = []
                    st.rerun()

        with st.expander("🔗 Analyze Web Page URL", expanded=False):
            analysis_url = st.text_input(
                "Enter URL for test case generation",
                placeholder="https://example.com/login",
                key="analysis_url"
            )
            if analysis_url:
                st.info(f"🔍 Agent will analyze {analysis_url} along with your request.")

    # Chat Input / Edit Mode
    if st.session_state.editing_msg_id:
        st.info("✏️ Editing message... (Canceling or Updating will regenerate the conversation from here)")
        new_text = st.text_area("Edit your message:", value=st.session_state.editing_text, height=100)
        
        col1, col2 = st.columns([1, 6])
        with col1:
            if st.button("Update"):
                # "Soft Delete + Append" Strategy
                # 1. Delete the old message (and implicitly the response if I loop, but backend handles single delete)
                # Check backend implementation: delete_message deletes ONE message.
                # Logic: The user wants to replace THIS message and get a NEW response.
                # We should delete the old user message. The subsequent AI response will remain "orphan" or also be deleted?
                # Ideally delete the AI response too to keep history clean.
                # Finding the AI response following this message:
                try:
                    # Find index of editing message in current list
                    edit_idx = -1
                    for i, m in enumerate(st.session_state.messages):
                        if m.get("id") == st.session_state.editing_msg_id:
                            edit_idx = i
                            break
                    
                    if edit_idx != -1:
                        # Delete the user message
                        api_client.delete_message(st.session_state.editing_msg_id)
                        
                        # Check if next message is assistant and delete it too
                        if edit_idx + 1 < len(st.session_state.messages):
                            next_msg = st.session_state.messages[edit_idx + 1]
                            if next_msg["role"] == "assistant" and next_msg.get("id"):
                                api_client.delete_message(next_msg["id"])
                    
                    # Now send the NEW message
                    # We reset local state to ensure clean slate? 
                    # Actually, we should just reload all remaining messages first?
                    # Simpler: Just trigger the "send" logic with the new text.
                    # But "send" logic appends. That's what we want (Edit = Delete + Append New).
                    
                    # Clear edit state
                    st.session_state.editing_msg_id = None
                    st.session_state.editing_text = ""
                    
                    # Trigger send by setting a temporary variable that the next rerun picks up?
                    # Or just call the send logic here?
                    # Calling logic here is better but complicates render flow (we are inside columns).
                    # We will set a session state flag to "send_payload" and rerun.
                    st.session_state.temp_prompt = new_text
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error updating: {e}")

        with col2:
            if st.button("Cancel"):
                st.session_state.editing_msg_id = None
                st.session_state.editing_text = ""
                st.rerun()

    else:
        # Standard Chat Input
        # Check if we have a temp_prompt from edit
        pre_prompt = st.session_state.get("temp_prompt")
        
        # If we have a pre_prompt, we force it through. 
        # But st.chat_input can't be set.
        # So if pre_prompt exists, we assume user submitted it.
        
        prompt = st.chat_input("Ask me anything about testing...")
        
        if pre_prompt:
            prompt = pre_prompt
            del st.session_state.temp_prompt
            
        if prompt:
            # Add user message to chat with images
            user_msg = {"role": "user", "content": prompt}
            if st.session_state.uploaded_images_temp:
                user_msg["images"] = st.session_state.uploaded_images_temp
                
            st.session_state.messages.append(user_msg)
            
            # Display user message immediately
            with st.chat_message("user"):
                st.markdown(prompt)
                if st.session_state.uploaded_images_temp:
                     cols = st.columns(len(st.session_state.uploaded_images_temp))
                     for idx, img_data in enumerate(st.session_state.uploaded_images_temp):
                         with cols[idx]:
                             st.image(img_data, width=150)
            
            # Get AI response
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response = ""
                
                # Get the analysis URL from session state
                url_to_analyze = st.session_state.get("analysis_url")
                
                try:
                    if url_to_analyze:
                        st.status(f"🌐 Analyzing {url_to_analyze}...", state="running")
                        
                    # Stream the response
                    for chunk in api_client.send_message(
                        session_id=st.session_state.current_session_id,
                        message=prompt,
                        provider=st.session_state.get("selected_provider"),
                        model=st.session_state.get("selected_model"),
                        temperature=st.session_state.get("temperature", 0.7),
                        max_tokens=st.session_state.get("max_tokens", 2000),
                        use_rag=st.session_state.get("use_rag", True),
                        images=st.session_state.uploaded_images_temp if st.session_state.uploaded_images_temp else None,
                        url=url_to_analyze if url_to_analyze else None
                    ):
                        full_response += chunk
                        
                        # Improved Streaming Masking
                        display_response = full_response
                        
                        # Check for error prefixes - robust detection for all error types
                        # Backend yields: "Error:", "Error generating response:", "❌ OpenAI API Error:", etc.
                        is_error = (
                            full_response.strip().startswith(("Error", "❌", "🚨")) or
                            "error:" in full_response.lower()[:150]
                        )
                        
                        if is_error:
                            message_placeholder.error(full_response)
                        elif '<EXPORT_DATA' in full_response:
                            # Use a persistent mask for everything from the first tag start to the end of the current response
                            # This prevents raw JSON from flickering in the UI during streaming
                            first_tag_pos = full_response.find('<EXPORT_DATA')
                            if '</EXPORT_DATA>' not in full_response[first_tag_pos:]:
                                display_response = full_response[:first_tag_pos] + "\n\n🔄 *Generating export data...*"
                                message_placeholder.markdown(display_response + "▌", unsafe_allow_html=True)
                            else:
                                # Process all closed tags in the stream
                                display_response = process_export_tags(full_response, api_client, is_final=False)
                                # We can't easily use render_message_content for streaming chunks because it renders full blocks
                                # For streaming, st.markdown with HTML was better, but since we are moving away from it,
                                # let's just show markdown for now in stream and final render will be proper.
                                message_placeholder.markdown(display_response + "▌", unsafe_allow_html=True)
                        else:
                            message_placeholder.markdown(display_response + "▌", unsafe_allow_html=True)
                    
                    # Final processing - robust error detection
                    is_error = (
                        full_response.strip().startswith(("Error", "❌", "🚨")) or
                        "error:" in full_response.lower()[:150]
                    )
                    
                    if is_error:
                        # CRITICAL FIX: Do NOT rerun on error. Keep the error visible.
                        # Do NOT clear uploaded images so user can retry.
                        message_placeholder.error(full_response)
                        st.error("⚠️ Transmission stopped due to error. Please check your settings or try again.")
                        
                        # Add a manual retry button
                        if st.button("🔄 Retry", key="retry_btn"):
                            st.rerun()
                            
                    else:
                        final_processed = process_export_tags(full_response, api_client)
                        with message_placeholder.container():
                            render_message_content(final_processed)
                    
                        # Force reload to get IDs and scroll - ONLY ON SUCCESS
                        st.session_state.messages = api_client.get_messages(st.session_state.current_session_id)
                        
                        # Clear uploaded images after successful send
                        st.session_state.uploaded_images_temp = []
                        
                        st.rerun()
                
                except Exception as e:
                    st.error(f"Error: {e}")
                    st.info("Make sure the backend is running and API keys are configured.")
                    # Do not rerun here either


def render_model_selector():
    """Render model selection controls."""
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        st.selectbox(
            "AI Provider",
            ["openai", "claude", "gemini", "groq"],
            key="selected_provider"
        )
    
    with col2:
        # Model options based on provider
        model_options = {
            "openai": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"],
            "claude": ["claude-3-5-sonnet-20241022"],
            "gemini": ["gemini-1.5-pro", "gemini-1.5-flash"],
            "groq": [
                "meta-llama/llama-4-scout-17b-16e-instruct", # Vision Model
                "llama-3.3-70b-versatile",  # Text-only
                "openai/gpt-oss-120b",  # Text-only
            ]
        }
        
        st.selectbox(
            "Model",
            model_options.get(st.session_state.get("selected_provider", "openai"), ["gpt-4o"]),
            key="selected_model"
        )
    
    with col3:
        st.checkbox("Use RAG", value=True, key="use_rag")
