# Client Integration Guide

## Quick Setup for Clients

### Step 1: Get Your Bot ID
Your organization will provide you with a unique `bot_id` after setting up your chatbot.

### Step 2: Add to Your Website
Copy this code before the closing `</body>` tag:

```html
<!-- IntelliChatBot Widget -->
<div id="intellichatbot-root"></div>
<script src="https://your-server.com/widget.html"></script>
<script>
  IntelliChatBot.config({
    apiUrl: 'https://your-api-server.com/api',
    botId: 'YOUR_BOT_ID_HERE',
    title: 'AI Assistant'
  });
</script>
```

### Step 3: Customize (Optional)
You can customize colors, position, and size by modifying the widget CSS.

## For Developers

### API Endpoints
- Create chatbot: `POST /api/chatbots/`
- Upload documents: `POST /api/documents/{chatbot_id}/upload`
- Add website: `POST /api/documents/{chatbot_id}/website`
- Chat: `POST /api/chat/`

### Example: Create Chatbot
```bash
curl -X POST "http://localhost:8000/api/chatbots/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Support Bot", "description": "Customer support"}'
```

### Example: Upload Document
```bash
curl -X POST "http://localhost:8000/api/documents/1/upload" \
  -F "file=@document.pdf"
```

### Example: Chat
```bash
curl -X POST "http://localhost:8000/api/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "bot_id": "abc-123",
    "message": "How can I help?",
    "session_id": "user-001"
  }'
```

## Managing Multiple Clients

Each client gets:
1. Unique chatbot instance
2. Isolated knowledge base
3. Separate bot_id for integration
4. Individual document storage

## Support

For issues or questions, refer to the main README.md or API documentation at `/docs`
