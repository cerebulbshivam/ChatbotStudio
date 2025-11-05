"""Streaming chat routes for real-time responses"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models import Chatbot
from services.chat_service import ChatService
from schemas import ChatMessage
import json
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["streaming"])

chat_service = ChatService()


async def generate_stream(bot_id: str, message: str, session_id: str, db: Session):
    """Generate streaming response"""
    try:
        # Get chatbot
        chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
        if not chatbot:
            yield f"data: {json.dumps({'error': 'Chatbot not found'})}\n\n"
            return

        # Send initial status
        yield f"data: {json.dumps({'status': 'searching', 'message': 'Searching knowledge base...'})}\n\n"

        # Process message
        result = chat_service.process_message(db, bot_id, message, session_id)

        # Stream the response word by word
        words = result['bot_response'].split()
        for i, word in enumerate(words):
            chunk_data = {
                'type': 'chunk',
                'content': word + ' ',
                'index': i,
                'done': i == len(words) - 1
            }
            yield f"data: {json.dumps(chunk_data)}\n\n"

        # Send completion with metadata
        completion_data = {
            'type': 'complete',
            'session_id': result['session_id'],
            'relevance_score': result.get('relevance_score'),
            'context_used': result.get('context_used')
        }
        yield f"data: {json.dumps(completion_data)}\n\n"

    except Exception as e:
        logger.error(f"Streaming error: {e}")
        yield f"data: {json.dumps({'error': str(e)})}\n\n"


@router.post("/chat/stream")
async def stream_chat(
    chat_msg: ChatMessage,
    db: Session = Depends(get_db)
):
    """Stream chat response in real-time"""
    return StreamingResponse(
        generate_stream(
            chat_msg.bot_id,
            chat_msg.message,
            chat_msg.session_id or "",
            db
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
