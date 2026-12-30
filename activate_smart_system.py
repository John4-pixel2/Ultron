"""
🚀 ACTIVATE SMART SYSTEM

Aktiviert unser smartes System für echte Selbst-Heilung.

Dieses Skript:
1. Startet ControllingManager im Hintergrund
2. Überwacht unsere eigenen Dateien
3. Aktiviert Auto-Healing
4. Loggt alle Aktionen

Usage:
    python activate_smart_system.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.controlling_manager import ControllingManager


async def main():
    print("🚀 ACTIVATING SMART SELF-HEALING SYSTEM")
    print("=" * 60)
    
    # Initialize with file watching
    manager = ControllingManager(
        project_root=str(Path(__file__).parent)
    )
    
    print("\n✅ ControllingManager initialized")
    print("   📁 Watching: src/core/")
    print("   🔧 Auto-Healing: ENABLED")
    print("   🎓 Learning: ENABLED")
    print("   📊 Dashboard: ENABLED")
    
    # Start background monitoring
    await manager.start()
    
    print("\n🤖 SYSTEM IS NOW SMART & AUTONOMOUS!")
    print("   • Watching files for changes...")
    print("   • Auto-fixing issues...")
    print("   • Learning from patterns...")
    print("   • Press Ctrl+C to stop")
    
    # Keep running
    try:
        while True:
            await asyncio.sleep(10)
            status = manager.get_status()
            print(f"\n📊 Status: {status.get('files_watched', 0)} files, "
                  f"{status.get('issues_detected', 0)} issues, "
                  f"{status.get('auto_fixed', 0)} auto-fixed")
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping smart system...")
        manager.stop()
        print("✅ System stopped gracefully")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
