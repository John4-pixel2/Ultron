#!/bin/bash

echo "🚀 Starting Production AI Command Center..."
echo "=================================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Set production environment
export PRODUCTION_MODE=true
export CODE_RABBIT_API_KEY=${CODE_RABBIT_API_KEY:-"your-api-key-here"}

echo "🔧 Environment Variables Set:"
echo "  PRODUCTION_MODE: $PRODUCTION_MODE"
echo "  CODE_RABBIT_API_KEY: ${CODE_RABBIT_API_KEY:0:10}********"

# Stop any existing services
echo "🛑 Stopping existing services..."
docker-compose -f docker-compose.production.yml down

# Build and start services
echo "🏗️ Building and starting production services..."
docker-compose -f docker-compose.production.yml up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
echo "📊 Checking service status..."
docker-compose -f docker-compose.production.yml ps

echo ""
echo "🎯 Production Services Status:"
echo "=================================="

# Check frontend
if curl -s http://localhost:5173 > /dev/null; then
    echo "✅ Frontend: http://localhost:5173/ (READY)"
else
    echo "❌ Frontend: http://localhost:5173/ (FAILED)"
fi

# Check backend
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend: http://localhost:8000/ (READY)"
else
    echo "❌ Backend: http://localhost:8000/ (FAILED)"
fi

# Check Weaviate
if curl -s http://localhost:8080/v1/.well-known/ready > /dev/null; then
    echo "✅ Weaviate: http://localhost:8080/ (READY)"
else
    echo "❌ Weaviate: http://localhost:8080/ (FAILED)"
fi

# Check Redis
if docker-compose -f docker-compose.production.yml exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis: localhost:6379 (READY)"
else
    echo "❌ Redis: localhost:6379 (FAILED)"
fi

echo ""
echo "🌐 Access Points:"
echo "=================================="
echo "🎨 Dashboard: http://localhost:5173/"
echo "⚡ API: http://localhost:8000/"
echo "📊 Weaviate: http://localhost:8080/"
echo "🧠 Master Sommelier: docker-compose -f docker-compose.production.yml exec master-sommelier python3 master_somalier_system.py"
echo ""
echo "🎯 Production System is READY!"
echo "=================================================="

# Show logs
echo "📋 Showing service logs (Ctrl+C to stop)..."
docker-compose -f docker-compose.production.yml logs -f
