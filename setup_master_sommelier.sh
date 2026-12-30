#!/bin/bash

# 🍷 Master Sommelier Enhanced System - Setup Script
# Automated setup for development and production

set -e

echo "🍷 Master Sommelier Enhanced System Setup"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Check Python version
check_python() {
    print_info "Checking Python version..."
    
    if command -v python3.9 &> /dev/null; then
        PYTHON_CMD=python3.9
    elif command -v python3 &> /dev/null; then
        PYTHON_CMD=python3
    else
        print_error "Python 3.9+ is required but not found!"
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD --version | cut -d' ' -f2)
    print_success "Python $PYTHON_VERSION found"
}

# Setup virtual environment
setup_venv() {
    print_info "Setting up virtual environment..."
    
    if [ ! -d "venv_sommelier" ]; then
        $PYTHON_CMD -m venv venv_sommelier
        print_success "Virtual environment created"
    else
        print_warning "Virtual environment already exists"
    fi
    
    # Activate venv
    source venv_sommelier/bin/activate
    print_success "Virtual environment activated"
}

# Install dependencies
install_dependencies() {
    print_info "Installing dependencies..."
    
    pip install --upgrade pip setuptools wheel
    pip install -r requirements_master_sommelier.txt
    
    print_success "Dependencies installed"
}

# Setup environment variables
setup_env() {
    print_info "Setting up environment variables..."
    
    if [ ! -f ".env.master_sommelier" ]; then
        cat > .env.master_sommelier << EOF
# Master Sommelier Enhanced System - Environment Variables

# Security
JWT_SECRET_KEY=$(openssl rand -hex 32)
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60

# Database (if using external PostgreSQL)
DATABASE_URL=postgresql://sommelier:password@localhost:5432/master_sommelier

# Redis (if using external Redis)
REDIS_URL=redis://localhost:6379/0

# API Keys (Optional)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=

# Supabase (Optional)
SUPABASE_URL=
SUPABASE_KEY=

# Environment
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=info

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Features
ENABLE_METRICS=True
ENABLE_PREDICTIONS=True
ENABLE_RLS=True
ENABLE_AUDIT_LOG=True
ENABLE_SECURITY_SCAN=True
EOF
        print_success "Environment file created: .env.master_sommelier"
        print_warning "Please update API keys in .env.master_sommelier"
    else
        print_warning "Environment file already exists"
    fi
}

# Create necessary directories
setup_directories() {
    print_info "Creating directories..."
    
    mkdir -p data/audit_logs
    mkdir -p data/metrics
    mkdir -p logs
    
    print_success "Directories created"
}

# Run tests
run_tests() {
    print_info "Running tests..."
    
    pytest tests/integration/test_master_sommelier_system.py -v --tb=short
    
    if [ $? -eq 0 ]; then
        print_success "All tests passed!"
    else
        print_error "Some tests failed!"
        exit 1
    fi
}

# Docker setup
setup_docker() {
    print_info "Setting up Docker..."
    
    if ! command -v docker &> /dev/null; then
        print_warning "Docker not found. Please install Docker manually."
        return
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_warning "Docker Compose not found. Please install Docker Compose manually."
        return
    fi
    
    print_info "Building Docker image..."
    docker build -f Dockerfile.master_sommelier -t master-sommelier:latest .
    
    print_success "Docker setup complete"
}

# Start API server
start_api() {
    print_info "Starting API server..."
    
    source .env.master_sommelier
    
    print_info "API will be available at:"
    print_info "  - http://localhost:8000"
    print_info "  - Docs: http://localhost:8000/api/docs"
    print_info "  - Dashboard: http://localhost:8000/api/metrics/dashboard/html"
    print_info ""
    print_info "Default credentials:"
    print_info "  - Username: admin"
    print_info "  - Password: (any - demo mode)"
    print_info ""
    print_info "Press Ctrl+C to stop"
    print_info ""
    
    python src/api/master_sommelier_api.py
}

# Main setup flow
main() {
    echo "Select setup mode:"
    echo "1) Development Setup (Full installation)"
    echo "2) Production Setup (Docker)"
    echo "3) Quick Start (Skip tests)"
    echo "4) Tests Only"
    echo "5) Start API Server"
    echo ""
    read -p "Enter choice [1-5]: " choice
    
    case $choice in
        1)
            check_python
            setup_venv
            install_dependencies
            setup_env
            setup_directories
            run_tests
            print_success "Development setup complete!"
            print_info "Run: source venv_sommelier/bin/activate"
            print_info "Then: python src/api/master_sommelier_api.py"
            ;;
        2)
            setup_docker
            print_success "Docker setup complete!"
            print_info "Run: docker-compose -f docker-compose.master_sommelier.yml up -d"
            ;;
        3)
            check_python
            setup_venv
            install_dependencies
            setup_env
            setup_directories
            print_success "Quick setup complete!"
            print_info "Run: source venv_sommelier/bin/activate"
            print_info "Then: python src/api/master_sommelier_api.py"
            ;;
        4)
            check_python
            setup_venv
            run_tests
            ;;
        5)
            check_python
            if [ ! -d "venv_sommelier" ]; then
                print_error "Virtual environment not found. Run full setup first."
                exit 1
            fi
            source venv_sommelier/bin/activate
            start_api
            ;;
        *)
            print_error "Invalid choice"
            exit 1
            ;;
    esac
}

# Run main
main
