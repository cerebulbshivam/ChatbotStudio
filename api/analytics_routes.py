"""Analytics routes for bot performance and dashboard statistics"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Chatbot, Document, Conversation, BotAnalytics, User
from schemas import DashboardStats, BotAnalyticsResponse
from typing import List, Optional
from datetime import datetime, timedelta
from utils.auth import get_optional_current_user  # NEW: For user filtering
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["analytics"])


@router.get("/analytics/dashboard/", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)  # NEW: Filter by user
):
    """Get dashboard statistics - filtered by user if authenticated"""
    try:
        from models import WebsiteSource
        
        # Base query - filter by user if authenticated
        bot_query = db.query(Chatbot)
        if current_user:
            bot_query = bot_query.filter(Chatbot.user_id == current_user.id)
        
        # Query stats
        total_bots = bot_query.count()
        active_bots = bot_query.filter(Chatbot.is_active == True).count()
        
        # Get bot IDs for filtering documents/conversations
        bot_ids = [bot.id for bot in bot_query.all()]
        
        if bot_ids:
            # Filter documents and conversations by user's bots
            total_documents = db.query(Document).filter(Document.chatbot_id.in_(bot_ids)).count()
            total_queries = db.query(Conversation).filter(Conversation.chatbot_id.in_(bot_ids)).count()
            
            # Calculate total chunks from documents
            doc_chunks = db.query(func.sum(Document.chunks_count)).filter(
                Document.chatbot_id.in_(bot_ids)
            ).scalar() or 0
            
            # Calculate total chunks from websites
            website_chunks = db.query(func.sum(WebsiteSource.chunks_count)).filter(
                WebsiteSource.chatbot_id.in_(bot_ids)
            ).scalar() or 0
            
            # Calculate average response score
            avg_score = db.query(func.avg(Conversation.relevance_score)).filter(
                Conversation.chatbot_id.in_(bot_ids)
            ).scalar() or 0.0
        else:
            total_documents = 0
            total_queries = 0
            doc_chunks = 0
            website_chunks = 0
            avg_score = 0.0
        
        total_chunks = int(doc_chunks) + int(website_chunks)
        
        return DashboardStats(
            total_bots=total_bots,
            active_bots=active_bots,
            total_queries=total_queries,
            avg_response_score=round(avg_score, 2),
            total_documents=total_documents,
            total_chunks=total_chunks
        )
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/bot/{bot_id}", response_model=List[BotAnalyticsResponse])
async def get_bot_analytics(
    bot_id: str,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get analytics for a specific bot"""
    # Find chatbot
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Get analytics from the last N days
    start_date = datetime.utcnow() - timedelta(days=days)
    analytics = db.query(BotAnalytics).filter(
        BotAnalytics.chatbot_id == chatbot.id,
        BotAnalytics.date >= start_date
    ).order_by(BotAnalytics.date.desc()).all()
    
    return analytics


@router.get("/analytics/bot/{bot_id}/summary")
async def get_bot_summary(
    bot_id: str,
    db: Session = Depends(get_db)
):
    """Get summary statistics for a specific bot"""
    chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
    if not chatbot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Get document count
    doc_count = db.query(Document).filter(Document.chatbot_id == chatbot.id).count()
    
    # Get total chunks
    total_chunks = db.query(func.sum(Document.chunks_count)).filter(
        Document.chatbot_id == chatbot.id
    ).scalar() or 0
    
    # Get conversation count
    conv_count = db.query(Conversation).filter(
        Conversation.chatbot_id == chatbot.id
    ).count()
    
    # Get average relevance score
    avg_score = db.query(func.avg(Conversation.relevance_score)).filter(
        Conversation.chatbot_id == chatbot.id
    ).scalar() or 0.0
    
    return {
        "bot_id": bot_id,
        "bot_name": chatbot.name,
        "total_documents": doc_count,
        "total_chunks": int(total_chunks),
        "total_conversations": conv_count,
        "avg_relevance_score": round(avg_score, 2),
        "is_active": chatbot.is_active,
        "created_at": chatbot.created_at,
        "last_updated": chatbot.updated_at
    }
