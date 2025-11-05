# Technology Stack & Architecture

## Core Technologies

### Backend Framework
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: Lightning-fast ASGI server
- **Python 3.8+**: Programming language

### AI/ML Stack
- **LangChain**: Framework for developing LLM-powered applications
- **GROQ**: High-performance LLM inference (llama-3.1-8b-instant)
- **Sentence Transformers**: Text embedding generation (all-MiniLM-L6-v2)
- **FAISS**: Efficient similarity search and clustering of dense vectors

### Database & ORM
- **SQLAlchemy**: SQL toolkit and ORM
- **SQLite**: Lightweight, serverless database (default)
- **Alembic**: Database migration tool

### Document Processing
- **PyPDF**: PDF text extraction
- **python-docx**: Word document processing
- **openpyxl**: Excel file handling
- **pandas**: CSV and data manipulation
- **BeautifulSoup4**: Web scraping and HTML parsing

## Project Structure

```
IntelliChatBot/
│
├── api/                          # API Routes
│   ├── __init__.py
│   ├── chatbot_routes.py        # Chatbot CRUD operations
│   ├── document_routes.py       # Document upload and management
│   └── chat_routes.py           # Chat message handling
│
├── services/                     # Business Logic Layer
│   ├── __init__.py
│   ├── chatbot_service.py       # Chatbot management logic
│   ├── document_service.py      # Document processing logic
│   └── chat_service.py          # Chat and RAG pipeline logic
│
├── utils/                        # Utility Modules
│   ├── __init__.py
│   ├── document_processor.py    # File parsing and chunking
│   ├── vector_store.py          # FAISS vector store management
│   └── llm_manager.py           # LLM interaction and prompts
│
├── data/                         # Data Storage (auto-created)
│   ├── uploads/                 # Uploaded documents
│   ├── vector_stores/           # FAISS indices per chatbot
│   └── knowledge_bases/         # Processed knowledge bases
│
├── config.py                     # Application configuration
├── database.py                   # Database setup and session management
├── models.py                     # SQLAlchemy database models
├── schemas.py                    # Pydantic request/response models
├── main.py                       # Application entry point
├── widget.html                   # Chatbot widget for websites
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
└── .gitignore                   # Git ignore rules
```

## File Purposes

### Core Application Files

**`main.py`**
- FastAPI application initialization
- CORS middleware configuration
- API router registration
- Application startup and database initialization

**`config.py`**
- Centralized configuration management using Pydantic Settings
- Environment variable loading
- Directory creation for data storage
- Configuration validation

**`database.py`**
- SQLAlchemy engine and session factory
- Database connection management
- Dependency injection for DB sessions
- Database initialization function

**`models.py`**
- SQLAlchemy ORM models:
  - `Chatbot`: Chatbot instances
  - `Document`: Uploaded documents
  - `Conversation`: Chat history
  - `WebsiteSource`: Website data sources

**`schemas.py`**
- Pydantic models for request/response validation:
  - `ChatbotCreate`, `ChatbotUpdate`, `ChatbotResponse`
  - `DocumentResponse`
  - `ChatMessage`, `ChatResponse`
  - `WebsiteSourceCreate`, `WebsiteSourceResponse`
  - `KnowledgeBaseStats`

### API Routes

**`api/chatbot_routes.py`**
- CRUD endpoints for chatbot management
- Knowledge base statistics
- Chatbot deletion with cleanup

**`api/document_routes.py`**
- File upload handling
- Document listing and deletion
- Website URL processing
- Multi-format document support

**`api/chat_routes.py`**
- Chat message processing
- Session management
- Response generation with context

### Services (Business Logic)

**`services/chatbot_service.py`**
- Chatbot creation with unique bot_id
- Chatbot retrieval and updates
- Listing and deletion operations

**`services/document_service.py`**
- File upload and storage
- Document processing orchestration
- Text extraction and chunking
- Vector store population
- Website content extraction

**`services/chat_service.py`**
- Message processing pipeline
- Context retrieval from vector store
- Conversation history management
- LLM response generation
- Response persistence

### Utilities

**`utils/document_processor.py`**
- Multi-format document parsing:
  - PDF extraction (PyPDF)
  - DOCX processing (python-docx)
  - CSV/Excel handling (pandas, openpyxl)
  - JSON parsing
  - Website scraping (BeautifulSoup)
- Text chunking with RecursiveCharacterTextSplitter
- Configurable chunk size and overlap

**`utils/vector_store.py`**
- FAISS index management per chatbot
- Embedding generation with Sentence Transformers
- Similarity search with L2 distance
- Index persistence (FAISS + metadata pickle)
- Vector store statistics and cleanup

**`utils/llm_manager.py`**
- GROQ LLM integration via LangChain
- Custom prompt templates
- Context-aware response generation
- Conversation history support
- Fallback response handling

### Frontend

**`widget.html`**
- Standalone chatbot widget
- Embeddable in any website
- Configurable via JavaScript
- Real-time chat interface
- Session management
- Responsive design

## Data Flow

### Document Ingestion Flow
1. File uploaded via API → `document_routes.py`
2. File saved to disk → `document_service.py`
3. Document record created in DB
4. File processed by format → `document_processor.py`
5. Text chunked with overlap
6. Embeddings generated → `vector_store.py`
7. Vectors stored in FAISS index
8. Metadata persisted
9. Document marked as completed

### Chat Flow
1. User message received → `chat_routes.py`
2. Message processed → `chat_service.py`
3. Query embedded → `vector_store.py`
4. Similarity search in FAISS
5. Top-K relevant chunks retrieved
6. Context + query sent to LLM → `llm_manager.py`
7. Response generated by GROQ
8. Conversation saved to DB
9. Response returned to user

## Scalability Considerations

### Current Implementation
- SQLite for development/small deployments
- Synchronous processing
- FAISS in-memory with disk persistence

### Production Recommendations
- Switch to PostgreSQL/MySQL for `DATABASE_URL`
- Add Celery + Redis for async document processing
- Consider pgvector or Pinecone for distributed vector search
- Implement caching (Redis) for frequently accessed data
- Add authentication and rate limiting
- Use cloud storage (S3) for uploaded files
- Implement horizontal scaling with load balancer

## Environment Variables

See `.env.example` for all configuration options. Key variables:

- `GROQ_API_KEY`: Required for LLM functionality
- `DATABASE_URL`: Database connection string
- `VECTOR_DIMENSION`: Must match embedding model output (384 for all-MiniLM-L6-v2)
- `CHUNK_SIZE` & `CHUNK_OVERLAP`: Balance between context and granularity
- `TOP_K_RESULTS`: Number of chunks for LLM context
- `SIMILARITY_THRESHOLD`: Filter irrelevant chunks

## Dependencies Overview

| Package | Purpose |
|---------|---------|
| fastapi | Web framework |
| uvicorn | ASGI server |
| sqlalchemy | ORM |
| langchain | LLM framework |
| groq | GROQ API client |
| faiss-cpu | Vector similarity search |
| sentence-transformers | Text embeddings |
| pypdf, python-docx, openpyxl | Document parsing |
| beautifulsoup4 | Web scraping |
| pydantic | Data validation |
