from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production-please-use-strong-random-key"
    
    # API Keys
    GROQ_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    MISTRAL_API_KEY: Optional[str] = None
    
    # LLM Configuration
    DEFAULT_LLM_MODEL: str = "llama-3.1-8b-instant"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # Vector Store
    VECTOR_STORE_TYPE: str = "faiss"
    VECTOR_DIMENSION: int = 384
    CHUNK_SIZE: int = 1000  # Optimal size for context
    CHUNK_OVERLAP: int = 250  # 25% overlap for better context continuity
    
    # Retrieval Settings
    TOP_K_RESULTS: int = 10  # Increased for better context
    SIMILARITY_THRESHOLD: float = 0.25  # Lowered for broader retrieval
    
    # Automation
    AUTO_INGEST_ENABLED: bool = True
    AUTO_INGEST_INTERVAL: int = 300
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./chatbot.db"
    
    # Server Configuration
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    
    # CORS Settings
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    
    # File Upload Settings
    MAX_FILE_SIZE: int = 50000000  # 50MB
    UPLOAD_DIR: str = "./data/uploads"
    
    # Vector Store Path
    VECTOR_STORE_PATH: str = "./data/vector_stores"
    KNOWLEDGE_BASE_PATH: str = "./data/knowledge_bases"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields like NEXT_PUBLIC_API_URL
    
    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]


# Create global settings instance
settings = Settings()

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
os.makedirs(settings.KNOWLEDGE_BASE_PATH, exist_ok=True)
