#!/usr/bin/env python3
"""
🌐 Simple Web Interface für den Bot - Keine Telegram API nötig!
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path
import sys

# Bot-Code importieren
sys.path.insert(0, str(Path(__file__).resolve().parent))
from telegram_sommelier import TelegramSommelierBot, SommelierContext

# Einfacher HTML-Interface
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>🍷 Master Sommelier AI</title>
    <meta charset="utf-8">
    <style>
        body { font-family: -apple-system, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; background: #1a1a2e; color: #fff; }
        h1 { color: #e94560; }
        .chat { background: #16213e; border-radius: 10px; padding: 20px; min-height: 300px; margin: 20px 0; }
        .message { margin: 10px 0; padding: 10px; border-radius: 8px; }
        .user { background: #0f3460; text-align: right; }
        .bot { background: #e94560; }
        input { width: 80%; padding: 10px; border: none; border-radius: 5px; font-size: 16px; }
        button { width: 18%; padding: 10px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; }
        .command { display: inline-block; margin: 5px; padding: 5px 10px; background: #0f3460; border-radius: 15px; cursor: pointer; font-size: 12px; }
    </style>
</head>
<body>
    <h1>🍷 Master Sommelier AI</h1>
    <p>Dein persönlicher AI Concierge</p>
    
    <div class="chat" id="chat">
        <div class="message bot">🤖 Willkommen! Gib einen Befehl ein oder schreibe mir etwas.</div>
    </div>
    
    <div>
        <span class="command" onclick="sendCmd('/start')">/start</span>
        <span class="command" onclick="sendCmd('/help')">/help</span>
        <span class="command" onclick="sendCmd('/level')">/level</span>
        <span class="command" onclick="sendCmd('/progress')">/progress</span>
        <span class="command" onclick="sendCmd('/challenge')">/challenge</span>
    </div>
    
    <br>
    <input type="text" id="input" placeholder="Nachricht eingeben..." onkeypress="if(event.key==='Enter')send()">
    <button onclick="send()">Senden</button>

    <script>
        async function send() {
            const input = document.getElementById('input');
            const msg = input.value.trim();
            if (!msg) return;
            
            addMessage(msg, 'user');
            input.value = '';
            
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: msg})
            });
            const data = await response.json();
            addMessage(data.response, 'bot');
        }
        
        function sendCmd(cmd) {
            document.getElementById('input').value = cmd;
            send();
        }
        
        function addMessage(text, type) {
            const chat = document.getElementById('chat');
            const div = document.createElement('div');
            div.className = 'message ' + type;
            div.innerHTML = text.replace(/\\n/g, '<br>');
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }
    </script>
</body>
</html>
"""


class BotHandler(BaseHTTPRequestHandler):
    def __init__(self, bot, *args, **kwargs):
        self.bot = bot
        super().__init__(*args, **kwargs)

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/api/chat":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode())

            # Hier würden wir den Bot aufrufen
            response = self.process_message(data["message"])

            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"response": response}).encode())

    def process_message(self, msg):
        """Einfache Nachrichtenverarbeitung ohne Telegram"""
        if msg == "/start":
            return """🍷 **Welcome to Master Sommelier AI**

🎯 Mission: Build measurable AI learning systems

Verfügbare Commands:
• /level - Dein Leadership Level
• /progress - XP & Fortschritt  
• /challenge - Tägliche Challenge
• /help - Alle Commands"""

        elif msg == "/level":
            return """🎯 **Your Leadership Level**

📋 Level 1: Position (25%)
⭐ XP: 245 | 🔥 Streak: 3 days

Nächstes Level: 🤝 Permission (500 XP nötig)"""

        elif msg == "/progress":
            return """📈 **Progress Dashboard**

🏅 Level: 2 | XP: 245
📊 Fortschritt: ███░░░░░░░ 25%

🎖️ Badges: 🔰 Explorer, 💡 Contributor"""

        elif msg == "/challenge":
            return """🎯 Daily Challenge

Heute: Teile eine Resource mit der Community
💰 Reward: 50 XP

Status: ⏳ Noch nicht abgeschlossen"""

        elif msg == "/help":
            return """🍷 **Commands:**

🎯 /level - Leadership Level
📈 /progress - XP Dashboard  
🎯 /challenge - Daily Challenge
🏆 /leaderboard - Rangliste

Bot läuft lokal ohne Telegram API!"""

        else:
            return f"🤖 Du sagst: '{msg}'\n\nIch bin der Master Sommelier Bot! Nutze /help für Commands."

    def log_message(self, format, *args):
        pass  # Keine Logs


def main():
    # Bot initialisieren (ohne Telegram)
    context = SommelierContext.load("config/aios_context.json")

    # Mock-Bot für Handler
    class MockBot:
        pass

    print("🌐 Starte Web-Interface...")
    print("📱 Öffne: http://localhost:8080")
    print("🛑 STRG+C zum Beenden\n")

    server = HTTPServer(
        ("localhost", 8080),
        lambda *args, **kwargs: BotHandler(MockBot(), *args, **kwargs),
    )
    server.serve_forever()


if __name__ == "__main__":
    main()
