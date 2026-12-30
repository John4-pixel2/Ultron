#!/bin/bash

echo "🔧 Installing Master Sommelier - Step by Step"
echo "=============================================="
echo ""

cd /Users/johannesschreiber/PycharmProjects/PythonProject10

# Activate venv
source venv_sommelier/bin/activate

echo "Step 1/5: Upgrading pip..."
pip install --upgrade pip -q

echo "Step 2/5: Installing FastAPI..."
pip install fastapi==0.109.0 -q

echo "Step 3/5: Installing Uvicorn..."
pip install uvicorn[standard]==0.27.0 -q

echo "Step 4/5: Installing Pydantic..."
pip install pydantic==2.5.3 python-multipart==0.0.6 -q

echo "Step 5/5: Installing essentials..."
pip install python-dotenv==1.0.0 httpx==0.26.0 -q

echo ""
echo "✅ Core packages installed!"
echo ""
echo "Test the API with:"
echo "  python src/api/master_sommelier_api_minimal.py"
echo ""
echo "Or continue with full installation:"
echo "  pip install -r requirements_master_sommelier.txt"
