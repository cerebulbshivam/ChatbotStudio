from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from schemas import ChatbotCreate, ChatbotUpdate, ChatbotResponse, KnowledgeBaseStats
from services.chatbot_service import ChatbotService
from utils.vector_store import VectorStoreManager
from utils.auth import get_current_user, get_optional_current_user  # NEW: Import both
from models import Document, Chatbot, User  # NEW: Add User

router = APIRouter(tags=["Chatbots"])


@router.post("/", response_model=ChatbotResponse, status_code=status.HTTP_201_CREATED)
def create_chatbot(
    chatbot: ChatbotCreate,
    db: Session = Depends(get_db)
):
    """Create a new chatbot instance"""
    return ChatbotService.create_chatbot(db, chatbot)


@router.get("/", response_model=List[ChatbotResponse])
def list_chatbots(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all chatbots"""
    return db.query(Chatbot).offset(skip).limit(limit).all()


@router.get("/{chatbot_id}/", response_model=ChatbotResponse)
def get_chatbot(
    chatbot_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific chatbot by bot_id or integer id"""
    # Try to get by bot_id (UUID string) first
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    
    # If not found and chatbot_id is numeric, try integer id
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    return chatbot


@router.put("/{chatbot_id}/", response_model=ChatbotResponse)
def update_chatbot(
    chatbot_id: str,
    chatbot_data: ChatbotUpdate,
    db: Session = Depends(get_db)
):
    """Update a chatbot"""
    # Try to get by bot_id (UUID string) first
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    
    # If not found and chatbot_id is numeric, try integer id
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
        
    updated_chatbot = ChatbotService.update_chatbot(db, chatbot.id, chatbot_data)
    if not updated_chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    return updated_chatbot


@router.delete("/{chatbot_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_chatbot(
    chatbot_id: str,
    db: Session = Depends(get_db)
):
    """Delete a chatbot and all its data"""
    # Try to get by bot_id (UUID string) first
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    
    # If not found and chatbot_id is numeric, try integer id
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Delete vector store
    vector_store = VectorStoreManager()
    vector_store.delete_vector_store(chatbot.bot_id)
    
    # Delete chatbot (cascade will delete documents and conversations)
    ChatbotService.delete_chatbot(db, chatbot.id)
    
    return None


@router.get("/{chatbot_id}/stats", response_model=KnowledgeBaseStats)
def get_knowledge_base_stats(
    chatbot_id: str,
    db: Session = Depends(get_db)
):
    """Get knowledge base statistics for a chatbot"""
    from models import WebsiteSource
    
    # Try to get by bot_id (UUID string) first
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == chatbot_id).first()
    
    # If not found and chatbot_id is numeric, try integer id
    if not chatbot and chatbot_id.isdigit():
        chatbot = ChatbotService.get_chatbot(db, int(chatbot_id))
    
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Get document stats (file uploads)
    documents = db.query(Document).filter(Document.chatbot_id == chatbot.id).all()
    total_documents = len(documents)
    total_chunks_from_docs = sum(doc.chunks_count or 0 for doc in documents)
    
    # Count by type
    doc_types = {}
    for doc in documents:
        doc_types[doc.file_type] = doc_types.get(doc.file_type, 0) + 1
    
    # Get website source stats
    website_sources = db.query(WebsiteSource).filter(WebsiteSource.chatbot_id == chatbot.id).all()
    total_websites = len(website_sources)
    total_chunks_from_websites = sum(ws.chunks_count or 0 for ws in website_sources)
    
    # Add website to doc types
    if total_websites > 0:
        doc_types['website'] = total_websites
    
    # Calculate totals
    total_sources = total_documents + total_websites
    total_chunks = total_chunks_from_docs + total_chunks_from_websites
    
    # Get vector store stats
    vector_store = VectorStoreManager()
    vector_stats = vector_store.get_stats(chatbot.bot_id)
    
    print(f"\n📊 Knowledge Base Stats for {chatbot.name} ({chatbot.bot_id}):")
    print(f"  Documents: {total_documents} ({total_chunks_from_docs} chunks)")
    print(f"  Websites: {total_websites} ({total_chunks_from_websites} chunks)")
    print(f"  Total Chunks: {total_chunks}")
    print(f"  Vector Store: {vector_stats.get('total_vectors', 0)} vectors\n")
    
    return {
        "total_documents": total_sources,
        "total_chunks": total_chunks,
        "document_types": doc_types,
        "vector_store_size": vector_stats.get("total_vectors", 0)
    }