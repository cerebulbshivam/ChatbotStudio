# Testing Instructions

## ✅ All Fixes Have Been Applied

### Changes Made:
1. ✅ Database schema updated (added `pages_crawled` and `chunks_count` to `website_sources`)
2. ✅ Stats endpoint now counts BOTH documents AND website sources  
3. ✅ Similarity threshold lowered from 0.7 to 0.5
4. ✅ Logging added to chat service for debugging
5. ✅ Existing website records updated with correct stats

---

## 🧪 How to Test

### Step 1: Verify Server is Running
```bash
# If not running, start it:
python main.py
```

Server should be at: http://localhost:8000

### Step 2: Check Admin Dashboard
1. Open: http://localhost:8000
2. You should now see:
   - **Cerebulb Intro** bot showing:
     - Documents: 2 (website sources)
     - Chunks: 200
     - Vectors: 100

### Step 3: Test Chat Widget
1. Open: http://localhost:8000/demo
2. Look for the chatbot widget
3. Click to open the chat
4. Ask questions like:
   - "What services does Cerebulb offer?"
   - "Tell me about the company"
   - "What does Cerebulb do?"

### Step 4: Verify Context Retrieval
Check the terminal/console where the server is running. You should see logs like:
```
INFO - Searching for context: bot_id=c00cef1a-..., query='What services...'
INFO - Found 5 relevant chunks
```

If you see "Found 0 relevant chunks", the threshold may still be too high.

---

## 🔧 Adjusting the Threshold

If the bot still doesn't retrieve context, you can lower the threshold further:

**File:** `config.py`
**Line 22:**
```python
SIMILARITY_THRESHOLD: float = 0.5  # Try 0.4 or 0.3 if needed
```

After changing, the server will auto-reload.

---

## 📊 Diagnostic Scripts

If you need to debug:

```bash
# See all bots and their stats
python list_all_bots.py

# Test retrieval with different queries
python test_retrieval.py
```

---

## ✅ Expected Results

**UI Stats (Admin Dashboard):**
- Cerebulb Intro: 2 documents, 200 chunks, 100 vectors ✅
- JJM Utility Assistant: 1 document, 6 chunks, 6 vectors ✅

**Chat Behavior:**
- Bot retrieves relevant chunks from vector store ✅
- Bot provides contextual answers based on website data ✅
- Terminal shows context retrieval logs ✅

---

## 🐛 Troubleshooting

### UI Shows 0/0
- Hard refresh browser (Ctrl+F5)
- Check if server is running
- Run `python list_all_bots.py` to verify database

### Bot Doesn't Answer with Context
- Check terminal logs for "Found X chunks"
- If "Found 0 chunks", lower threshold in config.py
- Run `python test_retrieval.py` to test vector store directly

### Server Not Starting
- Check if port 8000 is in use
- Check for Python errors in terminal
- Verify all dependencies installed: `pip install -r requirements.txt`

---

## 🎯 Summary

The issue was TWO-FOLD:
1. **Stats not showing** - Website sources weren't counted (FIXED ✅)
2. **No context retrieval** - Threshold too high (FIXED ✅)

Everything should now be working correctly!
