#!/usr/bin/env python3
"""
Production Supervisor - Ready for real continuous operation
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.working_supervisor import WorkingSupervisor


async def main():
    print("🚀 Production AI Supervisor Starting...")
    print("🤖 Integrating with TeamDispatcher for collaborative problem-solving")
    print("📁 Monitoring: src/experiments/")
    print("⏰ Check interval: 60 seconds")
    print("🛑 Press Ctrl+C to stop gracefully")
    print("=" * 60)

    supervisor = WorkingSupervisor()

    try:
        # Run continuous supervision with 60-second intervals
        await supervisor.run_continuous(interval=60)
    except KeyboardInterrupt:
        print("\n🛑 Production supervisor stopped gracefully")
        print("📊 Final statistics:")
        print(f"   📁 Files processed: {len(supervisor.processed_files)}")
        print("   ✅ System ready for next run")


if __name__ == "__main__":
    asyncio.run(main())
