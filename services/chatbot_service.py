import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from models import Chatbot, LLMProvider  # NEW: Import LLMProvider enum
from schemas import ChatbotCreate, ChatbotUpdate


class ChatbotService:
    """Service for managing chatbot operations"""
    
    @staticmethod
    def create_chatbot(db: Session, chatbot_data: ChatbotCreate) -> Chatbot:
        """Create a new chatbot"""
        bot_id = str(uuid.uuid4())
        
        # Convert string to database enum
        if isinstance(chatbot_data.llm_provider, str):
            provider_str = chatbot_data.llm_provider.lower()
        else:
            provider_str = chatbot_data.llm_provider.value if hasattr(chatbot_data.llm_provider, 'value') else str(chatbot_data.llm_provider)
        
        # Get enum by value
        llm_provider_enum = None
        for provider in LLMProvider:
            if provider.value == provider_str:
                llm_provider_enum = provider
                break
        
        if llm_provider_enum is None:
            llm_provider_enum = LLMProvider.groq
        
        chatbot = Chatbot(
            name=chatbot_data.name,
            bot_id=bot_id,
            description=chatbot_data.description,
            system_prompt=chatbot_data.system_prompt,  # FIX: Save system prompt
            llm_provider=llm_provider_enum,             # FIX: Convert to database enum
            llm_model=chatbot_data.llm_model,           # FIX: Save LLM model
            temperature=chatbot_data.temperature,        # FIX: Save temperature
            max_tokens=chatbot_data.max_tokens,          # FIX: Save max tokens
            is_public=chatbot_data.is_public,            # FIX: Save public status
            config=chatbot_data.config or {},
            user_id=None
        )
        
        db.add(chatbot)
        db.commit()
        db.refresh(chatbot)
        
        return chatbot
    
    @staticmethod
    def get_chatbot(db: Session, chatbot_id: int) -> Optional[Chatbot]:
        """Get chatbot by ID"""
        return db.query(Chatbot).filter(Chatbot.id == chatbot_id).first()
    
    @staticmethod
    def get_chatbot_by_bot_id(db: Session, bot_id: str) -> Optional[Chatbot]:
        """Get chatbot by bot_id"""
        return db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
    
    @staticmethod
    def get_all_chatbots(db: Session, skip: int = 0, limit: int = 100, user_id: Optional[int] = None, include_public: bool = False) -> List[Chatbot]:
        """Get all chatbots - filtered by user or public"""
        query = db.query(Chatbot)
        
        if user_id is not None:
            if include_public:
                # Get user's own bots + public bots from others
                query = query.filter(
                    (Chatbot.user_id == user_id) | (Chatbot.is_public == True)
                )
            else:
                # Get only user's own bots
                query = query.filter(Chatbot.user_id == user_id)
        else:
            # If no user specified, only return public bots
            query = query.filter(Chatbot.is_public == True)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def update_chatbot(db: Session, chatbot_id: int, chatbot_data: ChatbotUpdate) -> Optional[Chatbot]:
        """Update chatbot"""
        chatbot = db.query(Chatbot).filter(Chatbot.id == chatbot_id).first()
        if not chatbot:
            return None
        
        update_data = chatbot_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(chatbot, field, value)
        
        db.commit()
        db.refresh(chatbot)
        
        return chatbot
    
    @staticmethod
    def delete_chatbot(db: Session, chatbot_id: int) -> bool:
        """Delete chatbot"""
        chatbot = db.query(Chatbot).filter(Chatbot.id == chatbot_id).first()
        if not chatbot:
            return False
        
        db.delete(chatbot)
        db.commit()
        
        return True
