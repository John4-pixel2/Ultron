#!/usr/bin/env python3
"""
🛡️ Supabase Watchdog - Keep-Alive Service

Verhindert dass Supabase in Sleep-Mode geht.
Starten: python3 scripts/supabase_watchdog.py start
Status:  python3 scripts/supabase_watchdog.py status
Stoppen: python3 scripts/supabase_watchdog.py stop
"""

import asyncio
import sys
import os
import signal
import subprocess
import json
from pathlib import Path
from datetime import datetime

# Add project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
load_dotenv(project_root / ".env")

PID_FILE = Path("/tmp/supabase_watchdog.pid")
LOG_FILE = project_root / "logs" / "supabase_watchdog.log"
STATE_FILE = project_root / ".supabase_watchdog_state.json"


def write_log(message: str):
    """Write to log file"""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")
    print(message)


def save_state(state: dict):
    """Save current state"""
    STATE_FILE.write_text(json.dumps(state, indent=2, default=str))


def load_state() -> dict:
    """Load saved state"""
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


async def run_watchdog():
    """Main watchdog loop"""
    from src.core.supabase_health_monitor import SupabaseKeepAliveService
    
    write_log("🛡️ Supabase Watchdog starting...")
    write_log(f"Environment: SUPABASE_URL={'✅' if os.getenv('SUPABASE_URL') else '❌'}")
    
    service = SupabaseKeepAliveService(project_root)
    
    # Status callback
    def on_status(status, result):
        state = {
            "status": status.value,
            "response_time_ms": result.response_time_ms,
            "timestamp": datetime.now().isoformat(),
            "pid": os.getpid()
        }
        save_state(state)
    
    service.monitor.on_status_change(on_status)
    
    # Write PID
    PID_FILE.write_text(str(os.getpid()))
    write_log(f"PID {os.getpid()} written to {PID_FILE}")
    
    def signal_handler(sig, frame):
        write_log("🛑 Shutdown signal received")
        service.stop()
        if PID_FILE.exists():
            PID_FILE.unlink()
        sys.exit(0)
    
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        await service.start()
        
        # Keep running
        while True:
            await asyncio.sleep(1)
            
    except Exception as e:
        write_log(f"❌ Watchdog error: {e}")
        import traceback
        write_log(traceback.format_exc())
        raise


def start_service():
    """Start watchdog as background process"""
    if PID_FILE.exists():
        old_pid = PID_FILE.read_text().strip()
        try:
            os.kill(int(old_pid), 0)
            print(f"⚠️  Watchdog already running (PID: {old_pid})")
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
    
    print("🛡️ Supabase Watchdog started")
    print(f"   Log: {LOG_FILE}")
    print(f"   Status: python3 {__file__} status")


def stop_service():
    """Stop watchdog"""
    if not PID_FILE.exists():
        print("⚠️  Watchdog not running")
        return
    
    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, signal.SIGTERM)
        print(f"🛑 Stopped watchdog (PID: {pid})")
        PID_FILE.unlink()
        if STATE_FILE.exists():
            STATE_FILE.unlink()
    except ProcessLookupError:
        print("⚠️  Watchdog not running (stale PID)")
        PID_FILE.unlink()
    except Exception as e:
        print(f"❌ Error stopping: {e}")


def check_status():
    """Check watchdog status"""
    if not PID_FILE.exists():
        print("🔴 Supabase Watchdog: STOPPED")
        return
    
    try:
        pid = int(PID_FILE.read_text().strip())
        os.kill(pid, 0)
        
        state = load_state()
        status = state.get("status", "unknown")
        response_time = state.get("response_time_ms", 0)
        
        status_emoji = {
            "online": "🟢",
            "slow": "🟡",
            "sleeping": "😴",
            "offline": "🔴",
            "unknown": "⚪"
        }.get(status, "⚪")
        
        print(f"{status_emoji} Supabase Watchdog: RUNNING (PID: {pid})")
        print(f"   Supabase Status: {status.upper()}")
        if response_time:
            print(f"   Response Time: {response_time:.1f}ms")
        
        # Show recent log
        if LOG_FILE.exists():
            lines = LOG_FILE.read_text().strip().split("\n")[-3:]
            print(f"   Recent log:")
            for line in lines:
                print(f"      {line}")
                
    except (ProcessLookupError, ValueError):
        print("🔴 Supabase Watchdog: STOPPED (stale PID)")
        PID_FILE.unlink()


def show_help():
    """Show help"""
    print(__doc__)
    print("\nCommands:")
    print("   start   - Start watchdog in background")
    print("   stop    - Stop watchdog")
    print("   status  - Check watchdog and Supabase status")
    print("   _run    - Internal: run in foreground")


def main():
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "start":
        start_service()
    elif command == "stop":
        stop_service()
    elif command == "status":
        check_status()
    elif command == "_run":
        asyncio.run(run_watchdog())
    else:
        show_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
