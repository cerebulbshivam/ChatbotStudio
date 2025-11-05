import uuid
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from models import Conversation, Chatbot
from utils.vector_store import VectorStoreManager
from utils.llm_manager import LLMManager

logger = logging.getLogger(__name__)


class ChatService:
    """Service for handling chat interactions"""
    
    def __init__(self):
        self.vector_store = VectorStoreManager()
        self.llm_manager = LLMManager()
    
    def process_message(
        self, 
        db: Session, 
        bot_id: str, 
        message: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process a chat message and generate response"""
        
        # Get chatbot
        chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
        if not chatbot:
            raise ValueError("Chatbot not found")
        
        if not chatbot.is_active:
            raise ValueError("Chatbot is not active")
        
        # Generate session ID if not provided
        if not session_id:
            session_id = str(uuid.uuid4())
        
        # Initialize LLM manager with chatbot's settings
        llm_manager = LLMManager(
            provider=chatbot.llm_provider.value if hasattr(chatbot.llm_provider, 'value') else chatbot.llm_provider,
            model=chatbot.llm_model,
            temperature=chatbot.temperature,
            max_tokens=chatbot.max_tokens
        )
        
        # Search for relevant context
        logger.info(f"Searching for context: bot_id={bot_id}, query='{message[:50]}...'")
        print(f"\n🔍 Searching vector store for bot: {bot_id}")
        print(f"   Query: {message}")
        
        # Check if question is general/broad
        general_keywords = ['what can you', 'tell me about', 'help me with', 'capabilities', 
                          'what do you', 'introduce', 'overview', 'summary', 'about you']
        is_general_question = any(keyword in message.lower() for keyword in general_keywords)
        
        # For general questions, get more diverse chunks to build overview
        top_k = 15 if is_general_question else 8
        context_chunks = self.vector_store.search(bot_id, message, top_k=top_k)
        
        logger.info(f"Found {len(context_chunks)} relevant chunks")
        print(f"   Found {len(context_chunks)} relevant chunks")
        
        if context_chunks:
            for i, chunk in enumerate(context_chunks[:3], 1):
                logger.debug(f"  Chunk {i}: score={chunk.get('score', 0):.4f}, text={chunk.get('text', '')[:100]}...")
                print(f"   Chunk {i}: score={chunk.get('score', 0):.4f}")
                print(f"     Text preview: {chunk.get('text', '')[:150]}...")
        else:
            print(f"   ⚠️  No relevant context found in vector store!")
            print(f"   This means either:")
            print(f"     1. Documents weren't uploaded/processed")
            print(f"     2. Query doesn't match document content")
            print(f"     3. Similarity threshold is too high\n")
        
        # Get conversation history (last 5 messages)
        history = db.query(Conversation).filter(
            Conversation.chatbot_id == chatbot.id,
            Conversation.session_id == session_id
        ).order_by(Conversation.created_at.desc()).limit(5).all()
        
        conversation_history = [
            {"role": "user", "content": conv.user_message}
            for conv in reversed(history)
        ]
        
        # Generate response with custom system prompt AND bot description
        bot_response, relevance_score = llm_manager.generate_response(
            message,
            context_chunks,
            conversation_history,
            system_prompt=chatbot.system_prompt,
            bot_description=chatbot.description
        )
        
        # Save conversation
        conversation = Conversation(
            chatbot_id=chatbot.id,
            session_id=session_id,
            user_message=message,
            bot_response=bot_response,
            context_used=[{
                "text": chunk.get("text", "")[:200] + "...",
                "score": chunk.get("score", 0),
                "source": chunk.get("source", "unknown")
            } for chunk in context_chunks[:3]],
            relevance_score=relevance_score
        )
        
        db.add(conversation)
        db.commit()
        
        return {
            "bot_id": bot_id,
            "session_id": session_id,
            "user_message": message,
            "bot_response": bot_response,
            "context_used": context_chunks[:3] if context_chunks else None,
            "relevance_score": relevance_score
        }
    
    def get_conversation_history(
        self, 
        db: Session, 
        bot_id: str, 
        session_id: str,
        limit: int = 50
    ) -> List[Conversation]:
        """Get conversation history for a session"""
        
        chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
        if not chatbot:
            raise ValueError("Chatbot not found")
        
        return db.query(Conversation).filter(
            Conversation.chatbot_id == chatbot.id,
            Conversation.session_id == session_id
        ).order_by(Conversation.created_at.desc()).limit(limit).all()
    
    def generate_suggested_questions(
        self,
        db: Session,
        bot_id: str,
        count: int = 3
    ) -> List[str]:
        """Generate AI-generated suggested questions from chatbot's knowledge base"""
        
        chatbot = db.query(Chatbot).filter(Chatbot.bot_id == bot_id).first()
        if not chatbot:
            raise ValueError("Chatbot not found")
        
        # Get sample chunks from vector store
        try:
            chunks = self.vector_store.search(bot_id, "information", top_k=5)
            
            if not chunks:
                return [
                    f"What is {chatbot.name} designed to help with?",
                    "What kind of documents should I upload?",
                    "How can I train you with my data?"
                ]
            
            # Initialize LLM manager with chatbot's settings
            llm_manager = LLMManager(
                provider=chatbot.llm_provider.value if hasattr(chatbot.llm_provider, 'value') else chatbot.llm_provider,
                model=chatbot.llm_model,
                temperature=0.8,  # Higher creativity for diverse questions
                max_tokens=512
            )
            
            # Create context from chunks
            context = "\n\n".join([chunk.get('text', '')[:200] for chunk in chunks])
            
            prompt = f"""Based on the following knowledge base content, generate {count} specific questions that users might ask:

Knowledge Base Content:
{context}

IMPORTANT: Generate ONLY {count} questions that are:
1. Specific to the content shown above
2. Natural and conversational
3. Questions that users would actually ask
4. Different aspects covered in the samples

DO NOT generate generic questions like "What can you help me with?"

Format: Return ONLY {count} questions, one per line, without numbering.

Examples of GOOD questions (specific to content):
- "How do I configure the payment gateway?"
- "What are the supported authentication methods?"
- "Tell me about the refund policy"

Your {count} specific questions:"""
            
            response = llm_manager.llm.invoke(prompt)
            questions_text = response.content if hasattr(response, 'content') else str(response)
            
            # Parse questions
            questions = [
                q.strip().lstrip('0123456789.-•*) ').strip('"')
                for q in questions_text.split('\n') 
                if q.strip() and len(q.strip()) > 15 and '?' in q
            ][:count]
            
            return questions if questions else [
                f"What does {chatbot.name} know about?",
                "What information is in your knowledge base?",
                "What topics can you help with?"
            ]
            
        except Exception as e:
            logger.error(f"Error generating suggested questions: {e}")
            return [
                f"What does {chatbot.name} know about?",
                "What information is in your knowledge base?",
                "What topics can you help with?"
            ]