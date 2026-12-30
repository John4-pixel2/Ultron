#!/bin/bash
# Blue-Green Deployment Script

ENVIRONMENT=$1
if [ -z "$ENVIRONMENT" ]; then
    echo "Usage: $0 <environment>"
    exit 1
fi

echo "Starting Blue-Green Deployment to $ENVIRONMENT"

# Check current active environment
if docker-compose -f docker-compose.$ENVIRONMENT.yml ps | grep -q "Up"; then
    CURRENT="blue"
    TARGET="green"
else
    CURRENT="green"
    TARGET="blue"
fi

echo "Current: $CURRENT, Target: $TARGET"

# Deploy to target
docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.$TARGET.yml up -d --force-recreate

# Health check
sleep 30
if curl -f http://localhost:8501/health; then
    echo "Target deployment healthy"
    
    # Switch traffic
    echo "Switching traffic to $TARGET"
    # Add your load balancer switch logic here
    
    echo "Deployment successful"
else
    echo "Target deployment unhealthy, rolling back"
    docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.$TARGET.yml down
    exit 1
fi
