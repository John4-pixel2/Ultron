#!/bin/bash
# 🚀 Quick Start Script for Telegram Sommelier v2

set -e

echo "🍷 Master Sommelier Telegram Bot v2 - Setup"
echo "============================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Check virtual environment
if [ ! -d ".venv" ] && [ ! -d "venv" ]; then
    echo "⚠️  No virtual environment found"
    read -p "Create one? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python3 -m venv .venv
        echo "✅ Virtual environment created"
    fi
fi

# Activate venv
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q aiogram python-dotenv 2>/dev/null || pip install aiogram python-dotenv

# Check for .env
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  .env file not found!"
    echo ""
    echo "Please create .env with:"
    echo "TELEGRAM_BOT_TOKEN=your_token_here"
    echo ""
    echo "Get token from @BotFather: https://t.me/BotFather"
    echo ""
    
    # Try to create template
    cat > .env.example << 'EOF'
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_token_here

# Optional: Admin User IDs (comma-separated)
ADMIN_USER_IDS=your_telegram_id

# Optional: Webhook URL (for production)
# WEBHOOK_URL=https://your-domain.com/webhook
EOF
    echo "✅ Created .env.example - copy to .env and fill in your token"
    exit 1
fi

# Check token
if grep -q "your_token_here" .env 2>/dev/null || ! grep -q "TELEGRAM_BOT_TOKEN" .env 2>/dev/null; then
    echo "❌ TELEGRAM_BOT_TOKEN not set in .env"
    echo "Get token from @BotFather: https://t.me/BotFather"
    exit 1
fi

echo ""
echo "🤖 Starting Telegram Sommelier v2..."
echo ""
echo "Bot Commands:"
echo "  /start      - Welcome + Menu"
echo "  /swarm      - Swarm Control Panel"
echo "  /swarm study - Start Learning Session"
echo "  /brief      - Daily Strategic Brief"
echo "  /ask        - Ask Master Sommelier"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Run bot
python3 bots/telegram_sommelier_v2.py
