"""
Sync Website Source Stats
Updates existing website_source records with vector store stats
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import WebsiteSource, Chatbot
from utils.vector_store import VectorStoreManager
from config import settings

def sync_website_stats():
    """Sync website source stats from vector store"""
    print("🔄 Syncing website source statistics...")
    print()
    
    # Create database session
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Get all website sources
        website_sources = db.query(WebsiteSource).all()
        
        if not website_sources:
            print("ℹ️  No website sources found in database")
            return
        
        print(f"📊 Found {len(website_sources)} website source(s)")
        print()
        
        vector_store = VectorStoreManager()
        
        for ws in website_sources:
            try:
                # Get the chatbot
                chatbot = db.query(Chatbot).filter(Chatbot.id == ws.chatbot_id).first()
                if not chatbot:
                    print(f"⚠️  Chatbot not found for website source {ws.id}")
                    continue
                
                # Get vector store stats
                stats = vector_store.get_stats(chatbot.bot_id)
                total_vectors = stats.get('total_vectors', 0)
                
                print(f"📄 Website: {ws.url[:60]}...")
                print(f"   Bot ID: {chatbot.bot_id}")
                print(f"   Vector count: {total_vectors}")
                
                # For now, we'll update with estimated values
                # In a real scenario, you'd track this during ingestion
                if ws.status == 'completed' and total_vectors > 0:
                    # Estimate: if this is the only source, all vectors belong to it
                    ws.chunks_count = total_vectors
                    print(f"   ✅ Updated chunks_count to {total_vectors}")
                else:
                    print(f"   ℹ️  Status: {ws.status}, skipping")
                
                print()
                
            except Exception as e:
                print(f"❌ Error processing website source {ws.id}: {e}")
                print()
        
        db.commit()
        print("🎉 Sync completed successfully!")
        
    except Exception as e:
        print(f"❌ Sync failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("=" * 70)
    print("WEBSITE SOURCE STATS SYNC")
    print("=" * 70)
    print()
    
    sync_website_stats()
    
    print()
    print("=" * 70)
