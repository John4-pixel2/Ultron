#!/usr/bin/env python3
"""
🌊 QUICK WAVE MONITOR TEST
Startet den Monitor für 3-5 Wellen und zeigt Live-Stats
Usage: python3 scripts/run_wave_monitor_quick_test.py
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(project_root / ".env")

from src.core.wave_monitoring import WaveBasedMonitor

async def main():
    print("🌊 WAVE MONITOR QUICK TEST")
    print("=" * 50)
    print("Starting 3-5 waves with 10s intervals...")
    print("Press Ctrl+C to stop early\n")
    
    monitor = WaveBasedMonitor(
        project_root=str(project_root),
        wave_interval=10,      # 10s zwischen Wellen
        max_items_per_wave=5,  # Max 5 Files
        rest_duration=3,       # 3s Pause
    )
    
    # Start monitor
    task = asyncio.create_task(monitor.start())
    
    try:
        # Run for 60 seconds
        await asyncio.sleep(60)
    except asyncio.CancelledError:
        print("\n🛑 Interrupted")
    
    # Stop and show results
    monitor.stop()
    
    try:
        await task
    except asyncio.CancelledError:
        pass
    
    # Stats
    stats = monitor.get_wave_stats()
    print(f"\n📊 TEST COMPLETE:")
    print(f"   🌊 Waves: {stats.get('waves_completed', 0)}")
    print(f"   📁 Files: {stats.get('total_files_processed', 0)}")
    print(f"   ⚠️  Issues: {stats.get('total_issues_found', 0)}")
    print(f"   ⏱️  Avg Duration: {stats.get('avg_wave_duration_sec', 0):.2f}s")
    print(f"   📦 Pending: {stats.get('pending_files', 0)} files")
    
    print(f"\n✅ Dashboard should now show new logs!")
    print(f"   Run: streamlit run pages/supervisor_dashboard.py")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Test cancelled by user")
        sys.exit(0)
