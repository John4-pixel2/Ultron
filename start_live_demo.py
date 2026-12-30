"""
AQUAL Live Demo Starter
Startet das komplette System für Live-Visualisierung
"""

import subprocess
import sys
import time


def start_live_demo():
    """Startet das komplette AQUAL System für Live-Demo"""
    print("🚀 AQUAL Live Demo Starter")
    print("=" * 50)
    print("📊 Starting Dashboard...")
    dashboard_cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "start_dashboard.py",
        "--server.port",
        "8501",
        "--server.runOnSave",
        "true",
    ]
    try:
        dashboard_process = subprocess.Popen(
            dashboard_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        print("✅ Dashboard started on http://localhost:8501")
        time.sleep(3)
    except Exception as e:
        print(f"❌ Failed to start dashboard: {e}")
        return
    print("🤖 Starting Autonomous Supervisor...")
    supervisor_cmd = [
        sys.executable,
        "src/ai_swarm_supervisor/supervisor.py",
        "--autonomous",
    ]
    try:
        supervisor_process = subprocess.Popen(
            supervisor_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        print("✅ Supervisor started in autonomous mode")
        time.sleep(2)
    except Exception as e:
        print(f"❌ Failed to start supervisor: {e}")
        dashboard_process.terminate()
        return
    print("🧠 Generating demo learning events...")
    try:
        demo_cmd = [
            sys.executable,
            "-c",
            "\nimport asyncio\nfrom src.core.aqual_learning_engine import create_learning_engine\nfrom src.core.event_bus import EventBus, Event, EventType\nfrom pathlib import Path\n\nasync def generate_demo_events():\n    event_bus = EventBus()\n    await event_bus.start()\n    \n    learning_engine = create_learning_engine(Path('.'), event_bus)\n    \n    # Simuliere verschiedene Events\n    events = [\n        Event(type=EventType.TASK_FAILED, data={'error': 'validation_failure', 'file': 'demo.py'}, source='Demo'),\n        Event(type=EventType.ERROR_DETECTED, data={'duration': 45, 'operation': 'analysis'}, source='Demo'),\n        Event(type=EventType.CODE_ANALYZED, data={'quality_score': 7.5, 'issues': 3}, source='Demo'),\n    ]\n    \n    for event in events:\n        await event_bus.publish(event)\n        await asyncio.sleep(0.1)\n    \n    await asyncio.sleep(1)\n    await event_bus.stop()\n    print('Demo events generated!')\n\nasyncio.run(generate_demo_events())\n",
        ]
        subprocess.run(demo_cmd, check=True, capture_output=True)
        print("✅ Demo learning events generated")
    except Exception as e:
        print(f"⚠️ Could not generate demo events: {e}")
    print("📡 Starting Live Monitor...")
    try:
        monitor_process = subprocess.Popen(
            [sys.executable, "live_supervisor_monitor.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        print("✅ Live monitor started")
    except Exception as e:
        print(f"⚠️ Could not start live monitor: {e}")
        monitor_process = None
    print("\n" + "=" * 50)
    print("🎉 AQUAL Live Demo is running!")
    print("=" * 50)
    print("📊 Dashboard: http://localhost:8501")
    print("🧠 Navigate to 'Learning' page for live visualization")
    print("🔴 Enable 'Live Auto-Refresh (5s)' for real-time updates")
    print("\n💡 Tips:")
    print("  • Watch the Live Activity Stream for real-time events")
    print("  • Monitor the Process table for running components")
    print("  • Check Learning Status for intelligence growth")
    print("  • Use the control buttons to trigger actions")
    print("\n⏹️  Press Ctrl+C to stop all processes")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping AQUAL Live Demo...")
        processes = [dashboard_process, supervisor_process]
        if monitor_process:
            processes.append(monitor_process)
        for process in processes:
            if process and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        print("✅ All processes stopped")
        print("👋 AQUAL Live Demo ended")


if __name__ == "__main__":
    start_live_demo()
