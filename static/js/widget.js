// IntelliChatBot Widget v2.1 - Compact, Modern & Responsive
(function () {
    'use strict';

    // ===== Default Config =====
    let config = {
        apiUrl: 'http://localhost:8000',
        botId: '',
        title: 'AI Assistant',
        theme: 'light',
        position: 'bottom-right',
        primaryColor: '#6366f1',
        welcomeMessage: '👋 Hi there! How can I help you today?',
        rateLimit: 1500,
    };

    // Merge with global config if available
    if (window.CEREBULB_CONFIG) {
        config = { ...config, ...window.CEREBULB_CONFIG };
    }

    let sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    let lastMessageTime = 0;

    // ===== Utility Functions =====
    function hexToRgba(hex, alpha) {
        const r = parseInt(hex.slice(1, 3), 16);
        const g = parseInt(hex.slice(3, 5), 16);
        const b = parseInt(hex.slice(5, 7), 16);
        return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    }

    function adjustColor(hex, amount) {
        const num = parseInt(hex.replace('#', ''), 16);
        const amt = Math.round(2.55 * amount);
        const R = (num >> 16) + amt;
        const G = (num >> 8 & 0x00FF) + amt;
        const B = (num & 0x0000FF) + amt;
        return '#' + (0x1000000 + (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 +
            (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 +
            (B < 255 ? B < 1 ? 0 : B : 255)).toString(16).slice(1);
    }

    function getPositionStyles() {
        const positions = {
            'bottom-right': 'bottom: 16px; right: 16px;',
            'bottom-left': 'bottom: 16px; left: 16px;',
            'top-right': 'top: 16px; right: 16px;',
            'top-left': 'top: 16px; left: 16px;'
        };
        return positions[config.position] || positions['bottom-right'];
    }

    function getWindowPosition() {
        const positions = {
            'bottom-right': 'bottom: 80px; right: 16px;',
            'bottom-left': 'bottom: 80px; left: 16px;',
            'top-right': 'top: 80px; right: 16px;',
            'top-left': 'top: 80px; left: 16px;'
        };
        return positions[config.position] || positions['bottom-right'];
    }

    // ===== CSS Injection =====
    function injectStyles() {
        if (document.getElementById('intelli-chatbot-styles')) return;
        const style = document.createElement('style');
        style.id = 'intelli-chatbot-styles';

        const primaryColor = config.primaryColor || '#6366f1';
        const secondaryColor = adjustColor(primaryColor, 20);
        const buttonShadow = hexToRgba(primaryColor, 0.4);
        const buttonHoverShadow = hexToRgba(primaryColor, 0.5);
        const positionStyles = getPositionStyles();
        const windowPosition = getWindowPosition();

        style.textContent = `
      .chatbot-widget {
        position: fixed;
        ${positionStyles}
        z-index: 9999;
        font-family: 'Inter', system-ui, sans-serif;
      }
      .chatbot-button {
        width: 54px;
        height: 54px;
        border-radius: 50%;
        background: linear-gradient(135deg, ${primaryColor}, ${secondaryColor});
        border: none;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 6px 20px ${buttonShadow};
        transition: all 0.3s ease;
      }
      .chatbot-button:hover {
        transform: scale(1.08);
        box-shadow: 0 8px 28px ${buttonHoverShadow};
      }
      .chatbot-button svg {
        fill: white;
        width: 26px;
        height: 26px;
      }

      .chatbot-window {
        display: none;
        position: fixed;
        ${windowPosition}
        width: 320px;
        height: 420px;
        background: var(--bg);
        border-radius: 14px;
        box-shadow: 0 14px 45px rgba(0, 0, 0, 0.25);
        flex-direction: column;
        overflow: hidden;
        animation: slideUp 0.3s ease;
      }

      @keyframes slideUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
      }

      .chatbot-window.open { display: flex; }

      .chatbot-header {
        background: linear-gradient(135deg, ${primaryColor}, ${secondaryColor});
        color: white;
        padding: 12px 16px;
        font-weight: 600;
        font-size: 15px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .chatbot-header button {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        font-size: 20px;
      }

      .chatbot-messages {
        flex: 1;
        overflow-y: auto;
        padding: 10px 14px;
        background: var(--msg-bg);
        display: flex;
        flex-direction: column;
        gap: 8px;
        scroll-behavior: smooth;
      }

      .message {
        display: flex;
        align-items: flex-start;
      }

      .message.user {
        justify-content: flex-end;
      }

      .message-content {
        max-width: 80%;
        padding: 8px 12px;
        border-radius: 14px;
        line-height: 1.4;
        font-size: 13px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.1);
        word-break: break-word;
      }

      .message.bot .message-content {
        background: var(--bot-bg);
        color: var(--bot-color);
      }

      .message.user .message-content {
        background: linear-gradient(135deg, ${primaryColor}, ${secondaryColor});
        color: white;
      }

      .chatbot-input {
        display: flex;
        padding: 10px;
        background: var(--bg);
        border-top: 1px solid #e2e8f0;
        gap: 8px;
      }

      .chatbot-input input {
        flex: 1;
        border: 1px solid #cbd5e1;
        border-radius: 20px;
        padding: 8px 12px;
        font-size: 13px;
        outline: none;
        background: var(--input-bg);
        color: var(--color);
      }

      .chatbot-input button {
        background: linear-gradient(135deg, ${primaryColor}, ${secondaryColor});
        border: none;
        color: white;
        border-radius: 20px;
        padding: 8px 16px;
        font-size: 13px;
        cursor: pointer;
        transition: transform 0.2s;
      }

      .chatbot-input button:hover {
        transform: translateY(-2px);
      }

      .chatbot-loading {
        display: none;
        padding: 8px 14px;
        color: #94a3b8;
        font-style: italic;
        font-size: 12px;
      }

      .chatbot-loading.active {
        display: block;
      }

      :root {
        --bg: #ffffff;
        --msg-bg: #f8fafc;
        --input-bg: #ffffff;
        --color: #1e293b;
        --bot-bg: #f1f5f9;
        --bot-color: #1e293b;
      }

      .dark {
        --bg: #1e293b;
        --msg-bg: #0f172a;
        --input-bg: #1e293b;
        --color: #f1f5f9;
        --bot-bg: #334155;
        --bot-color: #f1f5f9;
      }

      @media(max-width:480px) {
        .chatbot-window {
          width: calc(100vw - 30px);
          height: 70vh;
          right: 15px;
          bottom: 70px;
        }
      }
    `;
        document.head.appendChild(style);
    }

    // ===== HTML Injection =====
    function injectHTML() {
        const container = document.createElement('div');
        container.innerHTML = `
      <div class="chatbot-widget">
        <button class="chatbot-button" id="chatbot-toggle">
          <svg viewBox="0 0 24 24"><path d="M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"/></svg>
        </button>

        <div class="chatbot-window ${config.theme === 'dark' ? 'dark' : ''}" id="chatbot-window">
          <div class="chatbot-header">
            <span id="chatbot-title">${config.title}</span>
            <button id="chatbot-close">×</button>
          </div>

          <div class="chatbot-messages" id="chatbot-messages"></div>
          <div class="chatbot-loading" id="chatbot-loading">💭 Thinking...</div>

          <div class="chatbot-input">
            <input id="chatbot-input" placeholder="Type here...">
            <button id="chatbot-send">Send</button>
          </div>
        </div>
      </div>
    `;
        document.body.appendChild(container.firstElementChild);

        // Welcome message
        if (config.welcomeMessage) addMessage(config.welcomeMessage, 'bot');
    }

    // ===== Event Listeners =====
    function setupListeners() {
        document.getElementById('chatbot-toggle').addEventListener('click', toggleChat);
        document.getElementById('chatbot-close').addEventListener('click', closeChat);
        document.getElementById('chatbot-send').addEventListener('click', sendMessage);
        document.getElementById('chatbot-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
    }

    function toggleChat() {
        document.getElementById('chatbot-window').classList.toggle('open');
    }
    function closeChat() {
        document.getElementById('chatbot-window').classList.remove('open');
    }

    // ===== Chat Logic =====
    async function sendMessage() {
        const now = Date.now();
        if (now - lastMessageTime < config.rateLimit) return;
        lastMessageTime = now;

        const input = document.getElementById('chatbot-input');
        const message = input.value.trim();
        if (!message) return;

        addMessage(message, 'user');
        input.value = '';

        const loader = document.getElementById('chatbot-loading');
        loader.classList.add('active');

        try {
            const apiUrl = config.apiUrl.endsWith('/api') ? config.apiUrl : `${config.apiUrl}/api`;
            const res = await fetch(`${apiUrl}/chat/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ bot_id: config.botId, message, session_id: sessionId }),
            });
            const data = await res.json();
            const botResponse =
                data.bot_response || data.response || '🤖 Sorry, I couldn’t understand that.';
            await typeMessage(botResponse);
        } catch (err) {
            addMessage('⚠️ Error: ' + err.message, 'bot');
        } finally {
            loader.classList.remove('active');
        }
    }

    function addMessage(text, sender) {
        const container = document.getElementById('chatbot-messages');
        const msg = document.createElement('div');
        msg.className = `message ${sender}`;
        const content = document.createElement('div');
        content.className = 'message-content';
        content.textContent = text;
        msg.appendChild(content);
        container.appendChild(msg);
        container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
    }

    async function typeMessage(text) {
        const container = document.getElementById('chatbot-messages');
        const msg = document.createElement('div');
        msg.className = 'message bot';
        const content = document.createElement('div');
        content.className = 'message-content';
        msg.appendChild(content);
        container.appendChild(msg);

        for (let i = 0; i < text.length; i++) {
            content.textContent = text.slice(0, i + 1);
            container.scrollTo({ top: container.scrollHeight });
            await new Promise((r) => setTimeout(r, 8));
        }
    }

    // ===== Init =====
    function init() {
        // Validate required config
        if (!config.botId) {
            console.error('CEREBULB Widget: botId is required');
            return;
        }

        injectStyles();
        injectHTML();
        setupListeners();
    }

    window.IntelliChatBot = {
        config: (opts) => Object.assign(config, opts),
        open: () => document.getElementById('chatbot-window').classList.add('open'),
        close: closeChat,
    };

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
