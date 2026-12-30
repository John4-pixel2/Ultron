#!/bin/bash

# Quick Fix Installation Script

echo "🔧 Quick Fix: Installing Master Sommelier Dependencies"
echo "======================================================"

# Activate virtual environment
source venv_sommelier/bin/activate

# Install only essential packages first
echo "📦 Installing essential packages..."
pip install --upgrade pip

echo "📦 Installing FastAPI core..."
pip install fastapi==0.109.0 uvicorn[standard]==0.27.0 pydantic==2.5.3 python-multipart==0.0.6

echo "📦 Installing security packages..."
pip install pyjwt==2.8.0 cryptography==42.0.0 python-jose[cryptography]==3.3.0 passlib[bcrypt]==1.7.4

echo "📦 Installing async packages..."
pip install httpx==0.26.0 aiohttp==3.9.1

echo "📦 Installing utilities..."
pip install python-dotenv==1.0.0 click==8.1.7 python-dateutil==2.8.2

echo "📦 Installing testing..."
pip install pytest==7.4.4 pytest-asyncio==0.23.3

echo "✅ Essential packages installed!"
echo ""
echo "To start the API:"
echo "  python src/api/master_sommelier_api.py"
