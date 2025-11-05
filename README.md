# CEREBULB AI Chatbot Studio

> **Full-Stack AI Platform for Creating, Training & Deploying Custom Chatbots**
>
> Built by **CEREBULB India Pvt. Ltd.** | Created by **Shivam Jayswal**

## 🚀 Overview

**CEREBULB AI Chatbot Studio** is a comprehensive, production-ready platform that enables you to create, train, and deploy custom AI chatbots with individual knowledge bases using RAG (Retrieval-Augmented Generation).

Each chatbot operates independently with its own isolated knowledge base, custom LLM configuration, and unique personality - perfect for multi-client SaaS deployments or enterprise AI solutions.

### ✨ Key Features

### ✨ Key Features

- 🏗️ **Multi-Tenant Architecture** - Each chatbot has isolated knowledge bases and configurations
- 🤖 **Multiple LLM Providers** - GROQ, OpenAI, Ollama, Mistral, Anthropic support
- 📚 **Flexible Training** - Upload PDF, DOCX, CSV, XLSX, JSON, TXT files or crawl websites
- 💬 **Interactive Chat Playground** - Test bots with real-time conversation interface
- 🎨 **Modern Web Dashboard** - Beautiful Next.js 14 frontend with TypeScript
- 🔐 **JWT Authentication** - Secure user registration and login system
- 📊 **Analytics Dashboard** - Track performance, queries, and bot metrics
- 🚀 **Easy Deployment** - Embed anywhere with simple script tag
- 🌍 **Website Crawler** - Automatically extract and index web content
- ⚙️ **Customizable** - Fine-tune temperature, tokens, and system prompts per bot

## 🏗️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Production-grade database
- **SQLAlchemy** - Database ORM
- **LangChain** - LLM orchestration
- **FAISS/Qdrant** - Vector databases
- **SentenceTransformers** - Embeddings
- **BeautifulSoup4** - Web scraping

### Frontend
- **Next.js 14** - React App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS
- **Zustand** - State management
- **Axios** - API client
- **Lucide Icons** - Icon library

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Qdrant** - Production vector store

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **PostgreSQL** (optional, for production)
- **Docker & Docker Compose** (optional)

### Option 1: Docker Compose (Recommended)

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd IntelliChatBot

# 2. Create environment file
cp .env.example .env
# Edit .env and add your API keys

# 3. Start all services
docker-compose up -d

# Access the application:
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

#### Backend Setup

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
cp .env.example .env
# Add your GROQ_API_KEY (required)
# Optionally add OPENAI_API_KEY, etc.

# 5. Run backend
python main.py
```

Backend runs on http://localhost:8000

#### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Create .env.local
cp .env.example .env.local

# 4. Run frontend
npm run dev
```

Frontend runs on http://localhost:3000

### Option 3: Quick Start (Windows)

```bash
# Run the interactive startup menu
START.bat

# Or use setup script
setup-windows.bat
```

## 🎯 Usage Guide

## 🎯 Usage Guide

### 1. Register & Login

1. Navigate to http://localhost:3000
2. Click "Sign up" to create an account
3. Login with your credentials

### 2. Create Your First Chatbot

1. Click **"Create New Bot"** from the dashboard
2. **Step 1: Basic Info**
   - Enter chatbot name (e.g., "Customer Support Bot")
   - Add description
3. **Step 2: Select LLM**
   - Choose provider (GROQ, OpenAI, etc.)
   - Select model (e.g., llama-3.1-8b-instant)
4. **Step 3: Configure**
   - Set system prompt (personality)
   - Adjust temperature (creativity)
   - Set max tokens
5. Click **"Create Chatbot"**

### 3. Train Your Chatbot

1. Go to **"Train Data"** page
2. Select your chatbot
3. **Upload Documents**:
   - Drag & drop or browse files
   - Supported: PDF, DOCX, CSV, XLSX, JSON, TXT
4. **Or Crawl Website**:
   - Enter URL
   - Enable "Crawl Entire Website" for full site indexing
   - Set max pages (1-200)
   - Click "Crawl Website"

### 4. Test in Chat Playground

1. Go to **"Chat Playground"**
2. Select your chatbot
3. Type messages and get AI responses
4. Toggle "Show Context" to see retrieved knowledge chunks

### 5. Deploy Your Chatbot

1. Go to **"Deploy"** page
2. Select your chatbot
3. Copy the **HTML embed code**:
   ```html
   <script>
     window.CEREBULB_CONFIG = {
       botId: "your-bot-id",
       apiUrl: "http://localhost:8000",
       position: "bottom-right"
     };
   </script>
   <script src="http://localhost:8000/static/js/widget.js" defer></script>
   ```
4. Paste into your website's HTML (before `</body>`)

### 6. Manage Settings

1. Go to **"Settings"**
2. Select chatbot to configure
3. Update:
   - Name, description
   - System prompt
   - LLM provider/model
   - Temperature & max tokens
   - Active/inactive status
4. Click **"Save Changes"**

## 📡 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### Chatbot Management
- `POST /api/chatbots/` - Create chatbot
- `GET /api/chatbots/` - List all chatbots
- `GET /api/chatbots/{bot_id}` - Get chatbot details
- `PUT /api/chatbots/{bot_id}` - Update chatbot
- `DELETE /api/chatbots/{bot_id}` - Delete chatbot
- `GET /api/chatbots/{bot_id}/stats` - Get knowledge base stats

### Document Management
- `POST /api/chatbots/{bot_id}/upload` - Upload documents
- `GET /api/chatbots/{bot_id}/documents` - List documents
- `DELETE /api/documents/{doc_id}` - Delete document
- `POST /api/chatbots/{bot_id}/crawl-website` - Crawl website

### Chat
- `POST /api/chat/` - Send message (standard)
- `POST /api/chat/stream` - Stream response (SSE)

### Analytics
- `GET /api/analytics/dashboard` - Dashboard statistics
- `GET /api/analytics/bot/{bot_id}` - Bot analytics
- `GET /api/analytics/bot/{bot_id}/summary` - Bot summary

## ⚙️ Configuration

### Backend Environment Variables (.env)

```bash
# Security (Required)
SECRET_KEY=your-secret-key-here

# LLM API Keys (At least one required)
GROQ_API_KEY=your-groq-key-here
OPENAI_API_KEY=your-openai-key-optional
ANTHROPIC_API_KEY=your-anthropic-key-optional
MISTRAL_API_KEY=your-mistral-key-optional

# Database
DATABASE_URL=sqlite:///./chatbot.db
# DATABASE_URL=postgresql://user:pass@localhost/cerebulb_db

# LLM Settings
DEFAULT_LLM_MODEL=llama-3.1-8b-instant
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Vector Store
VECTOR_STORE_TYPE=faiss
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Frontend Environment Variables (.env.local)

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🐞 Troubleshooting

### Common Issues

**1. "GROQ_API_KEY not found"**
- Ensure `.env` file exists in root directory
- Add your GROQ API key: `GROQ_API_KEY=your-key-here`

**2. Frontend can't connect to backend**
- Check backend is running on http://localhost:8000
- Verify `NEXT_PUBLIC_API_URL` in `frontend/.env.local`
- Check CORS settings in backend `.env`

**3. "Module not found" errors**
- Backend: Activate venv and run `pip install -r requirements.txt`
- Frontend: Run `cd frontend && npm install`

**4. Database errors**
- Delete `chatbot.db` and restart to recreate
- Or run: `python -c "from database import init_db; init_db()"`

**5. Port already in use**
- Change `SERVER_PORT` in `.env` (backend)
- Change port in `package.json` dev script (frontend)

## 📚 Additional Resources

- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 💻 Project Structure

```
IntelliChatBot/
├── api/                      # FastAPI route handlers
│   ├── auth_routes.py       # Authentication endpoints
│   ├── chatbot_routes.py    # Chatbot CRUD
│   ├── document_routes.py   # Document upload
│   ├── chat_routes.py       # Chat messaging
│   ├── analytics_routes.py  # Analytics & stats
│   └── streaming_routes.py  # SSE streaming
│
├── services/                # Business logic layer
│   ├── chatbot_service.py
│   ├── document_service.py
│   └── chat_service.py
│
├── utils/                   # Utility modules
│   ├── auth.py              # JWT & password hashing
│   ├── llm_manager.py       # Multi-LLM support
│   ├── vector_store.py      # FAISS/Qdrant
│   └── document_processor.py # File parsing
│
├── frontend/                # Next.js 14 application
│   ├── app/
│   │   ├── login/           # Auth pages
│   │   ├── dashboard/       # Main app
│   │   │   ├── bots/       # Bot management
│   │   │   ├── chat/       # Chat playground
│   │   │   ├── train/      # Data upload
│   │   │   ├── deploy/     # Embed codes
│   │   │   └── settings/   # Bot config
│   ├── components/          # React components
│   └── lib/                 # Utils & API client
│
├── models.py                # SQLAlchemy models
├── schemas.py               # Pydantic schemas
├── database.py              # DB configuration
├── config.py                # App settings
├── main.py                  # FastAPI app entry
├── docker-compose.yml       # Full stack deployment
└── START.bat                # Quick start menu
```

## 🌟 Key Features Implemented

✅ **Complete** - All core features from specification

### Backend
- [x] Multi-tenant architecture with isolated knowledge bases
- [x] JWT authentication system
- [x] Multiple LLM provider support (GROQ, OpenAI, Ollama, Mistral, Anthropic)
- [x] RAG pipeline with FAISS/Qdrant vector stores
- [x] Document processing (PDF, DOCX, CSV, XLSX, JSON, TXT)
- [x] Website crawler with full-site indexing
- [x] Streaming responses (SSE)
- [x] Analytics and metrics tracking
- [x] RESTful API with OpenAPI docs

### Frontend
- [x] Next.js 14 with App Router and TypeScript
- [x] Modern dashboard with sidebar navigation
- [x] User authentication (login/register)
- [x] Bot creation wizard (3-step form)
- [x] Chat playground with context viewer
- [x] Document upload and website crawler UI
- [x] Deploy page with embed code generator
- [x] Settings page for bot configuration
- [x] Dark/Light theme toggle
- [x] Responsive design (mobile-friendly)
- [x] Analytics widgets with metrics

### DevOps
- [x] Docker Compose for full-stack deployment
- [x] PostgreSQL + Qdrant production setup
- [x] Automated setup scripts (Windows/Linux)
- [x] Environment configuration templates

## 🚀 Production Deployment

### Docker Compose (Recommended)

1. **Configure environment**:
   ```bash
   cp .env.example .env
   # Add your API keys
   ```

2. **Deploy**:
   ```bash
   docker-compose up -d
   ```

3. **Access**:
   - Frontend: http://your-domain.com:3000
   - API: http://your-domain.com:8000

### Manual Deployment

**Backend**: Use Gunicorn or Uvicorn behind Nginx
```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Frontend**: Build and deploy with Vercel or static hosting
```bash
cd frontend
npm run build
npm start
```

## 👥 Credits

**Built by**: CEREBULB India Pvt. Ltd.  
**Created by**: Shivam Jayswal  
**Technology**: FastAPI, Next.js 14, LangChain, PostgreSQL, Qdrant

## 📝 License

MIT License - Feel free to use this project for commercial or personal purposes.

---

**CEREBULB AI Chatbot Studio** - Production-ready AI platform for creating intelligent chatbots with RAG 🤖✨
