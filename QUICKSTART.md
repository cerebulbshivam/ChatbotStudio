# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies (First Time Only)

**Option A: Using Setup Script (Windows)**
```bash
setup.bat
```

**Option B: Manual Installation**
```bash
# Create virtual environment
python -m venv venv

# Activate environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install packages
pip install -r requirements.txt
```

### Step 2: Configure API Key

The `.env` file is already created with your GROQ API key. If you need to change it:

```bash
# Edit .env file
GROQ_API_KEY=your_api_key_here
```

### Step 3: Start the Server

```bash
# Option A: Using batch file
run.bat

# Option B: Direct command
python main.py
```

The server will start at `http://localhost:8000`

### Step 4: Access the API Documentation

Open your browser and go to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Step 5: Create Your First Chatbot

**Using the API (via browser at /docs):**
1. Go to http://localhost:8000/docs
2. Click on `POST /api/chatbots/`
3. Click "Try it out"
4. Enter:
```json
{
  "name": "My First Bot",
  "description": "A test chatbot"
}
```
5. Click "Execute"
6. **Save the `bot_id`** from the response!

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/chatbots/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My First Bot",
    "description": "A test chatbot"
  }'
```

### Step 6: Upload Knowledge Base Documents

**Via API Documentation:**
1. Go to `POST /api/documents/{chatbot_id}/upload`
2. Enter your chatbot_id
3. Click "Try it out"
4. Choose a file (PDF, DOCX, CSV, etc.)
5. Click "Execute"

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/documents/1/upload" \
  -F "file=@your_document.pdf"
```

### Step 7: Chat with Your Bot

**Via API Documentation:**
1. Go to `POST /api/chat/`
2. Click "Try it out"
3. Enter:
```json
{
  "bot_id": "your-bot-id-here",
  "message": "Hello! What can you help me with?"
}
```
4. Click "Execute"

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "bot_id": "your-bot-id",
    "message": "Hello!",
    "session_id": "test-session"
  }'
```

### Step 8: Test with Example Script

Run the provided example script:
```bash
python example_usage.py
```

This will:
- Create a demo chatbot
- Upload sample knowledge
- Ask several test questions
- Show you the responses

## 📝 What's Next?

### Integrate on a Website

1. Open `widget.html`
2. Replace `YOUR_BOT_ID_HERE` with your actual bot_id
3. Copy the widget code to your website
4. Done!

### Add More Data Sources

**Upload More Documents:**
- PDFs, Word docs, Excel sheets, CSV files
- JSON data files
- Plain text files

**Add Website Content:**
```bash
curl -X POST "http://localhost:8000/api/documents/1/website" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/help"}'
```

### Manage Multiple Chatbots

Each client/project can have its own chatbot:
```bash
# Create chatbot for Client A
curl -X POST "http://localhost:8000/api/chatbots/" \
  -d '{"name": "Client A Support", "description": "..."}'

# Create chatbot for Client B
curl -X POST "http://localhost:8000/api/chatbots/" \
  -d '{"name": "Client B Support", "description": "..."}'
```

Each chatbot has its own isolated knowledge base!

## 🔧 Common Commands

```bash
# Start server
python main.py

# Run example
python example_usage.py

# List all chatbots
curl http://localhost:8000/api/chatbots/

# Get chatbot stats
curl http://localhost:8000/api/chatbots/1/stats

# Health check
curl http://localhost:8000/health
```

## ❓ Troubleshooting

**Server won't start?**
- Make sure virtual environment is activated
- Check if port 8000 is available
- Verify GROQ_API_KEY in .env file

**Documents not processing?**
- Wait a few seconds after upload
- Check document status via API
- Verify file format is supported

**No relevant answers?**
- Upload more documents to knowledge base
- Check if documents were processed successfully
- Lower SIMILARITY_THRESHOLD in .env

## 📚 Learn More

- **Full Documentation**: README.md
- **Technology Stack**: TECH_STACK.md
- **Integration Guide**: INTEGRATION_GUIDE.md
- **API Documentation**: http://localhost:8000/docs

## 🎯 Quick Tips

1. **Upload diverse content** - More documents = Better answers
2. **Test your chatbot** - Use example_usage.py to verify
3. **Monitor stats** - Check `/stats` endpoint for knowledge base info
4. **Unique sessions** - Use different session_ids for different users
5. **Backup your data** - The `data/` folder contains all uploaded files and vectors

Happy chatting! 🤖
