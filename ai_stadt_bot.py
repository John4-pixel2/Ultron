#!/usr/bin/env python3
"""
🏙️ AI-Stadt Bot - Dein selbstlernender Wissensmanager

Telegram-Bot, der:
- UI-Analysen macht (Sommelier)
- Aus Fehlern lernt (Knowledge Harvester)
- Kosten optimiert (Edge/Cloud Switch)
- Wächst mit jeder Nutzung
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# Projekt-Setup
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

# Importiere unsere KI-Systeme
try:
    from sommelier_edge_integration import SommelierEdgeIntegration
    from sommelier_with_harvester import SommelierWithHarvester
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Stelle sicher, dass die Sommelier-Module vorhanden sind")
    sys.exit(1)

# Telegram Setup (python-telegram-bot)
try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
except ImportError:
    print("⚠️  Telegram nicht installiert. Installiere mit:")
    print("pip install python-telegram-bot")
    sys.exit(1)

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class AIStadtBot:
    """Deine selbstlernende AI-Stadt"""
    
    def __init__(self):
        self.sommelier = SommelierEdgeIntegration()
        self.simple_sommelier = SommelierWithHarvester()
        self.session_stats = {
            "total_analyses": 0,
            "learned_patterns": 0,
            "cost_saved_usd": 0.0,
            "users_helped": set()
        }
        
        # Lade bestehende Daten
        self._load_existing_data()
    
    def _load_existing_data(self):
        """Lade bestehende Trainingsdaten"""
        try:
            # Lade Edge-Daten
            if Path("memory/sommelier_edge_harvest.json").exists():
                with open("memory/sommelier_edge_harvest.json", 'r') as f:
                    edge_data = json.load(f)
                    self.session_stats["total_analyses"] = len(edge_data)
                    self.session_stats["learned_patterns"] = sum(1 for e in edge_data if e.get('learnable', False))
            
            # Lache Simple-Daten
            if Path("memory/sommelier_harvest.json").exists():
                with open("memory/sommelier_harvest.json", 'r') as f:
                    simple_data = json.load(f)
                    self.session_stats["learned_patterns"] += sum(1 for e in simple_data if e.get('learnable', False))
            
            logger.info(f"🏙️ AI-Stadt geladen: {self.session_stats['total_analyses']} Analysen, {self.session_stats['learned_patterns']} Patterns")
            
        except Exception as e:
            logger.error(f"Fehler beim Laden: {e}")
    
    async def start(self, telegram_token: str):
        """Starte den AI-Stadt Bot"""
        
        # Erstelle Telegram Application
        application = Application.builder().token(telegram_token).build()
        
        # Command Handler
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("hilfe", self.help_command))
        application.add_handler(CommandHandler("status", self.status_command))
        application.add_handler(CommandHandler("analyse", self.analyze_command))
        application.add_handler(CommandHandler("stats", self.stats_command))
        
        # Message Handler für UI-Analysen
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_ui_analysis))
        
        logger.info("🏙️ AI-Stadt Bot gestartet!")
        print("🏙️ AI-Stadt Bot läuft...")
        print("📱 Sende /start an @AIStadtBot oder schicke UI-Elemente zur Analyse")
        
        # Starte den Bot
        await application.run_polling()
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """/start Command"""
        user = update.effective_user
        
        welcome_text = f"""
🏙️ **Willkommen in der AI-Stadt!** 🍷

Ich bin dein selbstlernender UI-Sommelier. Ich kann:

📊 **UI-Analysen**: Schicke mir UI-Beschreibungen
🧠 **Intelligente Empfehlungen**: Basierend auf gelernten Mustern  
💰 **Kosten-Optimierung**: Local vs Cloud automatisch
📈 **Lern-System**: Werde mit jeder Analyse besser

**Commands:**
/analyse - Analysiere ein UI-Element
/status - Zeige aktuellen Lernfortschritt
/stats - Detaillierte Statistiken
/hilfe - Diese Hilfe

**Beispiel:**
"Ich habe einen roten Delete-Button auf der Checkout-Seite"

🚀 Lass uns gemeinsam lernen!
        """
        
        await update.message.reply_text(welcome_text)
        self.session_stats["users_helped"].add(user.id)
        logger.info(f"User {user.id} gestartet")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """/hilfe Command"""
        help_text = """
🏙️ **AI-Stadt Hilfe** 🍷

**Commands:**
/start - Starte den Bot
/analyse - Analysiere UI-Element
/status - Lernfortschritt
/stats - Statistiken
/hilfe - Diese Hilfe

**Wie analysieren:**
Schreibe einfach eine Beschreibung deines UI-Elements:
• "roter Submit-Button"
• "Header mit zu großem Logo"  
• "blaues Kontaktformular"
• "niedrige Kontraste"

Ich analysiere und gebe Empfehlungen basierend auf Tausenden von gelernten Mustern!
        """
        
        await update.message.reply_text(help_text)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """/status Command"""
        stats = self.session_stats
        
        status_text = f"""
📊 **AI-Stadt Status** 🍷

🧠 **Gelernte Patterns:** {stats['learned_patterns']}
📈 **Gesamt-Analysen:** {stats['total_analyses']}
💰 **Kosten gespart:** ${stats['cost_saved_usd']:.4f}
👥 **Hilfreiche User:** {len(stats['users_helped'])}

🤖 **Edge-Offload:** Bereit für Local LLM
🎓 **Lernrate:** {(stats['learned_patterns'] / max(1, stats['total_analyses']) * 100):.1f}%

Die AI-Stadt wächst mit jeder Analyse! 🌱
        """
        
        await update.message.reply_text(status_text)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """/stats Command - Detaillierte Statistiken"""
        try:
            # Lade detaillierte Daten
            edge_stats = {}
            simple_stats = {}
            
            if Path("memory/sommelier_edge_harvest.json").exists():
                with open("memory/sommelier_edge_harvest.json", 'r') as f:
                    edge_data = json.load(f)
                    edge_stats = {
                        "total": len(edge_data),
                        "edge_usage": sum(1 for e in edge_data if e.get('edge_decision', False)),
                        "avg_confidence": sum(e['confidence'] for e in edge_data) / len(edge_data) if edge_data else 0
                    }
            
            stats_text = f"""
📈 **Detaillierte AI-Stadt Statistiken** 🍷

**Edge Integration:**
• Gesamt: {edge_stats.get('total', 0)}
• Local-Nutzung: {edge_stats.get('edge_usage', 0)}
• Edge-Rate: {(edge_stats.get('edge_usage', 0) / max(1, edge_stats.get('total', 1)) * 100):.1f}%
• Durchschnittskonfidenz: {edge_stats.get('avg_confidence', 0):.2f}

**Lern-System:**
• Patterns gelernt: {self.session_stats['learned_patterns']}
• Erfolgsquote: {(self.session_stats['learned_patterns'] / max(1, self.session_stats['total_analyses']) * 100):.1f}%

**Community:**
• Einzigartige User: {len(self.session_stats['users_helped'])}
• Analysen pro User: {self.session_stats['total_analyses'] / max(1, len(self.session_stats['users_helped'])):.1f}

🏙️ Deine AI-Stadt blüht auf! 🌸
            """
            
            await update.message.reply_text(stats_text)
            
        except Exception as e:
            await update.message.reply_text(f"❌ Fehler bei Statistiken: {e}")
    
    async def analyze_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """/analyse Command"""
        await update.message.reply_text(
            "📊 Schicke mir eine Beschreibung deines UI-Elements!\n\n"
            "Beispiele:\n"
            "• \"roter Delete-Button\"\n"
            "• \"blaues Kontaktformular\"\n"
            "• \"Header mit großem Logo\"\n\n"
            "Ich analysiere und gebe Empfehlungen! 🍷"
        )
    
    async def handle_ui_analysis(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Verarbeite UI-Analysen"""
        user = update.effective_user
        text = update.message.text
        
        # Ignoriere Commands
        if text.startswith('/'):
            return
        
        try:
            # Sende "Analysiere..." Nachricht
            await update.message.reply_text("🔍 Analysiere dein UI-Element... 🧠")
            
            # Führe Edge-Integration Analyse durch
            analysis = self.sommelier.analyze_ui_element(
                element_type="button",  # Standard, kann verbessert werden
                current_design=text,
                context={"telegram_user_id": user.id, "platform": "telegram"}
            )
            
            # Berechne Kosten-Ersparnis
            cost_saved = 0.002 if not analysis.get('provider') == 'local' else 0.0
            self.session_stats["cost_saved_usd"] += cost_saved
            
            # Update Stats
            self.session_stats["total_analyses"] += 1
            if analysis.get('confidence', 0) > 0.65:
                self.session_stats["learned_patterns"] += 1
            
            # Speichere Daten
            self.sommelier.save_harvest_log()
            
            # Formatiere Antwort
            recommendation = analysis.get('recommendation', {}).get('recommendation', 'Keine Empfehlung')
            confidence = analysis.get('confidence', 0)
            provider = analysis.get('provider', 'unknown')
            learnable = "JA" if confidence > 0.65 else "NOCH NICHT"
            
            response_text = f"""
🍷 **Sommelier Analyse** 🧠

**Dein Element:** {text}

**Empfehlung:** {recommendation}

**Konfidenz:** {confidence:.2f}
**Anbieter:** {provider.title()}
**Gelernt:** {learnable}

💰 **Kosten:** {'$0.000 (Local)' if provider == 'local' else '$0.002 (Cloud)'}

🏙️ Die AI-Stadt lernt daraus! 🌱
            """
            
            await update.message.reply_text(response_text)
            
            logger.info(f"UI-Analyse für User {user.id}: {text} -> {recommendation}")
            
        except Exception as e:
            logger.error(f"Fehler bei UI-Analyse: {e}")
            await update.message.reply_text(
                f"❌ Bei der Analyse ist ein Fehler aufgetreten. Bitte versuche es erneut.\n\n"
                f"Fehler: {str(e)[:100]}"
            )


async def main():
    """Starte die AI-Stadt"""
    
    # Telegram Token aus Environment Variable
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not telegram_token:
        print("❌ TELEGRAM_BOT_TOKEN nicht gefunden!")
        print("Setze mit: export TELEGRAM_BOT_TOKEN='dein_token'")
        print("Oder erstelle eine .env Datei mit dem Token")
        return
    
    # Starte den Bot
    bot = AIStadtBot()
    await bot.start(telegram_token)


if __name__ == "__main__":
    asyncio.run(main())
