# AI Testing Agent - Quick Start Guide

## 🚀 5-Minute Quick Start

### Step 1: Run Setup
```bash
# Windows
setup.bat

# Linux/Mac
chmod +x setup.sh
./setup.sh
```

### Step 2: Configure Environment
Edit `backend/.env` and set:
```env
SECRET_KEY=your-random-secret-key-here
ENCRYPTION_KEY=your-random-encryption-key-here
```

**Generate secure keys:**
```python
import secrets
print("SECRET_KEY:", secrets.token_urlsafe(32))
print("ENCRYPTION_KEY:", secrets.token_urlsafe(32))
```

### Step 3: Start Backend
```bash
# Windows
start_backend.bat

# Linux/Mac
./start_backend.sh
```

Backend will run at: `http://localhost:8000`

### Step 4: Start Frontend (New Terminal)
```bash
# Windows
start_frontend.bat

# Linux/Mac
./start_frontend.sh
```

Frontend will run at: `http://localhost:8501`

### Step 5: Configure API Keys

1. Open `http://localhost:8501`
2. Go to **Settings** tab
3. Add at least one API key:
   - **OpenAI**: Get from https://platform.openai.com/api-keys
   - **Anthropic**: Get from https://console.anthropic.com/
   - **Google**: Get from https://makersuite.google.com/app/apikey

### Step 6: Start Testing!

Try these example prompts:

**Generate Test Cases:**
```
Generate 10 test cases for a login feature with email and password fields
```

**Create Automation Script:**
```
Create a Selenium Python script to test user registration with:
- First name, Last name, Email, Password fields
- Submit button
- Success message verification
```

**Draft Bug Report:**
```
Draft a bug report for: When clicking "Submit" on the contact form,
the page refreshes but no confirmation message appears
```

## 📊 Features Overview

### ✅ What You Can Do

1. **Test Case Generation**
   - UI test cases
   - API test cases
   - Regression tests
   - Smoke tests
   - Edge cases

2. **Automation Scripts**
   - Selenium (Python)
   - Playwright (Python/JS)
   - Cypress (JS)
   - API tests (PyTest)

3. **Bug Reports**
   - Structured format
   - Severity classification
   - Reproduction steps

4. **Test Data**
   - Realistic data generation
   - Multiple formats
   - Customizable fields

5. **RAG Integration**
   - Upload requirements
   - Upload API specs
   - Context-aware responses

6. **Export Options**
   - Excel (.xlsx)
   - CSV (.csv)
   - JSON (.json)
   - Markdown (.md)

## 🎯 Usage Tips

### For Best Results:

1. **Be Specific**: Provide detailed requirements
   - ❌ "Generate test cases for login"
   - ✅ "Generate 15 test cases for login with email/password, including validation, error handling, and edge cases"

2. **Use RAG**: Upload your documents
   - Requirements documents
   - API specifications
   - UI mockups (as PDFs)

3. **Iterate**: Refine your prompts
   - Ask for modifications
   - Request specific formats
   - Add more details

4. **Export**: Save your work
   - Copy generated content
   - Use export functionality
   - Organize by project

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Kill the process if needed
taskkill /PID <PID> /F
```

### Frontend won't start
```bash
# Check if port 8501 is in use
netstat -ano | findstr :8501

# Kill the process if needed
taskkill /PID <PID> /F
```

### API key validation fails
- Verify the key is correct
- Check you have credits/quota
- Ensure internet connection

### RAG not working
- Ensure OpenAI API key is configured
- Check document upload status (should show ✅)
- Enable "Use RAG" toggle in chat

## 📚 Example Workflows

### Workflow 1: Generate Test Suite
1. Upload requirements document
2. Ask: "Generate comprehensive test cases based on the uploaded requirements"
3. Review and refine
4. Export to Excel

### Workflow 2: Create Automation Framework
1. Ask: "Create a Selenium Page Object Model structure for login, registration, and dashboard pages"
2. Get base framework
3. Ask: "Now generate test cases using this framework"
4. Export scripts

### Workflow 3: Bug Triage
1. Describe the bug
2. Ask: "Draft a detailed bug report for this issue"
3. Get structured report
4. Copy to your bug tracker

## 🎓 Learning Resources

### Sample Prompts
See `SAMPLE_PROMPTS.md` for 50+ example prompts

### API Documentation
Visit `http://localhost:8000/docs` for full API reference

### Architecture
See `README.md` for system architecture details

## 💡 Pro Tips

1. **Chain Prompts**: Build on previous responses
   ```
   User: "Generate test cases for login"
   AI: [generates test cases]
   User: "Now create Selenium scripts for the first 5 test cases"
   ```

2. **Use Templates**: Create reusable prompt templates
   ```
   "Generate [NUMBER] [TYPE] test cases for [FEATURE] including [REQUIREMENTS]"
   ```

3. **Combine Models**: Try different AI models for different tasks
   - GPT-4: Complex reasoning, detailed explanations
   - Claude: Long context, structured outputs
   - Gemini: Fast responses, creative solutions

4. **Organize Sessions**: Create separate chats for different projects
   - Project A - Test Cases
   - Project A - Automation
   - Project B - Bug Reports

## 🚨 Important Notes

- **API Costs**: AI model usage incurs costs based on tokens used
- **Data Privacy**: Don't upload sensitive/confidential data
- **API Keys**: Keep your API keys secure, never share them
- **Rate Limits**: Be aware of provider rate limits

## ✨ Next Steps

1. Explore all features
2. Upload your project documents
3. Generate your first test suite
4. Export and integrate with your workflow
5. Provide feedback for improvements

---

**Need Help?** Check the full README.md or create an issue on GitHub.
