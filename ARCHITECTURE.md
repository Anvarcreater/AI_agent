# AI Testing Agent - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE                             │
│                     (Streamlit - Port 8501)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │ Chat Tab     │  │ Upload Tab   │  │ Settings Tab │              │
│  │ - Messages   │  │ - File Upload│  │ - API Keys   │              │
│  │ - Streaming  │  │ - Doc Status │  │ - Model Cfg  │              │
│  │ - Model Sel  │  │ - RAG Toggle │  │ - Export Fmt │              │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘              │
└─────────┼──────────────────┼──────────────────┼────────────────────┘
          │                  │                  │
          │    HTTP REST API (JSON)             │
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼────────────────────┐
│                      FASTAPI BACKEND                                │
│                      (Port 8000)                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    API LAYER (Routers)                        │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐         │  │
│  │  │  Chat   │  │ Export  │  │ Upload  │  │Settings │         │  │
│  │  │ Router  │  │ Router  │  │ Router  │  │ Router  │         │  │
│  │  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘         │  │
│  └───────┼────────────┼────────────┼────────────┼──────────────┘  │
│          │            │            │            │                  │
│  ┌───────▼────────────▼────────────▼────────────▼──────────────┐  │
│  │                   SERVICE LAYER                              │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │  │
│  │  │   Chat   │  │    AI    │  │  Export  │  │  Upload  │    │  │
│  │  │ Service  │  │ Service  │  │ Service  │  │ Service  │    │  │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘    │  │
│  └───────┼─────────────┼─────────────┼─────────────┼──────────┘  │
│          │             │             │             │              │
│  ┌───────▼─────────────▼─────────────▼─────────────▼──────────┐  │
│  │                    DATA ACCESS LAYER                         │  │
│  │  ┌──────────────────────────────────────────────────────┐   │  │
│  │  │              Database (SQLite + SQLAlchemy)          │   │  │
│  │  │  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐    │   │  │
│  │  │  │Sessions│  │Messages│  │Documents│  │API Keys│    │   │  │
│  │  │  └────────┘  └────────┘  └────────┘  └────────┘    │   │  │
│  │  └──────────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                   AI INTEGRATION LAYER                        │  │
│  │  ┌──────────────────────────────────────────────────────┐    │  │
│  │  │              Adapter Factory Pattern                  │    │  │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐           │    │  │
│  │  │  │  OpenAI  │  │  Claude  │  │  Gemini  │           │    │  │
│  │  │  │ Adapter  │  │ Adapter  │  │ Adapter  │           │    │  │
│  │  │  │          │  │          │  │          │           │    │  │
│  │  │  │ - Stream │  │ - Stream │  │ - Stream │           │    │  │
│  │  │  │ - Tokens │  │ - Tokens │  │ - Tokens │           │    │  │
│  │  │  │ - Validate│ │ - Validate│ │ - Validate│          │    │  │
│  │  │  └────┬─────┘  └────┬─────┘  └────┬─────┘           │    │  │
│  │  └───────┼─────────────┼─────────────┼──────────────────┘    │  │
│  └──────────┼─────────────┼─────────────┼───────────────────────┘  │
│             │             │             │                           │
│  ┌──────────▼─────────────▼─────────────▼───────────────────────┐  │
│  │                    RAG PIPELINE                               │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │  │
│  │  │  Document    │  │  Embedding   │  │   Vector     │       │  │
│  │  │  Processor   │  │   Service    │  │   Store      │       │  │
│  │  │              │  │              │  │  (ChromaDB)  │       │  │
│  │  │ - PDF        │  │ - OpenAI     │  │              │       │  │
│  │  │ - DOCX       │  │   Embed API  │  │ - Similarity │       │  │
│  │  │ - TXT/MD     │  │ - Batch      │  │   Search     │       │  │
│  │  │ - Chunking   │  │   Process    │  │ - Metadata   │       │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘       │  │
│  │                                                               │  │
│  │  ┌──────────────────────────────────────────────────────┐    │  │
│  │  │                   RAG Retriever                       │    │  │
│  │  │  - Query Embedding                                    │    │  │
│  │  │  - Top-K Retrieval                                    │    │  │
│  │  │  - Context Formatting                                 │    │  │
│  │  └──────────────────────────────────────────────────────┘    │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ External API Calls
                              │
┌─────────────────────────────▼─────────────────────────────────────┐
│                      EXTERNAL SERVICES                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │   OpenAI     │  │  Anthropic   │  │   Google     │            │
│  │   API        │  │   API        │  │   AI API     │            │
│  │              │  │              │  │              │            │
│  │ - GPT-4      │  │ - Claude 3.5 │  │ - Gemini Pro │            │
│  │ - Embeddings │  │ - Streaming  │  │ - Streaming  │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
└───────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### 1. Chat Message Flow

```
User Types Message
       │
       ▼
[Streamlit UI] ─────────────────────────────────────┐
       │                                             │
       │ POST /api/chat/message                     │
       ▼                                             │
[Chat Router]                                        │
       │                                             │
       │ Validate Session                            │
       ▼                                             │
[AI Service] ◄──────────────────────────────────────┘
       │
       ├─► [Get API Key] ──► [Decrypt] ──► API Key
       │
       ├─► [Get Conversation History] ──► [Database]
       │
       ├─► [RAG Enabled?]
       │        │
       │        ├─ Yes ──► [RAG Retriever]
       │        │              │
       │        │              ├─► [Generate Query Embedding]
       │        │              │
       │        │              ├─► [Search Vector Store]
       │        │              │
       │        │              └─► [Format Context]
       │        │
       │        └─ No ──► [Skip RAG]
       │
       ├─► [Create Adapter] ──► [OpenAI/Claude/Gemini]
       │
       ├─► [Build Messages Array]
       │        │
       │        ├─ System Prompt (optional)
       │        ├─ Conversation History
       │        └─ User Message + RAG Context
       │
       ▼
[Generate Response] ──► [Stream to User]
       │
       ├─► [Save User Message] ──► [Database]
       │
       └─► [Save AI Response] ──► [Database]
```

### 2. Document Upload & RAG Processing Flow

```
User Uploads File
       │
       ▼
[File Upload Component]
       │
       │ Validate (type, size)
       ▼
[Upload Router]
       │
       │ POST /api/upload/document
       ▼
[Upload Service]
       │
       ├─► [Save to Disk] ──► /data/uploads/
       │
       ├─► [Create DB Record] ──► [Database]
       │                              │
       │                              └─► Status: PENDING
       │
       └─► [Background Task] ──────────────────────┐
                                                    │
                                                    ▼
                                        [Process Document]
                                                    │
                                                    ├─► Update Status: PROCESSING
                                                    │
                                                    ├─► [Extract Text]
                                                    │        │
                                                    │        ├─ PDF ──► PyPDF2
                                                    │        ├─ DOCX ──► python-docx
                                                    │        └─ TXT/MD ──► Read
                                                    │
                                                    ├─► [Chunk Text]
                                                    │        │
                                                    │        └─► Semantic Chunks
                                                    │
                                                    ├─► [Generate Embeddings]
                                                    │        │
                                                    │        └─► OpenAI API (batch)
                                                    │
                                                    ├─► [Store in ChromaDB]
                                                    │        │
                                                    │        └─► With Metadata
                                                    │
                                                    └─► Update Status: COMPLETED
```

### 3. Export Flow

```
User Requests Export
       │
       ▼
[Export Component]
       │
       │ Select Format (Excel/CSV/JSON/MD)
       ▼
[Export Router]
       │
       │ POST /api/export/generate
       ▼
[Export Service]
       │
       ├─► [Excel Export]
       │        │
       │        ├─► Create Workbook
       │        ├─► Add Headers (styled)
       │        ├─► Add Data Rows
       │        ├─► Auto-adjust Columns
       │        └─► Save to /data/exports/
       │
       ├─► [CSV Export]
       │        │
       │        ├─► Create CSV Writer
       │        ├─► Write Headers
       │        ├─► Write Rows
       │        └─► Save to /data/exports/
       │
       ├─► [JSON Export]
       │        │
       │        ├─► Format JSON
       │        ├─► Pretty Print
       │        └─► Save to /data/exports/
       │
       └─► [Markdown Export]
                │
                ├─► Format as Markdown
                ├─► Add Headers/Tables
                └─► Save to /data/exports/
                
       ▼
[Return File] ──► [Download to User]
```

### 4. API Key Management Flow

```
User Enters API Key
       │
       ▼
[Settings Panel]
       │
       │ POST /api/settings/api-keys
       ▼
[Settings Router]
       │
       ├─► [Validate Provider]
       │
       ├─► [Encrypt Key]
       │        │
       │        └─► Fernet Encryption
       │
       ├─► [Check Existing]
       │        │
       │        ├─ Exists ──► Update
       │        └─ New ──► Create
       │
       └─► [Save to Database]
                │
                └─► Encrypted Key Stored

User Validates Key
       │
       ▼
[Settings Panel]
       │
       │ POST /api/settings/api-keys/{provider}/validate
       ▼
[Settings Router]
       │
       ├─► [Get Encrypted Key] ──► [Database]
       │
       ├─► [Decrypt Key]
       │
       ├─► [Create Adapter]
       │
       └─► [Test API Call]
                │
                ├─ Success ──► Return Valid
                └─ Failure ──► Return Invalid
```

## Component Interactions

### AI Service Integration

```
┌─────────────────────────────────────────────────────────┐
│                      AI Service                          │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │  get_api_key(provider)                           │   │
│  │    │                                              │   │
│  │    ├─► Query Database for API Key                │   │
│  │    ├─► Decrypt using Encryption Service          │   │
│  │    └─► Return Decrypted Key                      │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │  generate_response(...)                          │   │
│  │    │                                              │   │
│  │    ├─► Get API Key                               │   │
│  │    ├─► Create Adapter (Factory Pattern)          │   │
│  │    ├─► Get Conversation History                  │   │
│  │    ├─► RAG Context Retrieval (if enabled)        │   │
│  │    ├─► Build Messages Array                      │   │
│  │    ├─► Call Adapter.generate_response()          │   │
│  │    ├─► Stream Response Chunks                    │   │
│  │    ├─► Save User Message to DB                   │   │
│  │    └─► Save AI Response to DB                    │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### RAG Retriever Integration

```
┌─────────────────────────────────────────────────────────┐
│                    RAG Retriever                         │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │  retrieve_context(query, top_k)                  │   │
│  │    │                                              │   │
│  │    ├─► Generate Query Embedding                  │   │
│  │    │     │                                        │   │
│  │    │     └─► Embedding Service                   │   │
│  │    │           │                                  │   │
│  │    │           └─► OpenAI Embeddings API         │   │
│  │    │                                              │   │
│  │    ├─► Search Vector Store                       │   │
│  │    │     │                                        │   │
│  │    │     └─► ChromaDB.query()                    │   │
│  │    │           │                                  │   │
│  │    │           └─► Cosine Similarity Search      │   │
│  │    │                                              │   │
│  │    ├─► Retrieve Top-K Results                    │   │
│  │    │                                              │   │
│  │    └─► Format Context for Prompt                 │   │
│  │          │                                        │   │
│  │          └─► "### Relevant Context:\n..."        │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Security Layers                        │
│                                                          │
│  Layer 1: Input Validation                              │
│  ┌──────────────────────────────────────────────────┐   │
│  │ - File type validation                           │   │
│  │ - File size limits                               │   │
│  │ - Request body validation (Pydantic)             │   │
│  │ - Prompt injection detection                     │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  Layer 2: Authentication & Authorization                 │
│  ┌──────────────────────────────────────────────────┐   │
│  │ - API key validation                             │   │
│  │ - Session management                             │   │
│  │ - CORS configuration                             │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  Layer 3: Data Protection                               │
│  ┌──────────────────────────────────────────────────┐   │
│  │ - API key encryption (Fernet)                    │   │
│  │ - Secure key derivation (SHA-256)                │   │
│  │ - Environment variable protection                │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  Layer 4: Network Security                              │
│  ┌──────────────────────────────────────────────────┐   │
│  │ - HTTPS (production)                             │   │
│  │ - Rate limiting (future)                         │   │
│  │ - Request logging                                │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  Development Setup                       │
│                                                          │
│  Terminal 1:                Terminal 2:                 │
│  ┌──────────────┐            ┌──────────────┐          │
│  │   Backend    │            │   Frontend   │          │
│  │              │            │              │          │
│  │ uvicorn      │            │ streamlit    │          │
│  │ --reload     │            │ run app.py   │          │
│  │              │            │              │          │
│  │ Port 8000    │            │ Port 8501    │          │
│  └──────────────┘            └──────────────┘          │
│                                                          │
│  Data Storage:                                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │ /data/                                           │   │
│  │   ├─ ai_testing_agent.db (SQLite)               │   │
│  │   ├─ uploads/ (User documents)                  │   │
│  │   ├─ exports/ (Generated files)                 │   │
│  │   └─ chroma_db/ (Vector embeddings)             │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                  Docker Deployment                       │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │           Docker Compose                         │   │
│  │                                                  │   │
│  │  ┌────────────────┐    ┌────────────────┐      │   │
│  │  │   Backend      │    │   Frontend     │      │   │
│  │  │   Container    │    │   Container    │      │   │
│  │  │                │    │                │      │   │
│  │  │ FastAPI        │◄───┤ Streamlit      │      │   │
│  │  │ Port 8000      │    │ Port 8501      │      │   │
│  │  └────────┬───────┘    └────────────────┘      │   │
│  │           │                                     │   │
│  │           ▼                                     │   │
│  │  ┌────────────────┐                            │   │
│  │  │  Volume Mount  │                            │   │
│  │  │  ./data:/data  │                            │   │
│  │  └────────────────┘                            │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Technology Stack

```
Frontend:
  ├─ Streamlit 1.31.0
  ├─ Requests 2.31.0
  └─ Pandas 2.2.0

Backend:
  ├─ FastAPI 0.109.0
  ├─ Uvicorn 0.27.0
  ├─ SQLAlchemy 2.0.25
  ├─ Pydantic 2.5.3
  └─ Python-multipart 0.0.6

AI Integration:
  ├─ OpenAI 1.10.0
  ├─ Anthropic 0.18.0
  ├─ Google-GenerativeAI 0.3.2
  └─ Tiktoken 0.5.2

RAG Pipeline:
  ├─ ChromaDB 0.4.22
  ├─ LangChain 0.1.4
  ├─ PyPDF 4.0.1
  └─ Python-DOCX 1.1.0

Security:
  ├─ Cryptography 42.0.2
  └─ Python-Jose 3.3.0

Export:
  ├─ OpenPyXL 3.1.2
  └─ Pandas 2.2.0

Database:
  └─ SQLite (via aiosqlite 0.19.0)
```

---

**Architecture Version:** 1.0.0  
**Last Updated:** 2026-01-09  
**Status:** Production Ready ✅
