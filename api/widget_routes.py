from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from models import Chatbot, User
from utils.auth import get_current_user

router = APIRouter()

@router.get("/{bot_id}/integration")
def get_integration_code(
    bot_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate integration code for a chatbot"""
    
    # Verify bot exists and belongs to user
    bot = db.query(Chatbot).filter(
        Chatbot.id == bot_id,
        Chatbot.user_id == current_user.id
    ).first()
    
    if not bot:
        raise HTTPException(status_code=404, detail="Chatbot not found")
    
    # Generate integration codes
    html_script = f'''<script>
  window.CEREBULB_CONFIG = {{
    botId: "{bot_id}",
    apiUrl: "http://localhost:8000",
    position: "bottom-right",
    primaryColor: "#6366f1",
    title: "{bot.name}",
    theme: "light"
  }};
</script>
<script src="http://localhost:8000/static/js/widget.js" defer></script>'''

    react_component = f'''import {{ useEffect }} from 'react';

function ChatbotWidget() {{
  useEffect(() => {{
    const config = {{
      botId: "{bot_id}",
      apiUrl: "http://localhost:8000",
      position: "bottom-right",
      primaryColor: "#6366f1",
      title: "{bot.name}",
      theme: "light"
    }};
    
    window.CEREBULB_CONFIG = config;
    
    const script = document.createElement('script');
    script.src = 'http://localhost:8000/static/js/widget.js';
    script.defer = true;
    document.body.appendChild(script);
    
    return () => {{
      const existingScript = document.querySelector('script[src*="widget.js"]');
      if (existingScript) {{
        document.body.removeChild(existingScript);
      }}
    }};
  }}, []);
  
  return null;
}}

export default ChatbotWidget;'''

    vanilla_js = f'''// Add this to your HTML head or before closing body tag
const config = {{
  botId: "{bot_id}",
  apiUrl: "http://localhost:8000",
  position: "bottom-right",
  primaryColor: "#6366f1",
  title: "{bot.name}",
  theme: "light"
}};

window.CEREBULB_CONFIG = config;

const script = document.createElement('script');
script.src = 'http://localhost:8000/static/js/widget.js';
script.defer = true;
document.body.appendChild(script);'''

    return {
        "bot_id": bot_id,
        "bot_name": bot.name,
        "integration_codes": {
            "html": html_script,
            "react": react_component,
            "javascript": vanilla_js
        },
        "widget_url": "http://localhost:8000/static/js/widget.js",
        "configuration": {
            "botId": bot_id,
            "apiUrl": "http://localhost:8000",
            "position": "bottom-right",
            "primaryColor": "#6366f1",
            "title": bot.name,
            "theme": "light"
        }
    }

@router.get("/{bot_id}/embed")
def get_embed_code(
    bot_id: str,
    position: str = "bottom-right",
    theme: str = "light",
    primary_color: str = "#6366f1",
    db: Session = Depends(get_db)
):
    """Get embeddable widget code (public endpoint for embedding)"""
    
    # Verify bot exists and is active
    bot = db.query(Chatbot).filter(
        Chatbot.id == bot_id,
        Chatbot.is_active == True
    ).first()
    
    if not bot:
        raise HTTPException(status_code=404, detail="Chatbot not found or inactive")
    
    embed_code = f'''<script>
  window.CEREBULB_CONFIG = {{
    botId: "{bot_id}",
    apiUrl: "http://localhost:8000",
    position: "{position}",
    primaryColor: "{primary_color}",
    title: "{bot.name}",
    theme: "{theme}"
  }};
</script>
<script src="http://localhost:8000/static/js/widget.js" defer></script>'''

    return {
        "embed_code": embed_code,
        "bot_name": bot.name,
        "configuration": {
            "botId": bot_id,
            "position": position,
            "theme": theme,
            "primaryColor": primary_color,
            "title": bot.name
        }
    }