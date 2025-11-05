from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas import ChatMessage, ChatResponse
from services.chat_service import ChatService
from typing import List  # NEW: For suggested questions

router = APIRouter(prefix="/chat", tags=["Chat"])
chat_service = ChatService()


@router.post("/", response_model=ChatResponse)
def chat(
    chat_message: ChatMessage,
    db: Session = Depends(get_db)
):
    """Send a message to a chatbot"""
    try:
        response = chat_service.process_message(
            db,
            chat_message.bot_id,
            chat_message.message,
            chat_message.session_id
        )
        return response
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/suggestions/{bot_id}", response_model=List[str])
def get_suggested_questions(
    bot_id: str,
    count: int = 3,
    db: Session = Depends(get_db)
):
    """Get AI-generated suggested questions from chatbot's knowledge base"""
    try:
        questions = chat_service.generate_suggested_questions(db, bot_id, count)
        return questions
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
