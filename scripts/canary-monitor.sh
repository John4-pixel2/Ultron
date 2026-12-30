#!/bin/bash
# Canary Monitoring and Metrics Collection
# Collects and analyzes metrics during canary deployments

ENVIRONMENT=$1
CANARY_VERSION=$2
STABLE_VERSION=$3
MONITORING_DURATION=${4:-300}  # Default 5 minutes

if [ -z "$ENVIRONMENT" ] || [ -z "$CANARY_VERSION" ]; then
    echo "Usage: $0 <environment> <canary_version> [stable_version] [monitoring_duration_seconds]"
    echo "Example: $0 production v2.1.0 v2.0.9 600"
    exit 1
fi

echo "📊 Canary Monitoring System"
echo "🌍 Environment: $ENVIRONMENT"
echo "🆕 Canary Version: $CANARY_VERSION"
echo "✅ Stable Version: ${STABLE_VERSION:-unknown}"
echo "⏱️  Monitoring Duration: ${MONITORING_DURATION}s"

# Metrics storage
METRICS_DIR="/tmp/canary_metrics_${ENVIRONMENT}_${CANARY_VERSION}"
mkdir -p "$METRICS_DIR"

# Function to collect HTTP metrics
collect_http_metrics() {
    local endpoint=$1
    local output_file="$METRICS_DIR/http_metrics.json"
    
    echo "📡 Collecting HTTP metrics for $endpoint..."
    
    # Response time metrics
    response_times=()
    for i in {1..10}; do
        start_time=$(date +%s%N)
        curl -f -s -o /dev/null -w "%{http_code}" "$endpoint" || echo "000"
        end_time=$(date +%s%N)
        response_time=$(( (end_time - start_time) / 1000000 ))
        response_times+=($response_time)
        sleep 1
    done
    
    # Calculate statistics
    avg_time=$(echo "${response_times[@]}" | awk '{sum=0; for(i=1;i<=NF;i++) sum+=$i; print sum/NF}')
    max_time=$(echo "${response_times[@]}" | awk '{max=0; for(i=1;i<=NF;i++) if($i>max) max=$i; print max}')
    min_time=$(echo "${response_times[@]}" | awk '{min=999999; for(i=1;i<=NF;i++) if($i<min) min=$i; print min}')
    
    cat > "$output_file" << EOF
{
  "endpoint": "$endpoint",
  "avg_response_time_ms": $avg_time,
  "max_response_time_ms": $max_time,
  "min_response_time_ms": $min_time,
  "samples": ${#response_times[@]},
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
EOF
    
    echo "✅ HTTP metrics collected: avg=${avg_time}ms, max=${max_time}ms, min=${min_time}ms"
}

# Function to collect error rates
collect_error_rates() {
    local canary_endpoint=$1
    local stable_endpoint=$2
    local output_file="$METRICS_DIR/error_rates.json"
    
    echo "🚨 Collecting error rates..."
    
    canary_errors=0
    stable_errors=0
    total_requests=50
    
    for i in $(seq 1 $total_requests); do
        # Canary request
        if ! curl -f -s -o /dev/null "$canary_endpoint"; then
            ((canary_errors++))
        fi
        
        # Stable request (if provided)
        if [ -n "$stable_endpoint" ]; then
            if ! curl -f -s -o /dev/null "$stable_endpoint"; then
                ((stable_errors++))
            fi
        fi
        
        sleep 0.5
    done
    
    canary_error_rate=$(echo "scale=4; $canary_errors / $total_requests" | bc)
    stable_error_rate=$(echo "scale=4; $stable_errors / $total_requests" | bc)
    
    cat > "$output_file" << EOF
{
  "canary_error_rate": $canary_error_rate,
  "canary_errors": $canary_errors,
  "stable_error_rate": $stable_error_rate,
  "stable_errors": $stable_errors,
  "total_requests": $total_requests,
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
EOF
    
    echo "✅ Error rates collected: canary=${canary_error_rate}, stable=${stable_error_rate}"
}

# Function to analyze canary health
analyze_canary_health() {
    local output_file="$METRICS_DIR/health_analysis.json"
    
    echo "🔍 Analyzing canary health..."
    
    # Load metrics
    if [ -f "$METRICS_DIR/http_metrics.json" ] && [ -f "$METRICS_DIR/error_rates.json" ]; then
        http_metrics=$(cat "$METRICS_DIR/http_metrics.json")
        error_rates=$(cat "$METRICS_DIR/error_rates.json")
        
        # Extract values using jq (or fallback to grep)
        avg_response_time=$(echo "$http_metrics" | grep -o '"avg_response_time_ms":[0-9.]*' | cut -d: -f2)
        canary_error_rate=$(echo "$error_rates" | grep -o '"canary_error_rate":[0-9.]*' | cut -d: -f2)
        
        # Health thresholds
        max_response_time_threshold=2000  # 2 seconds
        max_error_rate_threshold=0.05     # 5%
        
        health_status="healthy"
        issues=()
        
        # Check response time
        if (( $(echo "$avg_response_time > $max_response_time_threshold" | bc -l) )); then
            health_status="degraded"
            issues+=("Response time too high: ${avg_response_time}ms > ${max_response_time_threshold}ms")
        fi
        
        # Check error rate
        if (( $(echo "$canary_error_rate > $max_error_rate_threshold" | bc -l) )); then
            health_status="unhealthy"
            issues+=("Error rate too high: ${canary_error_rate} > ${max_error_rate_threshold}")
        fi
        
        # Generate analysis
        issues_json=$(printf '%s\n' "${issues[@]}" | jq -R . | jq -s .)
        
        cat > "$output_file" << EOF
{
  "health_status": "$health_status",
  "avg_response_time_ms": $avg_response_time,
  "canary_error_rate": $canary_error_rate,
  "response_time_threshold_ms": $max_response_time_threshold,
  "error_rate_threshold": $max_error_rate_threshold,
  "issues": $issues_json,
  "recommendation": "$([ "$health_status" = "healthy" ] && echo "Continue canary rollout" || echo "Rollback to stable version")",
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
EOF
        
        echo "✅ Health analysis completed: $health_status"
        echo "📋 Recommendation: $([ "$health_status" = "healthy" ] && echo "Continue canary rollout" || echo "Rollback to stable version")"
        
        # Return health status
        [ "$health_status" = "healthy" ] && return 0 || return 1
    else
        echo "❌ Metrics not available for analysis"
        return 1
    fi
}

# Main monitoring loop
echo "🎯 Starting continuous monitoring..."
monitor_start=$(date +%s)
monitor_end=$((monitor_start + MONITORING_DURATION))

while [ $(date +%s) -lt $monitor_end ]; do
    echo "🔄 Monitoring cycle at $(date)"
    
    # Collect metrics
    collect_http_metrics "http://localhost:8502/health"
    collect_error_rates "http://localhost:8502/health" "http://localhost:8501/health"
    
    # Analyze health
    if ! analyze_canary_health; then
        echo "⚠️ Canary health check failed!"
        echo "📋 Detailed analysis:"
        cat "$METRICS_DIR/health_analysis.json"
        exit 1
    fi
    
    # Wait for next cycle
    sleep 60
done

echo "✅ Monitoring completed successfully"
echo "📊 Metrics saved to: $METRICS_DIR"

# Generate final report
cat > "$METRICS_DIR/final_report.json" << EOF
{
  "environment": "$ENVIRONMENT",
  "canary_version": "$CANARY_VERSION",
  "stable_version": "${STABLE_VERSION:-unknown}",
  "monitoring_duration_seconds": $MONITORING_DURATION,
  "metrics_directory": "$METRICS_DIR",
  "status": "completed",
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
EOF

echo "📋 Final report generated"
cat "$METRICS_DIR/final_report.json"
