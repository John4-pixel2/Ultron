#!/usr/bin/env python3
"""
Agentic Toolkit CLI - Unified Entry Point

Provides a single command interface for all toolkit capabilities:
- Agent swarm orchestration
- Healing strategies
- Tool scaffolding
- Testing and validation
- UX/UI generation
"""

import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Optional

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="🚀 Agentic Toolkit - Build intelligent tools with extraordinary UX/UI",
        prog="agentic-toolkit"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Swarm command
    swarm_parser = subparsers.add_parser("swarm", help="Run agent swarm orchestration")
    swarm_parser.add_argument("--objective", "-o", required=True, help="Task objective")
    swarm_parser.add_argument("--timeout", "-t", type=int, default=300, help="Timeout in seconds")
    
    # Heal command
    heal_parser = subparsers.add_parser("heal", help="Apply healing strategies to fix issues")
    heal_parser.add_argument("--target", "-t", required=True, help="Target path (file or directory)")
    heal_parser.add_argument("--strategy", "-s", default="auto", help="Healing strategy to use")
    
    # Scaffold command
    scaffold_parser = subparsers.add_parser("scaffold", help="Scaffold a new tool")
    scaffold_parser.add_argument("--name", "-n", required=True, help="Tool name")
    scaffold_parser.add_argument("--type", "-t", default="cli", choices=["cli", "web", "api", "agent"], help="Tool type")
    scaffold_parser.add_argument("--output", "-o", default="./", help="Output directory")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Run testing and validation")
    test_parser.add_argument("--suite", "-s", default="all", choices=["all", "unit", "integration", "efficiency", "swarm"], help="Test suite")
    test_parser.add_argument("--compare", "-c", action="store_true", help="Compare efficiency with baseline")
    
    # UI command
    ui_parser = subparsers.add_parser("ui", help="Generate UX/UI components")
    ui_parser.add_argument("--component", "-c", required=True, help="Component name")
    ui_parser.add_argument("--framework", "-f", default="streamlit", choices=["streamlit", "react", "svelte", "html"], help="UI framework")
    ui_parser.add_argument("--output", "-o", default="./components", help="Output directory")
    
    # Status command
    status_parser = subparsers.add_parser("status", help="Show toolkit status")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if args.command == "swarm":
        run_swarm(args)
    elif args.command == "heal":
        run_heal(args)
    elif args.command == "scaffold":
        run_scaffold(args)
    elif args.command == "test":
        run_test(args)
    elif args.command == "ui":
        run_ui(args)
    elif args.command == "status":
        show_status()


def run_swarm(args):
    """Run swarm orchestration"""
    logger.info(f"🧠 Running swarm orchestration for: {args.objective}")
    logger.info(f"⏱️  Timeout: {args.timeout}s")
    # Import and run orchestrator
    try:
        from core.orchestrator.swarm_orchestrator import SwarmOrchestrator, ResearchAgent, PlanningAgent, ExecutionAgent, ValidationAgent
        
        async def execute():
            orchestrator = SwarmOrchestrator(
                researcher=ResearchAgent(),
                planner=PlanningAgent(),
                executor=ExecutionAgent(),
                validator=ValidationAgent()
            )
            result = await orchestrator.execute_task(args.objective, timeout=args.timeout)
            print(f"\n✅ Task completed!")
            print(f"Success: {result.success}")
            print(f"Data: {result.data}")
            print(f"Confidence: {result.confidence:.2f}")
            print(f"Momentum Score: {result.momentum_score:.2f}")
        
        asyncio.run(execute())
    except Exception as e:
        logger.error(f"Swarm execution failed: {e}")
        sys.exit(1)


def run_heal(args):
    """Apply healing strategies"""
    logger.info(f"🔧 Applying healing strategy '{args.strategy}' to: {args.target}")
    try:
        from core.healing.healing_strategies import HealingStrategyRegistry, HealingContext
        
        async def execute():
            registry = HealingStrategyRegistry()
            context = HealingContext(
                target_path=args.target,
                strategy_name=args.strategy
            )
            
            strategy = registry.get_strategy(args.strategy)
            result = await strategy.apply(context)
            
            print(f"\n✅ Healing completed!")
            print(f"Success: {result['success']}")
            print(f"Fixes applied: {result['fixes_applied']}")
            print(f"Confidence: {result['confidence']:.2f}")
        
        asyncio.run(execute())
    except Exception as e:
        logger.error(f"Healing failed: {e}")
        sys.exit(1)


def run_scaffold(args):
    """Scaffold a new tool"""
    logger.info(f"🔨 Scaffolding new {args.type} tool: {args.name}")
    try:
        from core.dx.tool_template import ToolTemplate, QuickScaffold
        
        scaffold = QuickScaffold(output_dir=args.output)
        template = ToolTemplate(
            name=args.name,
            tool_type=args.type,
            description=f"A new {args.type} tool",
            capabilities=["process", "analyze", "output"],
            entry_point=f"{args.name.lower()}_main.py"
        )
        
        result = scaffold.create_from_template(template)
        print(f"\n✅ Tool scaffolded successfully!")
        print(f"Location: {result['path']}")
        print(f"Files created: {result['files_created']}")
    except Exception as e:
        logger.error(f"Scaffolding failed: {e}")
        sys.exit(1)


def run_test(args):
    """Run testing suite"""
    logger.info(f"🧪 Running test suite: {args.suite}")
    try:
        from core.testing.efficiency_tester import EfficiencyTester, SingleAgentBaseline
        
        if args.compare:
            logger.info("📊 Running efficiency comparison (swarm vs single-agent)")
            tester = EfficiencyTester()
            results = tester.run_comparison()
            print(f"\n✅ Efficiency comparison complete!")
            print(f"Swarm speedup: {results['speedup']:.2f}x")
            print(f"Quality improvement: {results['quality_improvement']:.1%}")
            print(f"Meets threshold (≥1.5x speed OR ≥20% quality): {results['meets_threshold']}")
        else:
            # Run standard tests
            import subprocess
            result = subprocess.run(
                ["python", "-m", "pytest", "tests/", "-v"],
                capture_output=True,
                text=True
            )
            print(result.stdout)
            if result.returncode != 0:
                print(result.stderr)
                sys.exit(1)
    except Exception as e:
        logger.error(f"Testing failed: {e}")
        sys.exit(1)


def run_ui(args):
    """Generate UX/UI components"""
    logger.info(f"🎨 Generating {args.component} component for {args.framework}")
    try:
        from core.ui.component_library import UIComponentLibrary, ComponentTemplate
        
        library = UIComponentLibrary(framework=args.framework)
        template = ComponentTemplate(
            name=args.component,
            component_type="widget",
            description=f"A {args.component} component",
            props={"title": "str", "data": "Any"}
        )
        
        result = library.generate_component(template, output_dir=args.output)
        print(f"\n✅ Component generated!")
        print(f"Location: {result['path']}")
        print(f"Files: {result['files']}")
    except Exception as e:
        logger.error(f"UI generation failed: {e}")
        sys.exit(1)


def show_status():
    """Show toolkit status"""
    print("\n🚀 Agentic Toolkit Status")
    print("=" * 40)
    
    status = {
        "swarm_orchestrator": "✅ Active",
        "healing_strategies": "✅ Active",
        "dx_layer": "✅ Active",
        "testing": "✅ Active",
        "ui_library": "✅ Active",
    }
    
    for component, state in status.items():
        print(f"  {component}: {state}")
    
    print("\nUse 'agentic-toolkit <command> --help' for command details")


if __name__ == "__main__":
    main()
