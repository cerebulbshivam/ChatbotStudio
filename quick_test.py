"""Quick test with new threshold"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from database import SessionLocal
from models import Chatbot
from utils.vector_store import VectorStoreManager
from config import settings

print("=" * 70)
print("QUICK RETRIEVAL TEST WITH NEW THRESHOLD")
print("=" * 70)
print()

db = SessionLocal()
chatbot = db.query(Chatbot).filter(Chatbot.name == "Cerebulb Intro").first()

if not chatbot:
    print("Cerebulb Intro bot not found!")
    db.close()
    exit()

print(f"Bot: {chatbot.name}")
print(f"Bot ID: {chatbot.bot_id}")
print(f"Current Threshold: {settings.SIMILARITY_THRESHOLD}")
print()

vector_store = VectorStoreManager()
stats = vector_store.get_stats(chatbot.bot_id)

print(f"Vector Store: {stats['total_vectors']} vectors")
print()

test_query = "What services does Cerebulb offer?"
print(f"Test Query: '{test_query}'")
print()

results = vector_store.search(chatbot.bot_id, test_query, top_k=5)

print(f"Results Found: {len(results)}")
print()

if results:
    print("SUCCESS! Context retrieval is now working!")
    print()
    print("Top 3 results:")
    for i, result in enumerate(results[:3], 1):
        score = result.get('score', 0)
        text = result.get('text', '')[:150]
        print(f"\n{i}. Score: {score:.4f}")
        print(f"   Text: {text}...")
else:
    print("FAILED - No results found")
    print("Try lowering the threshold further in config.py")

print()
print("=" * 70)

db.close()
