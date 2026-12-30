#!/bin/bash
# Hybrid Deployment Orchestrator
# Intelligently chooses between Blue-Green and Canary based on deployment characteristics

ENVIRONMENT=$1
DEPLOYMENT_TYPE=$2  # "auto", "blue-green", "canary"
if [ -z "$ENVIRONMENT" ]; then
    echo "Usage: $0 <environment> [deployment_type]"
    echo "Example: $0 production auto"
    echo "Deployment types: auto, blue-green, canary"
    exit 1
fi

# Default to auto-detection
DEPLOYMENT_TYPE=${DEPLOYMENT_TYPE:-auto}

echo "🚀 Hybrid Deployment Orchestrator"
echo "🌍 Environment: $ENVIRONMENT"
echo "🔄 Deployment Type: $DEPLOYMENT_TYPE"

# Function to analyze commit and determine deployment strategy
analyze_deployment_strategy() {
    local commit_message=$(git log -1 --pretty=%B HEAD)
    local changed_files=$(git diff --name-only HEAD~1 HEAD)
    local branch_name=$(git rev-parse --abbrev-ref HEAD)
    
    echo "🔍 Analyzing deployment characteristics..."
    echo "📝 Commit: $commit_message"
    echo "📁 Changed files: $changed_files"
    echo "🌿 Branch: $branch_name"
    
    # Decision Criteria
    local use_blue_green=false
    local use_canary=false
    local reason=""
    
    # Major release indicators
    if echo "$commit_message" | grep -qiE "(major|release|breaking|v[0-9]+\.[0-9]+\.[0-9]+)|"; then
        use_blue_green=true
        reason="Major release detected - using Blue-Green for zero-downtime"
    # Database migration
    elif echo "$changed_files" | grep -qiE "(migration|schema|database)"; then
        use_blue_green=true
        reason="Database changes detected - using Blue-Green for safe migration"
    # Infrastructure changes
    elif echo "$changed_files" | grep -qiE "(docker|k8s|infrastructure|terraform)"; then
        use_blue_green=true
        reason="Infrastructure changes detected - using Blue-Green for isolation"
    # Security patches
    elif echo "$commit_message" | grep -qiE "(security|patch|cve)"; then
        use_blue_green=true
        reason="Security patch detected - using Blue-Green for immediate rollback"
    # Feature updates
    elif echo "$commit_message" | grep -qiE "(feature|feat|add)"; then
        use_canary=true
        reason="Feature update detected - using Canary for progressive rollout"
    # Bug fixes
    elif echo "$commit_message" | grep -qiE "(fix|bug|hotfix)"; then
        use_canary=true
        reason="Bug fix detected - using Canary for risk mitigation"
    # Performance improvements
    elif echo "$commit_message" | grep -qiE "(performance|perf|optimize)"; then
        use_canary=true
        reason="Performance change detected - using Canary for validation"
    # Default: Canary for lower risk
    else
        use_canary=true
        reason="Default strategy - using Canary for progressive rollout"
    fi
    
    # Override for main branch production deployments
    if [ "$branch_name" = "main" ] && [ "$ENVIRONMENT" = "production" ]; then
        use_blue_green=true
        use_canary=false
        reason="Production main branch - using Blue-Green for maximum safety"
    fi
    
    # Return decision
    if [ "$use_blue_green" = true ]; then
        echo "✅ Decision: Blue-Green Deployment"
        echo "📋 Reason: $reason"
        return 0  # 0 = blue-green
    else
        echo "✅ Decision: Canary Deployment"
        echo "📋 Reason: $reason"
        return 1  # 1 = canary
    fi
}

# Main deployment logic
if [ "$DEPLOYMENT_TYPE" = "auto" ]; then
    echo "🤖 Auto-detecting optimal deployment strategy..."
    if analyze_deployment_strategy; then
        DEPLOYMENT_TYPE="blue-green"
    else
        DEPLOYMENT_TYPE="canary"
    fi
fi

echo "🎯 Executing $DEPLOYMENT_TYPE deployment..."

# Execute chosen strategy
case $DEPLOYMENT_TYPE in
    blue-green)
        echo "🔄 Starting Blue-Green Deployment..."
        ./scripts/blue_green_deploy.sh $ENVIRONMENT
        ;;
    canary)
        echo "🚀 Starting Canary Deployment..."
        ./scripts/canary-deploy.sh $ENVIRONMENT 5  # Start with 5% traffic
        ;;
    *)
        echo "❌ Unknown deployment type: $DEPLOYMENT_TYPE"
        exit 1
        ;;
esac

# Post-deployment validation
if [ $? -eq 0 ]; then
    echo "✅ Deployment successful!"
    
    # Run post-deployment health checks
    echo "🔍 Running post-deployment health checks..."
    ./scripts/health-check.sh $ENVIRONMENT
    
    # Generate deployment report
    echo "📊 Generating deployment report..."
    ./scripts/generate-deployment-report.sh $ENVIRONMENT $DEPLOYMENT_TYPE
    
    echo "🎉 Hybrid deployment completed successfully!"
else
    echo "❌ Deployment failed!"
    
    # Automatic rollback for failed deployments
    echo "🔄 Initiating automatic rollback..."
    ./scripts/emergency-rollback.sh $ENVIRONMENT
    
    exit 1
fi
