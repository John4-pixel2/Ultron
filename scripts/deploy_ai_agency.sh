#!/bin/bash

# 🚀 AI Agency Automated Deployment Script
# This script automates the complete deployment process

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

success() {
    echo -e "${GREEN}✅ $1${NC}"
}

warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    success "Docker is installed"
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    success "Docker Compose is installed"
    
    # Check available memory
    MEMORY=$(free -m | awk 'NR==2{printf "%.0f", $2/1024}')
    if [ "$MEMORY" -lt 8 ]; then
        warning "System has less than 8GB RAM. Performance may be degraded."
    else
        success "System has sufficient RAM (${MEMORY}GB)"
    fi
    
    # Check disk space
    DISK=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$DISK" -lt 20 ]; then
        warning "System has less than 20GB disk space. Consider freeing up space."
    else
        success "System has sufficient disk space (${DISK}GB)"
    fi
}

# Setup environment
setup_environment() {
    log "Setting up environment..."
    
    # Create .env file if it doesn't exist
    if [ ! -f .env ]; then
        log "Creating .env file from template..."
        cp .env.example .env
        warning "Please edit .env file with your configuration before proceeding"
        read -p "Press Enter to continue after editing .env file..."
    else
        success ".env file already exists"
    fi
    
    # Create necessary directories
    log "Creating necessary directories..."
    mkdir -p nginx/ssl
    mkdir -p monitoring/grafana/provisioning/datasources
    mkdir -p database/init
    mkdir -p backups
    mkdir -p logs
    success "Directories created"
    
    # Generate SSL certificates for HTTPS (self-signed for development)
    if [ ! -f nginx/ssl/cert.pem ]; then
        log "Generating self-signed SSL certificates..."
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout nginx/ssl/key.pem \
            -out nginx/ssl/cert.pem \
            -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
        success "SSL certificates generated"
    else
        success "SSL certificates already exist"
    fi
}

# Build and deploy services
deploy_services() {
    log "Building and deploying AI Agency services..."
    
    # Stop existing services
    log "Stopping existing services..."
    docker-compose down || true
    
    # Build images
    log "Building Docker images..."
    docker-compose build --no-cache
    
    # Start services
    log "Starting services..."
    docker-compose up -d
    
    success "Services deployed successfully"
}

# Wait for services to be healthy
wait_for_services() {
    log "Waiting for services to be healthy..."
    
    # List of services to check
    services=("postgres" "redis" "weaviate" "agent_orchestrator" "technician_agent" "harvester_agent" "swarm_coordinator" "dashboard_suite")
    
    for service in "${services[@]}"; do
        log "Waiting for $service to be healthy..."
        max_attempts=30
        attempt=1
        
        while [ $attempt -le $max_attempts ]; do
            if docker-compose ps $service | grep -q "Up (healthy)"; then
                success "$service is healthy"
                break
            elif [ $attempt -eq $max_attempts ]; then
                error "$service failed to become healthy after $max_attempts attempts"
                docker-compose logs $service
                return 1
            else
                log "Attempt $attempt/$max_attempts: $service not ready yet..."
                sleep 10
                ((attempt++))
            fi
        done
    done
    
    success "All services are healthy"
}

# Initialize database
initialize_database() {
    log "Initializing database..."
    
    # Wait for PostgreSQL to be ready
    max_attempts=30
    attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if docker-compose exec -T postgres pg_isready -U ai_agency -d ai_agency; then
            success "PostgreSQL is ready"
            break
        elif [ $attempt -eq $max_attempts ]; then
            error "PostgreSQL failed to become ready"
            return 1
        else
            log "Attempt $attempt/$max_attempts: PostgreSQL not ready yet..."
            sleep 5
            ((attempt++))
        fi
    done
    
    # Run database migrations if needed
    log "Running database migrations..."
    # Add migration commands here if needed
    
    success "Database initialized"
}

# Setup monitoring
setup_monitoring() {
    log "Setting up monitoring..."
    
    # Wait for Prometheus
    max_attempts=30
    attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f http://localhost:9090/-/healthy > /dev/null 2>&1; then
            success "Prometheus is ready"
            break
        elif [ $attempt -eq $max_attempts ]; then
            error "Prometheus failed to become ready"
            return 1
        else
            log "Attempt $attempt/$max_attempts: Prometheus not ready yet..."
            sleep 10
            ((attempt++))
        fi
    done
    
    # Wait for Grafana
    max_attempts=30
    attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f http://localhost:3000/api/health > /dev/null 2>&1; then
            success "Grafana is ready"
            break
        elif [ $attempt -eq $max_attempts ]; then
            error "Grafana failed to become ready"
            return 1
        else
            log "Attempt $attempt/$max_attempts: Grafana not ready yet..."
            sleep 10
            ((attempt++))
        fi
    done
    
    success "Monitoring is ready"
}

# Run health checks
run_health_checks() {
    log "Running comprehensive health checks..."
    
    # Check main endpoints
    endpoints=(
        "http://localhost:8000/health"
        "http://localhost:8001/health"
        "http://localhost:8002/health"
        "http://localhost:8003/health"
        "http://localhost:8501/_stcore/health"
    )
    
    for endpoint in "${endpoints[@]}"; do
        if curl -f "$endpoint" > /dev/null 2>&1; then
            success "$endpoint is responding"
        else
            error "$endpoint is not responding"
            return 1
        fi
    done
    
    success "All health checks passed"
}

# Display deployment summary
display_summary() {
    log "Deployment completed successfully!"
    
    echo ""
    echo "🚀 AI Agency is now running!"
    echo ""
    echo "📊 Access Points:"
    echo "  • Main Dashboard:     http://localhost:8501"
    echo "  • API Documentation:  http://localhost:8000/docs"
    echo "  • Grafana Monitoring: http://localhost:3000 (admin/admin123)"
    echo "  • Prometheus Metrics: http://localhost:9090"
    echo ""
    echo "🔧 Management Commands:"
    echo "  • View logs:         docker-compose logs -f"
    echo "  • Check status:      docker-compose ps"
    echo "  • Stop services:     docker-compose down"
    echo "  • Restart services:  docker-compose restart"
    echo ""
    echo "📚 Next Steps:"
    echo "  1. Configure your API keys in .env"
    echo "  2. Explore the dashboard at http://localhost:8501"
    echo "  3. Check monitoring at http://localhost:3000"
    echo "  4. Read the deployment guide for advanced configuration"
    echo ""
    success "AI Agency deployment completed! 🎉"
}

# Cleanup function
cleanup() {
    if [ $? -ne 0 ]; then
        error "Deployment failed. Cleaning up..."
        docker-compose down
        exit 1
    fi
}

# Main deployment function
main() {
    log "Starting AI Agency deployment..."
    
    # Set up cleanup trap
    trap cleanup EXIT
    
    # Run deployment steps
    check_prerequisites
    setup_environment
    deploy_services
    wait_for_services
    initialize_database
    setup_monitoring
    run_health_checks
    display_summary
    
    # Remove cleanup trap since we succeeded
    trap - EXIT
}

# Handle script arguments
case "${1:-}" in
    "stop")
        log "Stopping AI Agency..."
        docker-compose down
        success "AI Agency stopped"
        ;;
    "restart")
        log "Restarting AI Agency..."
        docker-compose restart
        success "AI Agency restarted"
        ;;
    "logs")
        docker-compose logs -f
        ;;
    "status")
        docker-compose ps
        ;;
    "health")
        run_health_checks
        ;;
    "update")
        log "Updating AI Agency..."
        docker-compose pull
        docker-compose up -d
        success "AI Agency updated"
        ;;
    "backup")
        log "Creating backup..."
        docker-compose exec backup_service python -c "
import subprocess
subprocess.run(['/app/backup.sh'], check=True)
print('Backup completed')
"
        ;;
    *)
        main
        ;;
esac
