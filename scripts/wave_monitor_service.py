#!/usr/bin/env python3
"""
🌊 WAVE MONITOR BACKGROUND SERVICE
Läuft dauerhaft im Hintergrund und schreibt Logs

Usage:
    # Start background service
    python3 scripts/wave_monitor_service.py start
    
    # Stop service
    python3 scripts/wave_monitor_service.py stop
    
    # Check status
    python3 scripts/wave_monitor_service.py status
"""

import asyncio
import sys
import os
import signal
import subprocess
from pathlib import Path
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(project_root / ".env")

PID_FILE = Path("/tmp/wave_monitor_service.pid")
LOG_FILE = project_root / "logs" / "wave_monitor_service.log"


def write_log(message: str):
    """Write to service log"""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")


async def run_monitor():
    """Main monitor loop"""
    from src.core.wave_monitoring import WaveBasedMonitor
    
    write_log("🌊 Wave Monitor Service starting...")
    write_log(f"Environment loaded: SUPABASE_URL={'✅' if os.getenv('SUPABASE_URL') else '❌'}")
    
    try:
        monitor = WaveBasedMonitor(
            project_root=str(project_root),
            wave_interval=30,       # 30s zwischen Wellen
            max_items_per_wave=10,  # Max 10 Files
            rest_duration=5,        # 5s Pause
        )
        write_log("✅ WaveBasedMonitor initialized (local fallback if no Supabase)")
    except Exception as e:
        write_log(f"❌ Failed to initialize monitor: {e}")
        raise
    
    # Write PID
    PID_FILE.write_text(str(os.getpid()))
    write_log(f"PID {os.getpid()} written to {PID_FILE}")
    
    def signal_handler(sig, frame):
        write_log("🛑 Shutdown signal received")
        monitor.stop()
        if PID_FILE.exists():
            PID_FILE.unlink()
        sys.exit(0)
    
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        write_log("🚀 Starting monitor loop...")
        await monitor.start()
    except Exception as e:
        write_log(f"❌ Monitor error: {e}")
        import traceback
        write_log(traceback.format_exc())
        raise


def start_service():
    """Start monitor as background process"""
    if PID_FILE.exists():
        old_pid = PID_FILE.read_text().strip()
        try:
            os.kill(int(old_pid), 0)
            print(f"⚠️  Service already running (PID: {old_pid})")
            return
        except (ProcessLookupError, ValueError):
            PID_FILE.unlink()
    
    # Start in background
    cmd = [sys.executable, __file__, "_run"]
    subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True
    )
    
    print("🌊 Wave Monitor Service started")
    print(f"   Log: {LOG_FILE}")
    print(f"   PID: {PID_FILE}")
    print(f"   Check status: python3 {__file__} status")


def stop_service():
    """Stop background service"""
    if not PID_FILE.exists():
        print("⚠️  Service not running (no PID file)")
        return
    
    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, signal.SIGTERM)
        print(f"🛑 Stopped service (PID: {pid})")
        PID_FILE.unlink()
    except ProcessLookupError:
        print("⚠️  Service not running (stale PID file)")
        PID_FILE.unlink()
    except Exception as e:
        print(f"❌ Error stopping service: {e}")


def check_status():
    """Check if service is running"""
    if not PID_FILE.exists():
        print("🔴 Wave Monitor Service: STOPPED")
        return
    
    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, 0)  # Check if process exists
        print(f"🟢 Wave Monitor Service: RUNNING (PID: {pid})")
        
        # Show recent log
        if LOG_FILE.exists():
            lines = LOG_FILE.read_text().strip().split("\n")[-3:]
            print(f"   Recent log entries:")
            for line in lines:
                print(f"     {line}")
    except (ProcessLookupError, ValueError):
        print("🔴 Wave Monitor Service: STOPPED (stale PID)")
        PID_FILE.unlink()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "start":
        start_service()
    elif command == "stop":
        stop_service()
    elif command == "status":
        check_status()
    elif command == "_run":
        # Internal command to run the monitor
        try:
            asyncio.run(run_monitor())
        except KeyboardInterrupt:
            pass
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
