#!/usr/bin/env python3
"""
Agentic Toolkit - Integration Test

Quick verification that all components work together.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


def test_imports():
    """Test that all modules import successfully"""
    print("🔍 Testing imports...")
    
    try:
        from core.orchestrator.swarm_orchestrator import SwarmOrchestrator
        print("  ✅ SwarmOrchestrator")
    except Exception as e:
        print(f"  ❌ SwarmOrchestrator: {e}")
        return False
    
    try:
        from core.healing.healing_strategies import (
            HealingStrategyRegistry,
            TimeoutFallbackStrategy,
            ErrorFallbackStrategy
        )
        print("  ✅ Healing Strategies")
    except Exception as e:
        print(f"  ❌ Healing Strategies: {e}")
        return False
    
    try:
        from core.dx.tool_template import (
            ToolTemplate,
            QuickScaffold,
            quick_tool
        )
        print("  ✅ DX Layer")
    except Exception as e:
        print(f"  ❌ DX Layer: {e}")
        return False
    
    try:
        from core.testing.efficiency_tester import (
            EfficiencyTester,
            TestSuite
        )
        print("  ✅ Testing Infrastructure")
    except Exception as e:
        print(f"  ❌ Testing Infrastructure: {e}")
        return False
    
    try:
        from core.ui.component_library import (
            UIComponentLibrary,
            ComponentTemplate
        )
        print("  ✅ UI Component Library")
    except Exception as e:
        print(f"  ❌ UI Component Library: {e}")
        return False
    
    return True


async def test_healing_strategies():
    """Test healing strategies"""
    print("\n🩹 Testing healing strategies...")
    
    from core.healing.healing_strategies import (
        HealingStrategyRegistry,
        HealingContext,
        HealingTrigger
    )
    
    registry = HealingStrategyRegistry()
    print(f"  Registered strategies: {len(registry.strategies)}")
    
    # Test timeout handling
    context = HealingContext(
        trigger=HealingTrigger.TIMEOUT,
        stage="execution",
        attempt_count=1
    )
    
    result = await registry.apply_healing(context)
    print(f"  Timeout strategy applied: {result.success}")
    print(f"  Action: {result.action_taken}")
    
    return True


def test_dx_layer():
    """Test DX layer"""
    print("\n🔨 Testing DX layer...")
    
    from core.dx.tool_template import ToolTemplate, QuickScaffold
    
    # Create a test template
    template = ToolTemplate(
        name="TestTool",
        tool_type="cli",
        description="A test tool",
        capabilities=["test", "demo"]
    )
    
    print(f"  Template created: {template.name}")
    print(f"  Files generated: {len(template.files)}")
    
    # Scaffold it
    scaffold = QuickScaffold(output_dir="/tmp/test_tools")
    result = scaffold.create_from_template(template)
    
    print(f"  Scaffolded at: {result['path']}")
    print(f"  Files created: {result['files_created']}")
    
    return True


def test_ui_library():
    """Test UI component library"""
    print("\n🎨 Testing UI library...")
    
    from core.ui.component_library import (
        UIComponentLibrary,
        ComponentTemplate
    )
    
    library = UIComponentLibrary(framework="streamlit")
    print(f"  Available components: {len(library.components)}")
    
    # Test component generation
    template = ComponentTemplate(
        name="TestWidget",
        component_type="widget",
        description="A test widget",
        props={"title": "str", "value": "int"},
        framework="streamlit"
    )
    
    result = library.generate_component(template, output_dir="/tmp/test_components")
    print(f"  Component generated: {result['component']}")
    print(f"  Files: {result['files']}")
    
    return True


async def test_cli():
    """Test CLI functionality"""
    print("\n💻 Testing CLI...")
    
    import subprocess
    
    result = subprocess.run(
        ["python", "agentic_toolkit_cli.py", "status"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print("  ✅ CLI status command working")
        print(result.stdout)
        return True
    else:
        print(f"  ❌ CLI failed: {result.stderr}")
        return False


async def main():
    """Run all integration tests"""
    print("=" * 60)
    print("🚀 Agentic Toolkit - Integration Test")
    print("=" * 60)
    
    results = []
    
    # Test imports
    results.append(("Imports", test_imports()))
    
    # Test healing strategies
    results.append(("Healing Strategies", await test_healing_strategies()))
    
    # Test DX layer
    results.append(("DX Layer", test_dx_layer()))
    
    # Test UI library
    results.append(("UI Library", test_ui_library()))
    
    # Test CLI
    results.append(("CLI", await test_cli()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name}: {status}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Toolkit is ready to use.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check output above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
