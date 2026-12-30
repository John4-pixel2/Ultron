#!/usr/bin/env python3
"""
Supervisor Control Panel - Easy access to monitoring and control
"""

import argparse
import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.enhanced_supervisor_loop import EnhancedSupervisorLoop

from tools.process_monitor import get_monitor, show_dashboard


def show_current_status():
    """Show current status of all processes"""
    print("🔍 Current Process Status:")
    show_dashboard()


async def start_enhanced_supervisor(project_path: Path, interval: int = 60):
    """Start the enhanced supervisor with monitoring"""
    print(f"🚀 Starting Enhanced Supervisor for: {project_path}")
    print(f"⏰ Check interval: {interval} seconds")
    print("📊 Real-time monitoring enabled")
    print("Press Ctrl+C to stop\n")

    supervisor = EnhancedSupervisorLoop(project_path, interval)
    await supervisor.run()


async def test_monitoring():
    """Test the monitoring system"""
    print("🧪 Testing Process Monitoring System...")

    from tools.process_monitor import MonitoredSubprocess

    monitor = get_monitor()
    subprocess_runner = MonitoredSubprocess(monitor)

    # Test with a few sample processes
    test_commands = [
        (
            [
                "python3",
                "-c",
                "import time; print('Starting test 1...'); time.sleep(3); print('Test 1 complete!')",
            ],
            "Test Process 1",
        ),
        (
            [
                "python3",
                "-c",
                "import time; print('Starting test 2...'); time.sleep(2); print('Test 2 complete!')",
            ],
            "Test Process 2",
        ),
        (["python3", "-c", "print('Quick test 3')"], "Test Process 3"),
    ]

    for cmd, name in test_commands:
        print(f"\n🎯 Running: {name}")
        result = await subprocess_runner.run_with_monitoring(cmd, name, timeout=10)
        print(f"Result: {result}")

    print("\n📊 Final Status:")
    show_dashboard()


def main():
    parser = argparse.ArgumentParser(description="Supervisor Control Panel")
    parser.add_argument(
        "action", choices=["status", "start", "test"], help="Action to perform"
    )
    parser.add_argument(
        "--project", "-p", default=".", help="Project path (for start action)"
    )
    parser.add_argument(
        "--interval",
        "-i",
        type=int,
        default=60,
        help="Check interval in seconds (for start action)",
    )

    args = parser.parse_args()

    if args.action == "status":
        show_current_status()
    elif args.action == "start":
        project_path = Path(args.project).absolute()
        asyncio.run(start_enhanced_supervisor(project_path, args.interval))
    elif args.action == "test":
        asyncio.run(test_monitoring())


if __name__ == "__main__":
    main()
