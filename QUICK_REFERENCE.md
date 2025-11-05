# IntelliChatBot - Quick Reference Card

## 🚀 Start Server
```bash
python main.py
```
**Access:** http://localhost:8000/docs

## 📋 Common Commands

### Create Chatbot
```bash
curl -X POST http://localhost:8000/api/chatbots/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Bot Name", "description": "Description"}'
```

### Upload Document
```bash
curl -X POST http://localhost:8000/api/documents/1/upload \
  -F "file=@document.pdf"
```

### Add Website
```bash
curl -X POST http://localhost:8000/api/documents/1/website \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### Chat
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"bot_id": "your-id", "message": "Hello", "session_id": "user1"}'
```

### List Chatbots
```bash
curl http://localhost:8000/api/chatbots/
```

### Get Stats
```bash
curl http://localhost:8000/api/chatbots/1/stats
```

## 🌐 Widget Integration

```html
<script src="http://your-server.com/widget.html"></script>
<script>
  IntelliChatBot.config({
    apiUrl: 'http://your-server.com/api',
    botId: 'YOUR_BOT_ID',
    title: 'Support'
  });
</script>
```

## 📊 Supported File Types
- PDF (.pdf)
- Word (.docx, .doc)
- Excel (.xlsx, .xls)
- CSV (.csv)
- JSON (.json)
- Text (.txt)
- Websites (URLs)

## ⚙️ Configuration (.env)
```
GROQ_API_KEY=your_key_here
DEFAULT_LLM_MODEL=llama-3.1-8b-instant
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5
SIMILARITY_THRESHOLD=0.7
```

## 🎯 Typical Workflow

1. Create chatbot → Get `bot_id`
2. Upload documents/websites
3. Wait for processing (check status)
4. Integrate widget on website
5. Users start chatting!

## 📁 Key Files
- `main.py` - Start here
- `config.py` - Configuration
- `.env` - Environment variables
- `widget.html` - Client widget
- `example_usage.py` - Full demo

## 🔧 Troubleshooting

**Server won't start?**
- Check if port 8000 is free
- Verify virtual environment is activated
- Check GROQ_API_KEY in .env

**No answers from bot?**
- Ensure documents are uploaded
- Check processing status
- Verify bot_id is correct
- Lower SIMILARITY_THRESHOLD

**Widget not working?**
- Check bot_id in widget config
- Verify CORS settings
- Check browser console for errors

## 📚 Documentation
- README.md - Full guide
- QUICKSTART.md - 5-minute start
- TECH_STACK.md - Architecture
- SETUP_COMPLETE.md - Setup status

## 🎨 Customization

**Change Colors:**
```css
background: linear-gradient(135deg, #YOUR_COLOR1, #YOUR_COLOR2);
```

**Change Position:**
```css
.chatbot-widget {
  bottom: 20px;
  right: 20px;  /* or left: 20px */
}
```

**Change Model:**
```env
DEFAULT_LLM_MODEL=llama-3.1-70b-versatile
```

---
**Server Status:** ✅ Running on http://localhost:8000
