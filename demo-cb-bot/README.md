# 🎉 Cerebulb Demo Website with Chatbot Integration

## 📁 What's Inside

This folder contains a **complete demo website** showing exactly how to integrate your Cerebulb chatbot on any website.

### Files:
- **`index.html`** - Complete demo website with chatbot integrated
- **`styles.css`** - Beautiful, professional styling
- **`README.md`** - This file (integration guide)

---

## 🚀 Quick Start

### Step 1: Open the Demo
Simply open `index.html` in your web browser:

```bash
# Navigate to the demo folder
cd demo-cb-bot

# Open in browser (choose one):
# Windows:
start index.html

# Mac:
open index.html

# Linux:
xdg-open index.html
```

**Or** double-click `index.html` in File Explorer.

### Step 2: See the Chatbot in Action
1. The page will load with a beautiful business website
2. Look for the **purple chat button** in the bottom-right corner
3. Click it to open the chatbot
4. Start chatting with "Cerebulb Intro" bot!

---

## 💡 How the Integration Works

### The Integration Code (Lines 173-184 in index.html):

```html
<!-- Step 1: Include the chatbot widget script -->
<script src="http://localhost:8000/static/js/widget.js"></script>

<!-- Step 2: Configure your chatbot -->
<script>
    IntelliChatBot.config({
        apiUrl: 'http://localhost:8000/api',
        botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
        title: 'Cerebulb Intro'
    });
</script>
```

**That's it!** Just 2 simple steps:

1. **Include the widget script** - Loads the chatbot interface
2. **Configure with your Bot ID** - Connects to your specific chatbot

---

## 🔧 Using This on Your Own Website

### For ANY Website:

1. **Copy these lines** from the demo `index.html` (lines 173-184)
2. **Paste before closing `</body>` tag** in your website
3. **Update the Bot ID** to match your chatbot
4. **Done!** Your chatbot is live

### Example for Your Website:

```html
<!DOCTYPE html>
<html>
<head>
    <title>My Website</title>
    <!-- Your existing head content -->
</head>
<body>
    <!-- Your website content here -->
    <h1>Welcome to My Website</h1>
    <p>Your content...</p>

    <!-- ============================================ -->
    <!-- CHATBOT INTEGRATION - Paste this code here -->
    <!-- ============================================ -->
    <script src="http://localhost:8000/static/js/widget.js"></script>
    <script>
        IntelliChatBot.config({
            apiUrl: 'http://localhost:8000/api',
            botId: 'YOUR_BOT_ID_HERE',  // ← Replace with your actual Bot ID
            title: 'Your Bot Name'       // ← Optional: Custom title
        });
    </script>
    <!-- ============================================ -->

</body>
</html>
```

---

## 🎨 Customization Options

### Change the Configuration:

```javascript
IntelliChatBot.config({
    // Required: Your API endpoint
    apiUrl: 'http://localhost:8000/api',
    
    // Required: Your unique Bot ID (from admin dashboard)
    botId: 'e9dc6329-6069-4872-87ec-6a01b260371b',
    
    // Optional: Custom chatbot title
    title: 'Customer Support',
    
    // More options available in the widget code
});
```

### Programmatic Control:

```javascript
// Open the chatbot programmatically
IntelliChatBot.open();

// Close the chatbot
IntelliChatBot.close();

// Example: Open chatbot when user clicks a button
document.getElementById('help-button').addEventListener('click', () => {
    IntelliChatBot.open();
});
```

---

## 🌐 For Production Deployment

When you deploy to production, update the URLs:

### Replace:
```javascript
apiUrl: 'http://localhost:8000/api'
```

### With your production URL:
```javascript
apiUrl: 'https://yourdomain.com/api'
```

### And replace:
```html
<script src="http://localhost:8000/widget.html"></script>
```

### With:
```html
<script src="https://yourdomain.com/widget.html"></script>
```

---

## 📋 Features in the Demo

### Website Features:
- ✅ Professional business website design
- ✅ Responsive layout (mobile-friendly)
- ✅ Modern gradient color scheme
- ✅ Multiple sections (Hero, About, Services, Contact)
- ✅ Contact form
- ✅ Smooth scrolling navigation

### Chatbot Features:
- ✅ Floating chat button (bottom-right)
- ✅ Beautiful purple gradient theme
- ✅ Smooth open/close animations
- ✅ Message history
- ✅ Real-time responses
- ✅ Loading indicators
- ✅ Session management
- ✅ Mobile responsive

---

## 🎯 Testing the Chatbot

### Try These Questions:
1. "What services does Cerebulb offer?"
2. "Tell me about your AI chatbot solutions"
3. "How can I contact Cerebulb?"
4. "What is your pricing?"

*(Responses depend on what documents you've uploaded to the "Cerebulb Intro" chatbot)*

---

## 📂 File Structure

```
demo-cb-bot/
├── index.html        # Main demo website
├── styles.css        # Professional styling
└── README.md         # This guide
```

---

## 🔗 Integration Platforms

This chatbot integration works with:

- ✅ **Static HTML websites** (like this demo)
- ✅ **WordPress** (paste in footer/theme)
- ✅ **React** (add to App.js or index.html)
- ✅ **Vue.js** (add to main template)
- ✅ **Angular** (add to index.html)
- ✅ **Next.js** (add to _app.js or layout)
- ✅ **Shopify** (add to theme.liquid)
- ✅ **Wix** (Custom Code widget)
- ✅ **Squarespace** (Code Injection)
- ✅ **Any website** that allows custom JavaScript!

---

## 🎨 Widget Appearance

### Default Look:
- **Position**: Bottom-right corner
- **Button**: Purple gradient circle with chat icon
- **Window**: 380px × 600px rounded card
- **Colors**: Purple (#667eea) to Dark Purple (#764ba2)

### Modify Appearance:
Edit the `widget.html` file in the main project folder to customize colors, size, position, etc.

---

## 🚀 Next Steps

### 1. **Customize Your Chatbot**
- Upload documents in the admin dashboard
- Add website URLs
- Train with your content

### 2. **Test on Your Website**
- Copy the integration code
- Paste into your website
- Replace the Bot ID
- Test it live!

### 3. **Create More Chatbots**
- Go to admin dashboard
- Create different bots for different purposes
- Each gets its own unique Bot ID

### 4. **Deploy to Production**
- Update URLs to production domain
- Test thoroughly
- Go live!

---

## 💡 Tips for Best Results

### Upload Relevant Content:
- Upload FAQs, product docs, service descriptions
- Add your website URLs
- Include pricing information
- Add company policies

### Test Thoroughly:
- Ask common customer questions
- Check response quality
- Verify all features work
- Test on mobile devices

### Monitor Usage:
- Check conversation logs in admin dashboard
- Identify common questions
- Add more relevant content
- Improve responses

---

## 🆘 Troubleshooting

### Chatbot button not appearing?
- Check if server is running (`http://localhost:8000`)
- Verify Bot ID is correct
- Check browser console for errors
- Ensure widget script loaded

### Chatbot not responding?
- Verify server is running
- Check Bot ID matches dashboard
- Ensure chatbot is Active (not paused)
- Check if knowledge base has documents

### Widget looks broken?
- Clear browser cache
- Check for CSS conflicts
- Verify widget.html loaded correctly

---

## 📞 Support

For issues or questions:
- Check admin dashboard at `http://localhost:8000`
- Review API documentation
- Test with different browsers
- Check server logs

---

## 🎉 Success!

You now have a **fully functional demo website** with your **AI chatbot integrated**!

### What You Learned:
✅ How to integrate chatbot in 2 simple steps  
✅ How to configure Bot ID and settings  
✅ How to customize the appearance  
✅ How to deploy on any website  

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

**Copy this code and use it anywhere!** 🚀

---

**Cerebulb India Pvt Ltd** - Making AI integration simple and powerful! ✨
