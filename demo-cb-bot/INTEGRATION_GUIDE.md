# 🚀 Complete Chatbot Integration Guide

## 📋 Table of Contents
1. [Quick Start](#quick-start)
2. [How It Works](#how-it-works)
3. [Step-by-Step Integration](#step-by-step-integration)
4. [Platform-Specific Guides](#platform-specific-guides)
5. [Advanced Configuration](#advanced-configuration)
6. [Troubleshooting](#troubleshooting)

---

## 🎯 Quick Start

### Your Integration Code:
```html
<script src="http://localhost:8000/static/js/widget.js"></script>
<script>
  IntelliChatBot.config({
    apiUrl: 'http://localhost:8000/api',
    botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
    title: 'Cerebulb Intro'
  });
</script>
```

**Where to paste?** 
→ Just before the closing `</body>` tag of your HTML file.

---

## 🔍 How It Works

### The Two-Step Process:

#### Step 1: Load the Widget
```html
<script src="http://localhost:8000/widget.html"></script>
```
This loads the chatbot interface (button + chat window).

#### Step 2: Configure Your Bot
```html
<script>
  IntelliChatBot.config({
    apiUrl: 'http://localhost:8000/api',      // Your API endpoint
    botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',  // Your unique Bot ID
    title: 'Cerebulb Intro'                   // Bot display name
  });
</script>
```
This connects to YOUR specific chatbot with YOUR knowledge base.

---

## 📝 Step-by-Step Integration

### For a New Website:

**1. Get Your Bot ID**
   - Open admin dashboard: http://localhost:8000
   - Click on your chatbot
   - Copy the Bot ID (e.g., `e9dc6329-6069-4872-87ec-6a01b260371b`)

**2. Create Your HTML File**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>My Website</title>
    <!-- Your CSS here -->
</head>
<body>
    <!-- Your content here -->
    <h1>Welcome!</h1>
    <p>My website content...</p>

    <!-- Paste integration code here -->
    <script src="http://localhost:8000/widget.html"></script>
    <script>
      IntelliChatBot.config({
        apiUrl: 'http://localhost:8000/api',
        botId: 'YOUR_BOT_ID_HERE',  // ← Paste your Bot ID
        title: 'Customer Support'
      });
    </script>
</body>
</html>
```

**3. Test It**
   - Open your HTML file in a browser
   - Look for purple chat button (bottom-right)
   - Click and start chatting!

### For an Existing Website:

**1. Locate the closing `</body>` tag** in your HTML

**2. Paste the integration code** just before it:
```html
    <!-- Your existing content -->
    
    <!-- Chatbot Integration -->
    <script src="http://localhost:8000/widget.html"></script>
    <script>
      IntelliChatBot.config({
        apiUrl: 'http://localhost:8000/api',
        botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
        title: 'Cerebulb Intro'
      });
    </script>
</body>
</html>
```

**3. Save and refresh** your browser

---

## 🌐 Platform-Specific Guides

### WordPress

**Method 1: Theme Footer**
1. Go to **Appearance → Theme Editor**
2. Open `footer.php`
3. Paste code before `</body>`
4. Save

**Method 2: Plugin**
1. Install "Insert Headers and Footers" plugin
2. Go to **Settings → Insert Headers and Footers**
3. Paste code in "Scripts in Footer"
4. Save

### React

**In your main component (App.js or index.html):**

```jsx
// App.js
import { useEffect } from 'react';

function App() {
  useEffect(() => {
    // Load widget script
    const script1 = document.createElement('script');
    script1.src = 'http://localhost:8000/widget.html';
    document.body.appendChild(script1);

    // Configure bot
    script1.onload = () => {
      window.IntelliChatBot.config({
        apiUrl: 'http://localhost:8000/api',
        botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
        title: 'Cerebulb Intro'
      });
    };
  }, []);

  return (
    <div className="App">
      {/* Your components */}
    </div>
  );
}
```

### Next.js

**In `_app.js` or `_document.js`:**

```jsx
// _app.js
import { useEffect } from 'react';

function MyApp({ Component, pageProps }) {
  useEffect(() => {
    const script = document.createElement('script');
    script.src = 'http://localhost:8000/widget.html';
    script.async = true;
    document.body.appendChild(script);

    script.onload = () => {
      if (window.IntelliChatBot) {
        window.IntelliChatBot.config({
          apiUrl: 'http://localhost:8000/api',
          botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
          title: 'Cerebulb Intro'
        });
      }
    };
  }, []);

  return <Component {...pageProps} />;
}
```

### Shopify

1. Go to **Online Store → Themes**
2. Click **Actions → Edit Code**
3. Open `theme.liquid`
4. Scroll to bottom, find `</body>`
5. Paste code before `</body>`
6. Save

### Wix

1. Click **Settings** (gear icon)
2. Go to **Custom Code**
3. Click **+ Add Custom Code**
4. Paste the integration code
5. Set to load on **All Pages**
6. Set position to **Body - end**
7. Save

### Squarespace

1. Go to **Settings → Advanced → Code Injection**
2. Paste code in **Footer** section
3. Save

---

## ⚙️ Advanced Configuration

### All Available Options:

```javascript
IntelliChatBot.config({
  // Required
  apiUrl: 'http://localhost:8000/api',
  botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
  
  // Optional
  title: 'Customer Support',           // Chat header title
  welcomeMessage: 'Hello! How can I help?',  // First message (if customized)
});
```

### Programmatic Control:

```javascript
// Open chatbot automatically
IntelliChatBot.open();

// Close chatbot
IntelliChatBot.close();

// Example: Open on button click
document.getElementById('help-btn').addEventListener('click', () => {
  IntelliChatBot.open();
});

// Example: Open after 5 seconds
setTimeout(() => {
  IntelliChatBot.open();
}, 5000);

// Example: Open for new visitors
if (!localStorage.getItem('visited')) {
  setTimeout(() => IntelliChatBot.open(), 2000);
  localStorage.setItem('visited', 'true');
}
```

### Custom Triggers:

```html
<!-- Custom button to open chat -->
<button onclick="IntelliChatBot.open()">
  💬 Chat with us
</button>

<!-- Help link -->
<a href="#" onclick="event.preventDefault(); IntelliChatBot.open();">
  Need help?
</a>

<!-- Floating help button -->
<div style="position: fixed; top: 20px; right: 100px;">
  <button onclick="IntelliChatBot.open()" 
          style="padding: 10px 20px; background: #667eea; color: white; border: none; border-radius: 20px; cursor: pointer;">
    💬 Live Support
  </button>
</div>
```

---

## 🚀 Production Deployment

### Update for Production:

**Development (localhost):**
```javascript
apiUrl: 'http://localhost:8000/api',
```
```html
<script src="http://localhost:8000/widget.html"></script>
```

**Production (your domain):**
```javascript
apiUrl: 'https://api.yourdomain.com/api',
```
```html
<script src="https://api.yourdomain.com/widget.html"></script>
```

### Complete Production Example:

```html
<!-- Production-ready integration -->
<script src="https://chatbot.cerebulb.com/widget.html"></script>
<script>
  IntelliChatBot.config({
    apiUrl: 'https://chatbot.cerebulb.com/api',
    botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
    title: 'Cerebulb Support'
  });
</script>
```

---

## 🐛 Troubleshooting

### Issue: Chat button not showing

**Check:**
1. ✅ Server running at http://localhost:8000
2. ✅ Script tag is before `</body>`
3. ✅ No JavaScript errors in console (F12)
4. ✅ Bot ID is correct

**Fix:**
```html
<!-- Verify both scripts are present -->
<script src="http://localhost:8000/widget.html"></script>
<script>
  console.log('Loading chatbot...'); // Add debug log
  IntelliChatBot.config({
    apiUrl: 'http://localhost:8000/api',
    botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
    title: 'Cerebulb Intro'
  });
  console.log('Chatbot configured!'); // Add debug log
</script>
```

### Issue: Chatbot not responding

**Check:**
1. ✅ Chatbot is **Active** (not paused) in admin dashboard
2. ✅ Knowledge base has documents uploaded
3. ✅ Bot ID matches dashboard
4. ✅ API server is running

**Test:**
```javascript
// Test API connection
fetch('http://localhost:8000/api/chatbots/')
  .then(r => r.json())
  .then(data => console.log('Chatbots:', data))
  .catch(err => console.error('API Error:', err));
```

### Issue: Wrong chatbot responding

**Fix:**
- Double-check Bot ID in admin dashboard
- Copy exact Bot ID (including dashes)
- Update in config:

```javascript
botId: 'e9dc6329-6069-4872-87ec-6a01b260371b', // ← Exact match
```

### Issue: CORS errors

**If using different domain:**
- Server must allow CORS from your domain
- Update server CORS settings
- Or deploy on same domain

### Issue: Widget styling conflicts

**If widget looks broken:**
```html
<!-- Add to reset widget styles -->
<style>
  .chatbot-widget * {
    all: initial;
    * {
      font-family: inherit;
    }
  }
</style>
```

---

## 📊 Best Practices

### ✅ Do's:
- Upload relevant documents to knowledge base
- Test on multiple browsers
- Monitor conversation logs
- Keep bot title clear and professional
- Add bot to all pages for consistency

### ❌ Don'ts:
- Don't use multiple bots on same page
- Don't modify widget.html without backup
- Don't forget to update Bot ID
- Don't hardcode sensitive data in frontend

---

## 🎯 Next Steps

1. **Upload Content**
   - Add FAQs, product docs, policies
   - Upload via admin dashboard
   - Test responses

2. **Customize Appearance**
   - Edit `widget.html` for custom colors
   - Adjust position, size, theme
   - Match your brand

3. **Monitor & Improve**
   - Check conversation logs
   - Identify common questions
   - Add more relevant content
   - Improve response quality

4. **Deploy**
   - Update URLs for production
   - Test thoroughly
   - Go live!

---

## 📞 Support Resources

- **Admin Dashboard**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Demo Website**: Open `index.html` in this folder
- **Server Logs**: Check terminal where server is running

---

## ✨ Success Checklist

Before going live, verify:

- [ ] Server is running
- [ ] Bot ID is correct
- [ ] Chatbot is Active in dashboard
- [ ] Knowledge base has documents
- [ ] Widget appears on page
- [ ] Chat opens/closes properly
- [ ] Messages send and receive
- [ ] Responses are relevant
- [ ] Mobile responsive
- [ ] Production URLs updated

---

**You're all set!** 🎉

Your chatbot is now integrated and ready to serve your customers with intelligent, context-aware responses powered by your custom knowledge base!

**Cerebulb India Pvt Ltd** - Simple Integration, Powerful AI! 🚀
