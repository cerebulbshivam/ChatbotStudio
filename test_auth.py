import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_db
from models import User
from utils.auth import get_password_hash, create_access_token, decode_access_token
from sqlalchemy.orm import Session

def test_auth():
    # Initialize database
    init_db()
    
    # Get database session
    db_gen = get_db()
    db = next(db_gen)
    
    # Create a test user
    email = "test@example.com"
    password = "testpassword"
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        print(f"User {email} already exists")
        user = existing_user
    else:
        # Create new user
        hashed_password = get_password_hash(password)
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name="Test User"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"Created user {email}")
    
    # Test token creation
    access_token = create_access_token(data={"sub": str(user.id)})
    print(f"Access token created: {access_token[:20]}...")
    
    # Test token decoding
    payload = decode_access_token(access_token)
    print(f"Token decoded successfully. User ID: {payload.get('sub')}")
    
    # Close database session
    try:
        next(db_gen)
    except StopIteration:
        pass

if __name__ == "__main__":
    test_auth()