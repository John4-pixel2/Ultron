#!/bin/bash
# 🚀 Master Sommelier + Verdent Hybrid System Start

echo "🍷🚀 Starting Master Sommelier + Verdent Hybrid System..."
echo "=" * 60

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "master_sommelier_engine.py" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

print_info "Step 1: Starting Master Sommelier Engine..."
if pgrep -f "master_sommelier_engine.py" > /dev/null; then
    print_warning "Master Sommelier already running"
else
    python3 master_sommelier_engine.py &
    sleep 3
    print_status "Master Sommelier Engine started"
fi

print_info "Step 2: Checking Verdent Plugin..."
if command -v verdent &> /dev/null; then
    print_status "Verdent CLI available"
else
    print_warning "Verdent CLI not found - using local mode"
fi

print_info "Step 3: Starting Hybrid API..."
if pgrep -f "hybrid_api.py" > /dev/null; then
    print_warning "Hybrid API already running"
else
    python3 integration/hybrid_api.py &
    sleep 3
    print_status "Hybrid API started on http://localhost:8002"
fi

print_info "Step 4: Starting Hybrid Dashboard..."
if pgrep -f "streamlit" | grep "hybrid_dashboard" > /dev/null; then
    print_warning "Hybrid Dashboard already running"
else
    streamlit run pages/hybrid_dashboard.py --server.port 8502 &
    sleep 5
    print_status "Hybrid Dashboard started on http://localhost:8502"
fi

echo ""
print_status "🎉 Hybrid System is ready!"
echo ""
echo "📊 Available Services:"
echo "   🍷 Master Sommelier:  http://localhost:8501"
echo "   🚀 Hybrid API:        http://localhost:8002"
echo "   📈 Hybrid Dashboard:   http://localhost:8502"
echo "   📚 API Docs:          http://localhost:8002/docs"
echo ""
echo "🧪 Test the Hybrid System:"
echo "   curl -X POST http://localhost:8002/api/v2/hybrid/task \\"
echo "        -H 'Content-Type: application/json' \\"
echo "        -d '{\"request\": \"Erstelle eine sichere User API\"}'"
echo ""
echo "🛑 Stop all services:"
echo "   pkill -f 'master_sommelier_engine.py'"
echo "   pkill -f 'hybrid_api.py'"
echo "   pkill -f 'hybrid_dashboard.py'"
echo ""
print_info "Press Ctrl+C to stop monitoring"

# Monitor services
while true; do
    sleep 10
    echo "$(date): 📊 Hybrid System running..."
done
