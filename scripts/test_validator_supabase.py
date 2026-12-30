#!/usr/bin/env python3
"""
🧪 Test Validator Agent - Supabase-Aware Checks
"""

import os
import sys
import asyncio
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "swarm"))

from swarm.agents.validator_agent import ValidatorAgent


async def test_validator_supabase_checks():
    print("🧪 Testing Validator Agent - Supabase-Aware Checks")
    print("=" * 60)

    try:
        validator = ValidatorAgent()

        print(f"✅ Validator Agent created")
        print(f"   Name: {validator.name}")
        print(f"   Capabilities: {', '.join(validator.capabilities)}")

        # Run Supabase-aware checks
        print("\n🔍 Running Supabase-aware checks...")
        results = await validator.supabase_aware_checks()

        print(f"\n📊 Results Summary:")
        print(f"   Total Checks: {results['summary']['total_checks']}")
        print(f"   Passed: {results['summary']['passed']}")
        print(f"   Warnings: {results['summary']['warnings']}")
        print(f"   Critical: {results['summary']['critical']}")

        print(f"\n🔧 Environment Variables:")
        for var, check in results['checks']['env_vars'].items():
            status = "✅" if check['present'] else "❌"
            print(f"   {status} {var}: {'Set' if check['present'] else 'Not set'}")

        print(f"\n📁 Client Usage Paths:")
        for pattern, check in results['checks']['client_usage'].items():
            status = "✅" if check['exists'] else "❌"
            print(f"   {status} {pattern}: {'Exists' if check['exists'] else 'Not found'}")

        print(f"\n🔒 RLS Gaps:")
        for gap_info in results['checks']['rls_gaps']:
            print(f"   ⚠️  {gap_info['gap']}")

        if results['recommendations']:
            print(f"\n💡 Recommendations:")
            for rec in results['recommendations']:
                print(f"   - {rec}")

        print("\n✅ SUPABASE-AWARE CHECKS COMPLETED!")
        return True

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🧪 Validator Supabase-Aware Checks Test Suite")
    print("=" * 50)

    success = asyncio.run(test_validator_supabase_checks())

    if success:
        print("\n✅ TEST PASSED!")
    else:
        print("\n❌ TEST FAILED")
