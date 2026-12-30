#!/bin/bash
# Canary Deployment Script with Progressive Traffic Splitting

ENVIRONMENT=$1
if [ -z "$ENVIRONMENT" ]; then
    echo "Usage: $0 <environment> [initial_traffic_percentage]"
    echo "Example: $0 production 5"
    exit 1
fi

INITIAL_TRAFFIC=${2:-5}  # Default 5% initial traffic
MAX_TRAFFIC=100
TRAFFIC_STEPS=(5 10 25 50 75 100)
HEALTH_CHECK_INTERVAL=30
MONITORING_DURATION=300  # 5 minutes monitoring per step

echo "🚀 Starting Canary Deployment to $ENVIRONMENT"
echo "📊 Initial Traffic: ${INITIAL_TRAFFIC}%"
echo "⏱️  Monitoring Duration: ${MONITORING_DURATION}s per step"

# Check if canary environment exists
if ! docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.canary.yml config > /dev/null 2>&1; then
    echo "❌ Canary environment not found. Creating canary config..."
    # Create canary config based on production
    cp docker-compose.$ENVIRONMENT.yml docker-compose.canary.yml
    sed -i.bak 's/production/canary/g' docker-compose.canary.yml
fi

# Deploy canary version
echo "🔧 Deploying canary version..."
docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.canary.yml up -d --force-recreate

# Wait for canary to be ready
echo "⏳ Waiting for canary to be ready..."
sleep 20

# Initial health check
if ! curl -f http://localhost:8502/health; then
    echo "❌ Canary health check failed. Rolling back..."
    docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.canary.yml down
    exit 1
fi

echo "✅ Canary is healthy. Starting progressive traffic rollout..."

# Progressive traffic rollout
for traffic_percent in "${TRAFFIC_STEPS[@]}"; do
    if [ $traffic_percent -lt $INITIAL_TRAFFIC ]; then
        continue
    fi

    echo "📈 Routing ${traffic_percent}% traffic to canary..."
    
    # Update load balancer configuration (placeholder)
    # In production, this would update nginx, AWS ALB, or service mesh
    ./scripts/update-load-balancer.sh $ENVIRONMENT canary $traffic_percent
    
    # Monitor canary performance
    echo "🔍 Monitoring canary performance for ${MONITORING_DURATION}s..."
    
    monitor_start=$(date +%s)
    monitor_end=$((monitor_start + MONITORING_DURATION))
    
    error_count=0
    max_errors=5
    
    while [ $(date +%s) -lt $monitor_end ]; do
        # Check canary health
        if ! curl -f http://localhost:8502/health > /dev/null 2>&1; then
            ((error_count++))
            echo "⚠️  Canary health check failed ($error_count/$max_errors)"
            
            if [ $error_count -ge $max_errors ]; then
                echo "❌ Canary unstable. Rolling back to 100% stable..."
                ./scripts/update-load-balancer.sh $ENVIRONMENT stable 100
                docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.canary.yml down
                exit 1
            fi
        fi
        
        # Check error rates (placeholder - would integrate with monitoring system)
        # error_rate=$(./scripts/get-metrics.sh error_rate)
        # if (( $(echo "$error_rate > 0.05" | bc -l) )); then
        #     echo "⚠️  Error rate too high: $error_rate"
        #     # Rollback logic
        # fi
        
        sleep $HEALTH_CHECK_INTERVAL
    done
    
    echo "✅ ${traffic_percent}% traffic stable. Proceeding to next step..."
    
    # If we reached 100%, canary becomes new stable
    if [ $traffic_percent -eq 100 ]; then
        echo "🎉 Canary deployment complete! Promoting to stable..."
        
        # Update stable to canary version
        docker-compose -f docker-compose.$ENVIRONMENT.yml down
        cp docker-compose.canary.yml docker-compose.$ENVIRONMENT.yml
        docker-compose -f docker-compose.$ENVIRONMENT.yml up -d
        
        # Cleanup canary
        docker-compose -f docker-compose.$ENVIRONMENT.yml -f docker-compose.canary.yml down
        
        echo "✅ Deployment successful!"
        exit 0
    fi
done

echo "✅ Canary deployment completed successfully at ${MAX_TRAFFIC}% traffic"
