"""
Example script demonstrating how to use IntelliChatBot programmatically
"""
import requests
import json
import time

# Configuration
API_BASE_URL = "http://localhost:8000/api"


def create_chatbot(name, description):
    """Create a new chatbot"""
    url = f"{API_BASE_URL}/chatbots/"
    payload = {
        "name": name,
        "description": description,
        "config": {}
    }
    
    response = requests.post(url, json=payload)
    if response.status_code == 201:
        chatbot = response.json()
        print(f"✓ Chatbot created: {chatbot['name']} (ID: {chatbot['bot_id']})")
        return chatbot
    else:
        print(f"✗ Failed to create chatbot: {response.text}")
        return None


def upload_document(chatbot_id, file_path):
    """Upload a document to chatbot's knowledge base"""
    url = f"{API_BASE_URL}/documents/{chatbot_id}/upload"
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, files=files)
    
    if response.status_code == 201:
        document = response.json()
        print(f"✓ Document uploaded: {document['filename']} ({document['status']})")
        return document
    else:
        print(f"✗ Failed to upload document: {response.text}")
        return None


def add_website_source(chatbot_id, url):
    """Add a website as data source"""
    api_url = f"{API_BASE_URL}/documents/{chatbot_id}/website"
    payload = {"url": url}
    
    response = requests.post(api_url, json=payload)
    if response.status_code == 201:
        print(f"✓ Website added: {url}")
        return True
    else:
        print(f"✗ Failed to add website: {response.text}")
        return False


def chat_with_bot(bot_id, message, session_id=None):
    """Send a message to the chatbot"""
    url = f"{API_BASE_URL}/chat/"
    payload = {
        "bot_id": bot_id,
        "message": message,
        "session_id": session_id or f"test-session-{int(time.time())}"
    }
    
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        result = response.json()
        print(f"\nUser: {message}")
        print(f"Bot: {result['bot_response']}")
        if result.get('context_used'):
            print(f"(Relevance Score: {result['relevance_score']:.2f})")
        return result
    else:
        print(f"✗ Chat failed: {response.text}")
        return None


def get_chatbot_stats(chatbot_id):
    """Get knowledge base statistics"""
    url = f"{API_BASE_URL}/chatbots/{chatbot_id}/stats"
    response = requests.get(url)
    
    if response.status_code == 200:
        stats = response.json()
        print(f"\n📊 Knowledge Base Stats:")
        print(f"  Total Documents: {stats['total_documents']}")
        print(f"  Total Chunks: {stats['total_chunks']}")
        print(f"  Document Types: {stats['document_types']}")
        print(f"  Vector Store Size: {stats['vector_store_size']}")
        return stats
    else:
        print(f"✗ Failed to get stats: {response.text}")
        return None


def list_chatbots():
    """List all chatbots"""
    url = f"{API_BASE_URL}/chatbots/"
    response = requests.get(url)
    
    if response.status_code == 200:
        chatbots = response.json()
        print(f"\n📋 Available Chatbots ({len(chatbots)}):")
        for bot in chatbots:
            print(f"  - {bot['name']} (ID: {bot['bot_id']})")
        return chatbots
    else:
        print(f"✗ Failed to list chatbots: {response.text}")
        return []


def main():
    """Main demonstration flow"""
    print("=" * 60)
    print("IntelliChatBot - Example Usage")
    print("=" * 60)
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code != 200:
            print("✗ Server is not responding. Please start the server first.")
            return
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to server. Please start the server first:")
        print("  Run: python main.py")
        return
    
    print("\n1. Creating a chatbot...")
    chatbot = create_chatbot(
        name="Product Support Bot",
        description="Answers questions about our products"
    )
    
    if not chatbot:
        return
    
    chatbot_id = chatbot['id']
    bot_id = chatbot['bot_id']
    
    print("\n2. Listing all chatbots...")
    list_chatbots()
    
    # Example: Upload a document (create a sample text file first)
    print("\n3. Creating sample document...")
    sample_file = "sample_knowledge.txt"
    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write("""
Product Information:
- Our main product is the XYZ Widget
- It comes in three colors: red, blue, and green
- Price: $99.99
- Warranty: 2 years
- Features: waterproof, durable, energy-efficient

Frequently Asked Questions:
Q: How do I reset the device?
A: Press and hold the power button for 10 seconds.

Q: What is the return policy?
A: You can return within 30 days for a full refund.

Q: How do I contact support?
A: Email support@example.com or call 1-800-SUPPORT
        """)
    
    print("\n4. Uploading document to knowledge base...")
    upload_document(chatbot_id, sample_file)
    
    # Wait a bit for processing
    print("\n⏳ Waiting for document processing...")
    time.sleep(3)
    
    print("\n5. Checking knowledge base stats...")
    get_chatbot_stats(chatbot_id)
    
    print("\n6. Testing chat functionality...")
    session_id = "demo-session-001"
    
    # Test questions
    questions = [
        "What colors does the XYZ Widget come in?",
        "What is the price?",
        "How do I reset the device?",
        "What is your return policy?"
    ]
    
    for question in questions:
        chat_with_bot(bot_id, question, session_id)
        time.sleep(1)
    
    print("\n" + "=" * 60)
    print("✓ Demo completed successfully!")
    print("=" * 60)
    print(f"\nYour chatbot is ready!")
    print(f"Bot ID: {bot_id}")
    print(f"\nTo integrate on your website, use this bot_id in widget.html")
    print(f"API Documentation: http://localhost:8000/docs")


if __name__ == "__main__":
    main()
