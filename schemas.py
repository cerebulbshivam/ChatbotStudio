from pydantic import BaseModel, Field, EmailStr
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# Enums
class LLMProviderEnum(str, Enum):
    GROQ = "groq"
    OPENAI = "openai"
    OLLAMA = "ollama"
    MISTRAL = "mistral"
    ANTHROPIC = "anthropic"


class UserRoleEnum(str, Enum):
    ADMIN = "admin"
    DEVELOPER = "developer"
    USER = "user"


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    role: UserRoleEnum
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# Chatbot Schemas
class ChatbotCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    llm_provider: LLMProviderEnum = LLMProviderEnum.GROQ
    llm_model: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, ge=1, le=4096)
    config: Optional[Dict[str, Any]] = None
    is_public: bool = Field(default=False)  # NEW: Public/Private


class ChatbotUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    llm_provider: Optional[LLMProviderEnum] = None
    llm_model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, ge=1, le=4096)
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_public: Optional[bool] = None  # NEW: Can toggle public/private


class ChatbotResponse(BaseModel):
    id: int
    name: str
    bot_id: str
    description: Optional[str]
    system_prompt: Optional[str]
    llm_provider: LLMProviderEnum
    llm_model: Optional[str]
    temperature: float
    max_tokens: int
    config: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_public: bool  # NEW: Show public/private status
    user_id: Optional[int] = None
    
    class Config:
        from_attributes = True


# Document Schemas
class DocumentResponse(BaseModel):
    id: int
    chatbot_id: int
    filename: str
    file_type: str
    file_size: int
    status: str
    chunks_count: int
    uploaded_at: datetime
    processed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# Chat Schemas
class ChatMessage(BaseModel):
    bot_id: str
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    bot_id: str
    session_id: str
    user_message: str
    bot_response: str
    context_used: Optional[List[Dict[str, Any]]] = None
    relevance_score: Optional[float] = None


# Website Source Schemas
class WebsiteSourceCreate(BaseModel):
    url: str = Field(..., min_length=1)
    crawl_entire_site: bool = Field(default=True, description="If True, crawls all linked pages; if False, only the single URL")
    max_pages: int = Field(default=50, ge=1, le=200, description="Maximum number of pages to crawl when crawl_entire_site is True")


class WebsiteSourceResponse(BaseModel):
    id: int
    chatbot_id: int
    url: str
    status: str
    content_extracted: bool
    pages_crawled: int = 0
    chunks_count: int = 0
    last_crawled: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Knowledge Base Stats
class KnowledgeBaseStats(BaseModel):
    total_documents: int
    total_chunks: int
    document_types: Dict[str, int]
    vector_store_size: Optional[int] = None


# Analytics Schemas
class BotAnalyticsResponse(BaseModel):
    id: int
    chatbot_id: int
    date: datetime
    total_queries: int
    avg_response_time: Optional[float]
    avg_confidence_score: Optional[float]
    successful_responses: int
    failed_responses: int
    
    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_bots: int
    active_bots: int
    total_queries: int
    avg_response_score: float
    total_documents: int
    total_chunks: int
