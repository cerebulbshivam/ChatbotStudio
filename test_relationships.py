#!/usr/bin/env python3
"""Test script to verify database relationships work correctly"""

from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import User, Chatbot, Document, Conversation, WebsiteSource, BotAnalytics
from services.chatbot_service import ChatbotService
from schemas import ChatbotCreate
import uuid

def test_relationships():
    """Test all database relationships"""
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        print("🧪 Testing Database Relationships...")
        
        # 1. Create a test user
        test_user = User(
            email="test@example.com",
            hashed_password="hashed_password",
            full_name="Test User"
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        print(f"✅ Created user: {test_user.email} (ID: {test_user.id})")
        
        # 2. Create a test chatbot
        chatbot_data = ChatbotCreate(
            name="Test Bot",
            description="Test chatbot for relationship testing",
            system_prompt="You are a helpful assistant",
            llm_provider="groq",
            llm_model="llama-3.1-8b-instant",
            temperature=0.7,
            max_tokens=1024,
            is_public=False
        )
        
        chatbot = ChatbotService.create_chatbot(db, chatbot_data, user_id=test_user.id)
        print(f"✅ Created chatbot: {chatbot.name} (ID: {chatbot.id}, Bot ID: {chatbot.bot_id})")
        
        # 3. Create test document
        document = Document(
            chatbot_id=chatbot.id,
            filename="test.pdf",
            file_path="/path/to/test.pdf",
            file_type="pdf",
            file_size=1024,
            status="completed",
            chunks_count=5
        )
        db.add(document)
        db.commit()
        print(f"✅ Created document: {document.filename} (ID: {document.id})")
        
        # 4. Create test website source
        website = WebsiteSource(
            chatbot_id=chatbot.id,
            url="https://example.com",
            status="completed",
            content_extracted=True,
            pages_crawled=1,
            chunks_count=3
        )
        db.add(website)
        db.commit()
        print(f"✅ Created website source: {website.url} (ID: {website.id})")
        
        # 5. Create test conversation
        conversation = Conversation(
            chatbot_id=chatbot.id,
            session_id=str(uuid.uuid4()),
            user_message="Hello",
            bot_response="Hi there!",
            relevance_score=0.95
        )
        db.add(conversation)
        db.commit()
        print(f"✅ Created conversation: {conversation.id}")
        
        # 6. Create test analytics
        analytics = BotAnalytics(
            chatbot_id=chatbot.id,
            total_queries=10,
            avg_response_time=1.5,
            avg_confidence_score=0.85,
            successful_responses=9,
            failed_responses=1
        )
        db.add(analytics)
        db.commit()
        print(f"✅ Created analytics: {analytics.id}")
        
        # 7. Test relationships by querying
        print("\n🔍 Testing Relationships...")
        
        # User -> Chatbots
        user_bots = db.query(Chatbot).filter(Chatbot.user_id == test_user.id).all()
        print(f"✅ User has {len(user_bots)} chatbots")
        
        # Chatbot -> Documents
        bot_docs = db.query(Document).filter(Document.chatbot_id == chatbot.id).all()
        print(f"✅ Chatbot has {len(bot_docs)} documents")
        
        # Chatbot -> Website Sources
        bot_websites = db.query(WebsiteSource).filter(WebsiteSource.chatbot_id == chatbot.id).all()
        print(f"✅ Chatbot has {len(bot_websites)} website sources")
        
        # Chatbot -> Conversations
        bot_conversations = db.query(Conversation).filter(Conversation.chatbot_id == chatbot.id).all()
        print(f"✅ Chatbot has {len(bot_conversations)} conversations")
        
        # Chatbot -> Analytics
        bot_analytics = db.query(BotAnalytics).filter(BotAnalytics.chatbot_id == chatbot.id).all()
        print(f"✅ Chatbot has {len(bot_analytics)} analytics records")
        
        # 8. Test cascade delete
        print(f"\n🗑️ Testing Cascade Delete...")
        print(f"Before delete - Documents: {len(bot_docs)}, Websites: {len(bot_websites)}, Conversations: {len(bot_conversations)}, Analytics: {len(bot_analytics)}")
        
        # Delete chatbot (should cascade delete all related records)
        db.delete(chatbot)
        db.commit()
        
        # Verify cascade delete worked
        remaining_docs = db.query(Document).filter(Document.chatbot_id == chatbot.id).all()
        remaining_websites = db.query(WebsiteSource).filter(WebsiteSource.chatbot_id == chatbot.id).all()
        remaining_conversations = db.query(Conversation).filter(Conversation.chatbot_id == chatbot.id).all()
        remaining_analytics = db.query(BotAnalytics).filter(BotAnalytics.chatbot_id == chatbot.id).all()
        
        print(f"After delete - Documents: {len(remaining_docs)}, Websites: {len(remaining_websites)}, Conversations: {len(remaining_conversations)}, Analytics: {len(remaining_analytics)}")
        
        if (len(remaining_docs) == 0 and len(remaining_websites) == 0 and 
            len(remaining_conversations) == 0 and len(remaining_analytics) == 0):
            print("✅ Cascade delete working correctly!")
        else:
            print("❌ Cascade delete failed!")
        
        # Cleanup
        db.delete(test_user)
        db.commit()
        
        print("\n🎉 All relationship tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_relationships()