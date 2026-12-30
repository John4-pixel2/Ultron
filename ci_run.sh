#!/bin/bash
# 🤖 CI Enhancement System - Run Script
# Einfache Ausführung aller CI-Agenten ohne Kommentar-Probleme

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Farben für Output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_header() {
    echo ""
    echo "=================================================="
    echo -e "${BLUE}$1${NC}"
    echo "=================================================="
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Hilfe anzeigen
show_help() {
    cat << EOF
🤖 CI Enhancement System - Commands

Usage: ./ci_run.sh [command] [options]

Commands:
    analyze <workflow>     Analyze workflow for patterns
    optimize <workflow>   Generate optimization suggestions
    cache <workflow>       Analyze caching opportunities
    cost [all|<workflow>]  Analyze costs
    status                 Show system status
    roadmap                Show enhancement roadmap
    apply <workflow>       Apply low-risk optimizations
    test                   Test all agents
    help                   Show this help

Examples:
    ./ci_run.sh analyze tests.yml
    ./ci_run.sh optimize quality-check.yml
    ./ci_run.sh cache quality-check.yml
    ./ci_run.sh cost all
    ./ci_run.sh status

EOF
}

# Workflow analysieren
cmd_analyze() {
    local workflow="${1:-tests.yml}"
    print_header "🔍 Analyzing: $workflow"
    python3 -m src.core.ci_pattern_analyzer --workflow "$workflow"
}

# Optimierungen vorschlagen
cmd_optimize() {
    local workflow="${1:-tests.yml}"
    print_header "🤖 Optimizing: $workflow"
    python3 -m src.ai.agents.ci_optimization_agent "$workflow"
}

# Caching analysieren
cmd_cache() {
    local workflow="${1:-quality-check.yml}"
    print_header "⚡ Caching Analysis: $workflow"
    python3 -m src.ai.agents.adaptive_caching_agent "$workflow"
}

# Kosten analysieren
cmd_cost() {
    local target="${1:-all}"
    print_header "💰 Cost Analysis: $target"
    python3 -m src.ai.agents.cost_optimization_agent "$target"
}

# System-Status
cmd_status() {
    print_header "🎯 System Status"
    python3 src/core/ci_system_status.py
}

# Roadmap
cmd_roadmap() {
    print_header "🗺️  Enhancement Roadmap"
    python3 src/core/ci_enhancement_roadmap.py
}

# Low-Risk Optimierungen anwenden
cmd_apply() {
    local workflow="${1:-tests.yml}"
    print_header "🔧 Applying Optimizations: $workflow"
    print_warning "Applying low-risk changes..."
    python3 -m src.ai.agents.ci_optimization_agent "$workflow" --auto-apply
}

# Alle Agenten testen
cmd_test() {
    print_header "🧪 Testing All Agents"
    
    echo "1. Testing CI Pattern Analyzer..."
    if python3 -m src.core.ci_pattern_analyzer --workflow tests.yml > /dev/null 2>&1; then
        print_success "Pattern Analyzer works"
    else
        print_error "Pattern Analyzer failed"
    fi
    
    echo "2. Testing CI Optimization Agent..."
    if python3 -m src.ai.agents.ci_optimization_agent tests.yml > /dev/null 2>&1; then
        print_success "Optimization Agent works"
    else
        print_error "Optimization Agent failed"
    fi
    
    echo "3. Testing Adaptive Caching Agent..."
    if python3 -m src.ai.agents.adaptive_caching_agent quality-check.yml > /dev/null 2>&1; then
        print_success "Caching Agent works"
    else
        print_error "Caching Agent failed"
    fi
    
    echo "4. Testing Cost Optimization Agent..."
    if python3 -m src.ai.agents.cost_optimization_agent all > /dev/null 2>&1; then
        print_success "Cost Agent works"
    else
        print_error "Cost Agent failed"
    fi
    
    print_success "All tests completed!"
}

# Main
main() {
    local command="${1:-help}"
    shift || true
    
    case "$command" in
        analyze)
            cmd_analyze "$@"
            ;;
        optimize)
            cmd_optimize "$@"
            ;;
        cache)
            cmd_cache "$@"
            ;;
        cost)
            cmd_cost "$@"
            ;;
        status)
            cmd_status
            ;;
        roadmap)
            cmd_roadmap
            ;;
        apply)
            cmd_apply "$@"
            ;;
        test)
            cmd_test
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Unknown command: $command"
            show_help
            exit 1
            ;;
    esac
}

main "$@"
