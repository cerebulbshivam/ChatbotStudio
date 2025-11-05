"""List all chatbots and their stats"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from database import SessionLocal
from models import Chatbot, WebsiteSource, Document
from utils.vector_store import VectorStoreManager

db = SessionLocal()

print("=" * 70)
print("ALL CHATBOTS AND STATS")
print("=" * 70)
print()

chatbots = db.query(Chatbot).all()

vector_store = VectorStoreManager()

for bot in chatbots:
    print(f"Bot: {bot.name}")
    print(f"  ID: {bot.id}")
    print(f"  Bot ID: {bot.bot_id}")
    print(f"  Active: {bot.is_active}")
    
    # Documents
    docs = db.query(Document).filter(Document.chatbot_id == bot.id).all()
    print(f"  Documents: {len(docs)}")
    for doc in docs:
        print(f"    - {doc.filename} ({doc.chunks_count} chunks)")
    
    # Websites
    websites = db.query(WebsiteSource).filter(WebsiteSource.chatbot_id == bot.id).all()
    print(f"  Websites: {len(websites)}")
    for ws in websites:
        print(f"    - {ws.url}")
        print(f"      Status: {ws.status}, Pages: {ws.pages_crawled}, Chunks: {ws.chunks_count}")
    
    # Vector store
    stats = vector_store.get_stats(bot.bot_id)
    print(f"  Vector Store: {stats['total_vectors']} vectors, {stats['total_chunks']} chunks")
    
    print()

db.close()
