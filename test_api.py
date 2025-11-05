import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import asyncio
from database import init_db, get_db
from models import User, Chatbot
from sqlalchemy.orm import Session
from utils.auth import create_access_token

async def test_api():
    # Initialize database
    init_db()
    
    # Get database session
    db_gen = get_db()
    db = next(db_gen)
    
    # Create a test user if not exists
    email = "test@example.com"
    existing_user = db.query(User).filter(User.email == email).first()
    if not existing_user:
        from utils.auth import get_password_hash
        hashed_password = get_password_hash("testpassword")
        existing_user = User(
            email=email,
            hashed_password=hashed_password,
            full_name="Test User"
        )
        db.add(existing_user)
        db.commit()
        db.refresh(existing_user)
    
    user = existing_user
    print(f"Using user: {user.email} (ID: {user.id})")
    
    # Create a test chatbot if not exists
    existing_bot = db.query(Chatbot).filter(Chatbot.name == "Test Bot").first()
    if not existing_bot:
        import uuid
        bot_id = str(uuid.uuid4())
        existing_bot = Chatbot(
            user_id=user.id,
            name="Test Bot",
            bot_id=bot_id,
            description="A test chatbot"
        )
        db.add(existing_bot)
        db.commit()
        db.refresh(existing_bot)
        print(f"Created chatbot: {existing_bot.name} (ID: {existing_bot.id}, Bot ID: {existing_bot.bot_id})")
    else:
        print(f"Using existing chatbot: {existing_bot.name} (ID: {existing_bot.id}, Bot ID: {existing_bot.bot_id})")
    
    # Test token creation
    access_token = create_access_token(data={"sub": str(user.id)})
    print(f"Access token: {access_token[:20]}...")
    
    # Close database session
    try:
        next(db_gen)
    except StopIteration:
        pass

if __name__ == "__main__":
    asyncio.run(test_api())