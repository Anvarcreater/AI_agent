"""
File upload component.
"""
import streamlit as st
from utils.api_client import APIClient
import tempfile
import os


def render_file_upload(api_client: APIClient):
    """
    Render file upload interface.
    
    Args:
        api_client: API client instance
    """
    st.title("📤 Upload Documents")
    
    st.markdown("""
    Upload documents to enable RAG (Retrieval-Augmented Generation) for context-aware responses.
    
    **Supported formats:**
    - PDF (.pdf)
    - Word Documents (.docx)
    - Text Files (.txt)
    - Excel Sheets (.xlsx)
    - Data Files (.csv, .json)
    - Markdown (.md)
    
    **Use cases:**
    - Requirements documents
    - Test Case files (for coverage analysis)
    - API specifications
    - UI/UX designs
    - Product documentation
    """)
    
    st.divider()
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "txt", "md", "xlsx", "csv", "json"],
        help="Upload documents for RAG processing"
    )
    
    if uploaded_file is not None:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info(f"📄 {uploaded_file.name} ({uploaded_file.size / 1024:.2f} KB)")
        
        with col2:
            if st.button("Upload", type="primary"):
                with st.spinner("Uploading and processing..."):
                    try:
                        # Save to temp file
                        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            tmp_path = tmp_file.name
                        
                        # Upload via API
                        result = api_client.upload_document(tmp_path)
                        
                        # Clean up temp file
                        os.unlink(tmp_path)
                        
                        st.success(f"✅ {uploaded_file.name} uploaded successfully!")
                        st.info("Document is being processed for RAG. This may take a few moments.")
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error uploading file: {e}")
    
    st.divider()
    
    # List uploaded documents
    st.subheader("📚 Uploaded Documents")
    
    try:
        documents = api_client.list_documents()
        
        if not documents:
            st.info("No documents uploaded yet.")
        else:
            for doc in documents:
                with st.expander(f"📄 {doc['filename']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Type:** {doc['file_type']}")
                        st.write(f"**Uploaded:** {doc['uploaded_at'][:10]}")
                    
                    with col2:
                        status_map = {
                            "completed": "✅ Completed",
                            "processing": "⏳ Processing",
                            "pending": "⏸️ Pending",
                            "failed": "❌ Failed"
                        }
                        st.write(f"**Status:** {status_map.get(doc['embedding_status'], '❓ Unknown')}")
                        st.write(f"**Chunks:** {doc['chunk_count']}")
                    
                    if st.button("🗑️ Delete", key=f"delete_doc_{doc['id']}"):
                        try:
                            api_client.delete_document(doc['id'])
                            st.success("Document deleted!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
    
    except Exception as e:
        if not ("Connection" in str(e) or "Max retries exceeded" in str(e)):
            st.error(f"Error loading documents: {e}")
