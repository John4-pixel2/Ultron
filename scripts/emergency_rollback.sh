#!/bin/bash
# Emergency Rollback Script

echo "Starting emergency rollback"

# Stop new deployment
docker-compose -f docker-compose.production.yml down

# Restore previous deployment
docker-compose -f docker-compose.production.yml -f docker-compose.blue.yml up -d

# Health check
sleep 20
if curl -f http://localhost:8501/health; then
    echo "Rollback successful"
else
    echo "Rollback failed - manual intervention required"
    exit 1
fi
