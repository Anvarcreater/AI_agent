# AI-Powered Software Testing Agent

An intelligent QA assistant that helps software testers and developers generate test cases, automation scripts, bug reports, and more using multiple AI models (OpenAI, Claude, Gemini) with RAG capabilities.

## 🚀 Features

- **Multi-Model AI Support**: Switch between OpenAI GPT-4, Anthropic Claude, and Google Gemini
- **RAG-Powered Context**: Upload documents (requirements, specs, APIs) for context-aware responses
- **Test Case Generation**: Generate comprehensive test cases for UI, API, regression, smoke, and edge cases
- **Automation Scripts**: Create ready-to-run scripts for Selenium, Playwright, Cypress, and API testing
- **Bug Report Drafting**: Generate detailed, professional bug reports
- **Test Data Generation**: Create realistic test data
- **Multiple Export Formats**: Export to Excel, CSV, JSON, and Markdown
- **Chat History**: Persistent chat sessions with full history
- **Secure API Key Storage**: Encrypted storage of API keys

## 📋 Prerequisites

- Python 3.9+
- API keys for at least one provider:
  - OpenAI API key
  - Anthropic API key
  - Google AI API key

## 🛠️ Installation

### Option 1: Local Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd ai_testing_agent
```

2. **Set up the backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env and set your configuration
```

4. **Run the backend**
```bash
uvicorn app.main:app --reload
```

The backend will be available at `http://localhost:8000`

5. **Set up the frontend** (in a new terminal)
```bash
cd frontend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

6. **Run the frontend**
```bash
streamlit run app.py
```

The frontend will be available at `http://localhost:8501`

### Option 2: Docker Setup

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:8501`

## 📖 Usage

### 1. Configure API Keys

1. Open the application at `http://localhost:8501`
2. Go to the **Settings** tab
3. Add your API keys for the providers you want to use
4. Click "Validate" to test the keys

### 2. Upload Documents (Optional)

1. Go to the **Upload Documents** tab
2. Upload requirements, specifications, or API documentation
3. Wait for processing to complete (status will show ✅)
4. Enable "Use RAG" in the chat interface

### 3. Start Testing!

**Example Prompts:**

- "Generate 10 test cases for a login feature with email and password"
- "Create a Selenium Python script to test user registration"
- "Generate API test cases for a POST /users endpoint"
- "Draft a bug report for a payment processing failure"
- "Generate test data for 20 users with realistic names and emails"
- "Create Playwright tests for an e-commerce checkout flow"

### 4. Export Results

1. After generating test cases or scripts, copy the content
2. Use the export functionality (coming in chat interface)
3. Choose your format: Excel, CSV, JSON, or Markdown

## 🏗️ Architecture

```
ai_testing_agent/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── routers/     # API routes
│   │   ├── services/    # Business logic
│   │   ├── ai_adapters/ # Multi-model adapters
│   │   └── rag/         # RAG pipeline
│   └── requirements.txt
├── frontend/            # Streamlit frontend
│   ├── components/      # UI components
│   ├── utils/          # Helper functions
│   └── app.py          # Main application
├── data/               # Data storage
│   ├── uploads/        # Uploaded documents
│   ├── exports/        # Generated exports
│   └── chroma_db/      # Vector database
└── prompts/            # Prompt templates
```

## 🔧 Configuration

### Environment Variables

Edit `backend/.env`:

```env
# Database
DATABASE_URL=sqlite+aiosqlite:///./data/ai_testing_agent.db

# Security
SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-encryption-key-here

# File Storage
UPLOAD_DIR=./data/uploads
EXPORT_DIR=./data/exports
MAX_UPLOAD_SIZE=10485760  # 10MB

# Vector Database
CHROMA_DB_PATH=./data/chroma_db

# Model Defaults
DEFAULT_MODEL_PROVIDER=openai
DEFAULT_MODEL_NAME=gpt-4o
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2000

# RAG Settings
RAG_ENABLED=True
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5
```

## 📊 API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🧪 Testing

```bash
cd backend
pytest tests/ -v --cov=app
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - see LICENSE file for details

## 🆘 Troubleshooting

### Backend won't start
- Check Python version (3.9+)
- Verify all dependencies are installed
- Check database permissions

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS settings in backend
- Verify API client URL in frontend

### RAG not working
- Ensure OpenAI API key is configured (used for embeddings)
- Check document upload status
- Verify ChromaDB directory permissions

### API key validation fails
- Double-check the API key is correct
- Ensure you have credits/quota with the provider
- Check network connectivity

## 📧 Support

For issues and questions:
- GitHub Issues: [Link]
- Documentation: [Link]
- Email: support@example.com

## 🙏 Acknowledgments

- OpenAI for GPT models
- Anthropic for Claude
- Google for Gemini
- ChromaDB for vector storage
- Streamlit for the UI framework
- FastAPI for the backend framework
