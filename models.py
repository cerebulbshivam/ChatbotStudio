from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float, JSON, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
import enum


class LLMProvider(enum.Enum):
    """Supported LLM providers"""
    groq = "groq"
    openai = "openai"
    ollama = "ollama"
    mistral = "mistral"
    anthropic = "anthropic"


class UserRole(enum.Enum):
    """User roles"""
    ADMIN = "admin"
    DEVELOPER = "developer"
    USER = "user"


class User(Base):
    """Model for user authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    reset_token = Column(String(255), nullable=True)
    reset_token_expires = Column(DateTime, nullable=True)
    
    # Relationships
    chatbots = relationship("Chatbot", back_populates="owner", cascade="all, delete-orphan")


class Chatbot(Base):
    """Model for chatbot instances"""
    __tablename__ = "chatbots"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # nullable for backward compatibility
    name = Column(String(255), nullable=False)
    bot_id = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    system_prompt = Column(Text, nullable=True)  # Custom personality/tone
    llm_provider = Column(Enum(LLMProvider), default=LLMProvider.groq, nullable=False)
    llm_model = Column(String(100), nullable=True)  # e.g., "gpt-4", "llama-3.1-8b-instant"
    temperature = Column(Float, default=0.7)
    max_tokens = Column(Integer, default=1024)
    config = Column(JSON, nullable=True)  # Store additional custom configurations
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_public = Column(Boolean, default=False)  # NEW: Public/Private toggle
    
    # Relationships
    owner = relationship("User", back_populates="chatbots")
    documents = relationship("Document", back_populates="chatbot", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="chatbot", cascade="all, delete-orphan")
    website_sources = relationship("WebsiteSource", back_populates="chatbot", cascade="all, delete-orphan")
    analytics = relationship("BotAnalytics", back_populates="chatbot", cascade="all, delete-orphan")


class Document(Base):
    """Model for uploaded documents"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    chatbot_id = Column(Integer, ForeignKey("chatbots.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, docx, csv, etc.
    file_size = Column(Integer, nullable=False)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    chunks_count = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    chatbot = relationship("Chatbot", back_populates="documents")


class Conversation(Base):
    """Model for conversation history"""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    chatbot_id = Column(Integer, ForeignKey("chatbots.id"), nullable=False)
    session_id = Column(String(100), index=True, nullable=False)
    user_message = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=False)
    context_used = Column(JSON, nullable=True)  # Store retrieved context chunks
    relevance_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chatbot = relationship("Chatbot", back_populates="conversations")


class WebsiteSource(Base):
    """Model for website link sources"""
    __tablename__ = "website_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    chatbot_id = Column(Integer, ForeignKey("chatbots.id"), nullable=False)
    url = Column(String(1024), nullable=False)
    status = Column(String(50), default="pending")
    content_extracted = Column(Boolean, default=False)
    pages_crawled = Column(Integer, default=0)
    chunks_count = Column(Integer, default=0)
    last_crawled = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chatbot = relationship("Chatbot", back_populates="website_sources")


class BotAnalytics(Base):
    """Model for bot performance analytics"""
    __tablename__ = "bot_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    chatbot_id = Column(Integer, ForeignKey("chatbots.id"), nullable=False)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    total_queries = Column(Integer, default=0)
    avg_response_time = Column(Float, nullable=True)  # in seconds
    avg_confidence_score = Column(Float, nullable=True)
    successful_responses = Column(Integer, default=0)
    failed_responses = Column(Integer, default=0)
    
    # Relationships
    chatbot = relationship("Chatbot", back_populates="analytics")
