#!/usr/bin/env python3
"""
Simple Test Script - Direct testing of the design workflow
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv

load_dotenv(".env.development")


async def test_simple_workflow():
    """Test the workflow with a simple approach"""
    print("🚀 SIMPLE DESIGN WORKFLOW TEST")
    print("=" * 50)

    try:
        # Test 1: Import and create manager
        from src.ai.design_workflow_manager import DesignComplexity, design_manager

        print("✅ Design workflow manager imported")

        # Test 2: Create a simple request
        req_id = design_manager.create_design_request(
            title="Test: Add Hello World Component",
            description="Create a simple hello world component for testing",
            complexity=DesignComplexity.SIMPLE,
        )
        print(f"✅ Design request created: {req_id}")

        # Test 3: Check the request exists
        if req_id in design_manager.active_requests:
            request = design_manager.active_requests[req_id]
            print(f"✅ Request found: {request.title}")
            print(f"   Complexity: {request.complexity.value}")
            print(f"   Status: {request.status}")
        else:
            print("❌ Request not found in active requests")
            return

        # Test 4: Try to execute just the analysis phase
        print("\n🔄 Testing Analysis Phase...")
        try:
            analysis_result = await design_manager._execute_analysis_phase(request)
            print(f"✅ Analysis completed: {analysis_result.get('status', 'unknown')}")
            if analysis_result.get("output"):
                print(f"   Output: {analysis_result['output'][:100]}...")
        except Exception as e:
            print(f"❌ Analysis failed: {e}")
            import traceback

            traceback.print_exc()
            return

        print("\n🎉 SIMPLE TEST COMPLETED SUCCESSFULLY!")
        print("The core workflow is working - now let's test the full workflow...")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_simple_workflow())
