#!/bin/bash

# 🚀 AI Agency Quick Fix Script
# Addresses the most common deployment issues

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${BLUE}[$(date +'%H:%M:%S')]${NC} $1"; }
success() { echo -e "${GREEN}✅ $1${NC}"; }
warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }
error() { echo -e "${RED}❌ $1${NC}"; }

echo "🔧 AI Agency Quick Fix Tool"
echo "=========================="

# Fix 1: Start Docker daemon
fix_docker() {
    log "Checking Docker daemon..."
    
    if ! docker info > /dev/null 2>&1; then
        warning "Docker daemon is not running"
        
        # macOS specific
        if [[ "$OSTYPE" == "darwin"* ]]; then
            log "Starting Docker Desktop on macOS..."
            open -a Docker
            success "Docker Desktop started. Please wait 30-60 seconds for initialization."
            
            # Wait for Docker to be ready
            log "Waiting for Docker daemon..."
            for i in {1..60}; do
                if docker info > /dev/null 2>&1; then
                    success "Docker daemon is ready!"
                    break
                fi
                sleep 1
                echo -n "."
            done
            echo
        
        # Linux specific
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            log "Starting Docker daemon on Linux..."
            sudo systemctl start docker
            sudo systemctl enable docker
            success "Docker daemon started"
        fi
    else
        success "Docker daemon is already running"
    fi
}

# Fix 2: Environment variables
fix_environment() {
    log "Checking environment configuration..."
    
    if [ ! -f .env ]; then
        warning ".env file not found"
        log "Creating .env file from template..."
        cp .env.example .env
        success ".env file created"
        
        warning "Please edit .env file with your API keys and configuration"
        echo "Required variables:"
        echo "  - POSTGRES_DB=ai_agency"
        echo "  - POSTGRES_USER=ai_agency"
        echo "  - POSTGRES_PASSWORD=your_secure_password"
        echo "  - DATABASE_URL=postgresql://ai_agency:your_secure_password@postgres:5432/ai_agency"
        echo "  - REDIS_URL=redis://redis:6379"
        echo "  - JWT_SECRET=your_jwt_secret_key_here"
        echo ""
        echo "Optional variables:"
        echo "  - GROK_API_KEY=your_grok_api_key"
        echo "  - OPENAI_API_KEY=your_openai_api_key"
        echo "  - MASTERSCHOOL_JWT=your_masterschool_jwt_token"
        echo ""
        read -p "Press Enter to continue after editing .env file..."
    else
        success ".env file exists"
    fi
}

# Fix 3: Docker Compose version
fix_compose_version() {
    log "Checking Docker Compose configuration..."
    
    if [ -f docker-compose.yml ]; then
        if grep -q "^version:" docker-compose.yml; then
            warning "Removing obsolete 'version' attribute from docker-compose.yml"
            sed -i '' '/^version:/d' docker-compose.yml
            success "Fixed docker-compose.yml"
        else
            success "docker-compose.yml is up to date"
        fi
    else
        error "docker-compose.yml not found"
        return 1
    fi
}

# Fix 4: Build Docker images
fix_docker_images() {
    log "Building Docker images..."
    
    # Check if images exist
    if ! docker images | grep -q "pythonproject10.*agent_orchestrator"; then
        log "Building missing Docker images..."
        docker-compose build --no-cache
        success "Docker images built"
    else
        success "Docker images already exist"
    fi
}

# Fix 5: Check ports
fix_ports() {
    log "Checking port availability..."
    
    ports_in_use=()
    required_ports=(8000 8001 8002 8003 8004 8005 8501 5432 6379 8080 9090 3000)
    
    for port in "${required_ports[@]}"; do
        if lsof -i :$port > /dev/null 2>&1; then
            ports_in_use+=($port)
        fi
    done
    
    if [ ${#ports_in_use[@]} -gt 0 ]; then
        warning "The following ports are in use: ${ports_in_use[*]}"
        log "Services using these ports:"
        for port in "${ports_in_use[@]}"; do
            echo "  Port $port:"
            lsof -i :$port | grep LISTEN | head -5
        done
        echo ""
        warning "You may need to stop these services or change port configurations"
    else
        success "All required ports are available"
    fi
}

# Fix 6: System resources
fix_resources() {
    log "Checking system resources..."
    
    # Check RAM
    if [[ "$OSTYPE" == "darwin"* ]]; then
        ram_gb=$(sysctl -n hw.memsize | awk '{print $1/1024/1024/1024}')
    else
        ram_gb=$(free -m | awk 'NR==2{print $2/1024}')
    fi
    
    if (( $(echo "$ram_gb < 8" | bc -l) )); then
        warning "Low RAM detected: ${ram_gb}GB (8GB+ recommended)"
        log "Consider closing other applications"
    else
        success "Sufficient RAM: ${ram_gb}GB"
    fi
    
    # Check disk space
    disk_gb=$(df -BG . | awk 'NR==2{print $4}' | sed 's/G//')
    if [ "$disk_gb" -lt 20 ]; then
        warning "Low disk space: ${disk_gb}GB free (20GB+ recommended)"
        log "Consider freeing up disk space"
    else
        success "Sufficient disk space: ${disk_gb}GB free"
    fi
}

# Fix 7: Docker Compose validation
fix_compose_validation() {
    log "Validating Docker Compose configuration..."
    
    if docker-compose config > /dev/null 2>&1; then
        success "Docker Compose configuration is valid"
    else
        error "Docker Compose configuration error"
        log "Running docker-compose config for details:"
        docker-compose config
        return 1
    fi
}

# Main fix function
run_quick_fixes() {
    log "Running comprehensive quick fixes..."
    
    fix_docker || return 1
    fix_environment
    fix_compose_version
    fix_resources
    fix_ports
    fix_compose_validation || return 1
    fix_docker_images
    
    success "All quick fixes completed!"
    
    echo ""
    echo "🚀 Ready to deploy AI Agency!"
    echo "Run: ./scripts/deploy_ai_agency.sh"
}

# Interactive mode
interactive_mode() {
    echo ""
    echo "🔧 Interactive Fix Mode"
    echo "====================="
    echo "1. Fix Docker daemon"
    echo "2. Fix environment variables"
    echo "3. Fix Docker Compose version"
    echo "4. Build Docker images"
    echo "5. Check ports"
    echo "6. Check system resources"
    echo "7. Run all fixes"
    echo "8. Exit"
    echo ""
    
    while true; do
        read -p "Select option (1-8): " choice
        
        case $choice in
            1)
                fix_docker
                ;;
            2)
                fix_environment
                ;;
            3)
                fix_compose_version
                ;;
            4)
                fix_docker_images
                ;;
            5)
                fix_ports
                ;;
            6)
                fix_resources
                ;;
            7)
                run_quick_fixes
                break
                ;;
            8)
                echo "👋 Exiting..."
                break
                ;;
            *)
                warning "Invalid option. Please select 1-8."
                ;;
        esac
        echo ""
    done
}

# Command line arguments
case "${1:-}" in
    "docker")
        fix_docker
        ;;
    "env")
        fix_environment
        ;;
    "compose")
        fix_compose_version
        ;;
    "build")
        fix_docker_images
        ;;
    "ports")
        fix_ports
        ;;
    "resources")
        fix_resources
        ;;
    "all")
        run_quick_fixes
        ;;
    "interactive")
        interactive_mode
        ;;
    *)
        echo "Usage: $0 [docker|env|compose|build|ports|resources|all|interactive]"
        echo ""
        echo "Options:"
        echo "  docker      - Fix Docker daemon issues"
        echo "  env         - Fix environment variables"
        echo "  compose     - Fix Docker Compose configuration"
        echo "  build       - Build Docker images"
        echo "  ports       - Check port availability"
        echo "  resources   - Check system resources"
        echo "  all         - Run all fixes (default)"
        echo "  interactive  - Interactive fix mode"
        echo ""
        run_quick_fixes
        ;;
esac
