#!/bin/bash
# AI-Stadt Deployment Script
# Funktionierende App in 5 Minuten deployen

echo "🏙️ AI-Stadt Deployment Start..."

# Schritt 1: Environment vorbereiten
echo "📦 Installiere Requirements..."
source venv_ai_core/bin/activate
pip install -r requirements_ai_stadt.txt

# Schritt 2: Environment Setup
echo "🔧 Konfiguriere Environment..."
if [ ! -f .env ]; then
    echo "📝 Erstelle .env aus Template..."
    cp .env.ai_stadt .env
    echo "⚠️  Bitte .env Datei bearbeiten und Telegram Token einfügen!"
    echo "   1. Gehe zu @BotFather auf Telegram"
    echo "   2. Erstelle neuen Bot"
    echo "   3. Kopiere Token in .env Datei"
    echo "   4. Starte neu: ./deploy_ai_stadt.sh"
    exit 1
fi

# Schritt 3: Bot starten
echo "🚀 Starte AI-Stadt Bot..."
export $(cat .env | xargs)
python ai_stadt_bot.py

echo "🏙️ AI-Stadt läuft!"
echo "📱 Öffne Telegram und suche @AIStadtBot"
echo "📊 Sende /start um zu beginnen"
