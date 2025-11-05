"""
Test Vector Store Retrieval
Debug script to test if vector search is working correctly
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from database import SessionLocal
from models import Chatbot, WebsiteSource
from utils.vector_store import VectorStoreManager
from config import settings

def test_retrieval():
    """Test vector store retrieval"""
    print("=" * 70)
    print("VECTOR STORE RETRIEVAL TEST")
    print("=" * 70)
    print()
    
    db = SessionLocal()
    
    try:
        # Get first chatbot
        chatbot = db.query(Chatbot).first()
        if not chatbot:
            print("❌ No chatbot found in database")
            return
        
        print(f"🤖 Chatbot: {chatbot.name}")
        print(f"   Bot ID: {chatbot.bot_id}")
        print()
        
        # Check website sources
        website_sources = db.query(WebsiteSource).filter(
            WebsiteSource.chatbot_id == chatbot.id
        ).all()
        
        print(f"📊 Website Sources: {len(website_sources)}")
        for ws in website_sources:
            print(f"   - {ws.url}")
            print(f"     Status: {ws.status}")
            print(f"     Pages: {ws.pages_crawled}")
            print(f"     Chunks: {ws.chunks_count}")
        print()
        
        # Get vector store stats
        vector_store = VectorStoreManager()
        stats = vector_store.get_stats(chatbot.bot_id)
        
        print("📈 Vector Store Stats:")
        print(f"   Total vectors: {stats['total_vectors']}")
        print(f"   Total chunks: {stats['total_chunks']}")
        print(f"   Dimension: {stats['dimension']}")
        print()
        
        if stats['total_vectors'] == 0:
            print("⚠️  Vector store is empty! No data was indexed.")
            return
        
        # Test queries
        test_queries = [
            "What services does Cerebulb offer?",
            "Tell me about the company",
            "What is this about?",
        ]
        
        print("🔍 Testing retrieval with sample queries:")
        print()
        
        for query in test_queries:
            print(f"Query: '{query}'")
            print(f"Threshold: {settings.SIMILARITY_THRESHOLD}")
            
            # Search with current threshold
            results = vector_store.search(chatbot.bot_id, query, top_k=5)
            print(f"Results found: {len(results)}")
            
            if results:
                print("Top results:")
                for i, result in enumerate(results[:3], 1):
                    score = result.get('score', 0)
                    distance = result.get('distance', 0)
                    text = result.get('text', '')[:100]
                    print(f"  {i}. Score: {score:.4f}, Distance: {distance:.4f}")
                    print(f"     Text: {text}...")
            else:
                # Try with lower threshold
                print(f"⚠️  No results with threshold {settings.SIMILARITY_THRESHOLD}")
                print("   Trying with threshold 0.0 to see all results:")
                
                # Temporarily get all results by searching with very low threshold
                old_threshold = settings.SIMILARITY_THRESHOLD
                settings.SIMILARITY_THRESHOLD = 0.0
                results_all = vector_store.search(chatbot.bot_id, query, top_k=5)
                settings.SIMILARITY_THRESHOLD = old_threshold
                
                if results_all:
                    print(f"   Found {len(results_all)} results with lower threshold:")
                    for i, result in enumerate(results_all[:3], 1):
                        score = result.get('score', 0)
                        distance = result.get('distance', 0)
                        text = result.get('text', '')[:100]
                        print(f"     {i}. Score: {score:.4f}, Distance: {distance:.4f}")
                        print(f"        Text: {text}...")
            
            print()
        
        print("=" * 70)
        print("💡 Recommendations:")
        if stats['total_vectors'] > 0 and len(results) == 0:
            print("   - Your vector store has data but similarity threshold may be too high")
            print(f"   - Current threshold: {settings.SIMILARITY_THRESHOLD}")
            print("   - Consider lowering it to 0.5 or 0.6 in config.py")
        elif stats['total_vectors'] == 0:
            print("   - No data in vector store")
            print("   - Upload documents or add website sources")
        else:
            print("   - Vector retrieval is working correctly! ✅")
        print("=" * 70)
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_retrieval()
