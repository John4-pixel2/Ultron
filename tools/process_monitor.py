#!/usr/bin/env python3
"""
Enhanced Process Monitor with Real-time Status Tracking
Provides visibility into long-running processes and prevents hanging
"""

import asyncio
import json
import logging
import signal
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class ProcessStatus:
    """Track process status in real-time"""

    process_id: str
    name: str
    status: str  # running, completed, failed, hung, timeout
    start_time: datetime
    last_update: datetime
    output_lines: List[str]
    error_lines: List[str]
    progress: float = 0.0
    current_step: str = ""
    timeout_seconds: int = 60


class ProcessMonitor:
    """Monitor and track multiple processes with real-time updates"""

    def __init__(self, log_file: Optional[Path] = None):
        self.processes: Dict[str, ProcessStatus] = {}
        self.log_file = log_file or Path("logs/process_monitor.log")
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self._setup_logging()
        self._running = True

    def _setup_logging(self):
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler(sys.stdout),
            ],
        )
        self.logger = logging.getLogger("ProcessMonitor")

    def create_process(self, name: str, timeout_seconds: int = 60) -> str:
        """Create a new process tracker"""
        process_id = f"{name}_{int(time.time())}"
        status = ProcessStatus(
            process_id=process_id,
            name=name,
            status="starting",
            start_time=datetime.now(),
            last_update=datetime.now(),
            output_lines=[],
            error_lines=[],
            timeout_seconds=timeout_seconds,
        )
        self.processes[process_id] = status
        self.logger.info(f"🆕 Created process tracker: {name} (ID: {process_id})")
        return process_id

    def update_progress(self, process_id: str, progress: float, step: str = ""):
        """Update process progress"""
        if process_id in self.processes:
            self.processes[process_id].progress = progress
            self.processes[process_id].current_step = step
            self.processes[process_id].last_update = datetime.now()

            # Log progress update
            progress_pct = f"{progress:.1%}"
            step_info = f" - {step}" if step else ""
            self.logger.info(
                f"📊 {self.processes[process_id].name}: {progress_pct}{step_info}"
            )

    def add_output(self, process_id: str, line: str):
        """Add output line to process"""
        if process_id in self.processes:
            self.processes[process_id].output_lines.append(line)
            self.processes[process_id].last_update = datetime.now()

            # Log important output
            if any(
                keyword in line.lower()
                for keyword in ["error", "failed", "warning", "completed", "success"]
            ):
                self.logger.info(
                    f"📝 {self.processes[process_id].name}: {line.strip()}"
                )

    def add_error(self, process_id: str, line: str):
        """Add error line to process"""
        if process_id in self.processes:
            self.processes[process_id].error_lines.append(line)
            self.processes[process_id].last_update = datetime.now()
            self.logger.error(f"❌ {self.processes[process_id].name}: {line.strip()}")

    def mark_completed(self, process_id: str, success: bool = True):
        """Mark process as completed"""
        if process_id in self.processes:
            self.processes[process_id].status = "completed" if success else "failed"
            self.processes[process_id].last_update = datetime.now()

            duration = datetime.now() - self.processes[process_id].start_time
            status_icon = "✅" if success else "❌"
            self.logger.info(
                f"{status_icon} {self.processes[process_id].name} completed in {duration.total_seconds():.1f}s"
            )

    def get_status_dashboard(self) -> str:
        """Get real-time status dashboard"""
        dashboard = ["\n" + "=" * 80, "🔍 PROCESS MONITOR DASHBOARD", "=" * 80]

        for process_id, status in self.processes.items():
            duration = datetime.now() - status.start_time
            status_icon = {
                "starting": "🔄",
                "running": "▶️",
                "completed": "✅",
                "failed": "❌",
                "hung": "⏸️",
                "timeout": "⏰",
            }.get(status.status, "❓")

            dashboard.append(f"\n{status_icon} {status.name} ({status.status})")
            dashboard.append(f"   📅 Started: {status.start_time.strftime('%H:%M:%S')}")
            dashboard.append(f"   ⏱️  Duration: {duration.total_seconds():.1f}s")
            dashboard.append(f"   📊 Progress: {status.progress:.1%}")

            if status.current_step:
                dashboard.append(f"   🎯 Current: {status.current_step}")

            # Show recent output
            if status.output_lines:
                recent_output = status.output_lines[-3:]  # Last 3 lines
                dashboard.append("   📝 Recent Output:")
                for line in recent_output:
                    dashboard.append(f"      {line.strip()}")

            # Show errors if any
            if status.error_lines:
                dashboard.append("   ❌ Errors:")
                for line in status.error_lines[-2:]:  # Last 2 errors
                    dashboard.append(f"      {line.strip()}")

        dashboard.append("\n" + "=" * 80)
        return "\n".join(dashboard)

    def check_timeouts(self):
        """Check for timed out processes"""
        current_time = datetime.now()
        for process_id, status in self.processes.items():
            if status.status in ["running", "starting"]:
                duration = (current_time - status.start_time).total_seconds()
                if duration > status.timeout_seconds:
                    status.status = "timeout"
                    self.logger.warning(
                        f"⏰ Process {status.name} timed out after {duration:.1f}s"
                    )

    def save_status_report(self):
        """Save detailed status report to file"""
        report_file = Path("logs/process_status_report.json")
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "processes": {
                pid: asdict(status) for pid, status in self.processes.items()
            },
        }

        # Convert datetime objects to strings for JSON serialization
        for process_data in report_data["processes"].values():
            process_data["start_time"] = process_data["start_time"].isoformat()
            process_data["last_update"] = process_data["last_update"].isoformat()

        with open(report_file, "w") as f:
            json.dump(report_data, f, indent=2)

    def start_monitoring_loop(self):
        """Start background monitoring loop"""

        def monitor_loop():
            while self._running:
                try:
                    self.check_timeouts()
                    self.save_status_report()
                    time.sleep(5)  # Check every 5 seconds
                except Exception as e:
                    self.logger.error(f"Monitor loop error: {e}")

        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
        self.logger.info("🔍 Process monitoring loop started")

    def stop(self):
        """Stop monitoring"""
        self._running = False
        self.logger.info("🛑 Process monitor stopped")


class MonitoredSubprocess:
    """Run subprocess with monitoring"""

    def __init__(self, monitor: ProcessMonitor):
        self.monitor = monitor

    async def run_with_monitoring(
        self, cmd: List[str], name: str, cwd: Optional[Path] = None, timeout: int = 60
    ) -> Dict[str, Any]:
        """Run subprocess with real-time monitoring"""
        process_id = self.monitor.create_process(name, timeout)

        try:
            self.monitor.update_progress(process_id, 0.0, "Starting process")

            # Start subprocess
            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=cwd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            self.monitor.update_progress(
                process_id, 0.1, "Process started, monitoring output"
            )

            # Monitor output in real-time
            output_tasks = [
                self._monitor_output(
                    process_id, process.stdout, self.monitor.add_output
                ),
                self._monitor_output(
                    process_id, process.stderr, self.monitor.add_error
                ),
            ]

            # Wait for process with timeout
            try:
                return_code = await asyncio.wait_for(process.wait(), timeout=timeout)

                # Wait for output monitoring to complete
                await asyncio.gather(*output_tasks)

                success = return_code == 0
                self.monitor.mark_completed(process_id, success)

                return {
                    "success": success,
                    "return_code": return_code,
                    "process_id": process_id,
                    "output_lines": len(
                        self.monitor.processes[process_id].output_lines
                    ),
                    "error_lines": len(self.monitor.processes[process_id].error_lines),
                }

            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                self.monitor.processes[process_id].status = "timeout"
                self.monitor.add_error(
                    process_id, f"Process timed out after {timeout} seconds"
                )
                return {"success": False, "error": "timeout", "process_id": process_id}

        except Exception as e:
            self.monitor.add_error(process_id, f"Failed to start process: {e}")
            self.monitor.mark_completed(process_id, False)
            return {"success": False, "error": str(e), "process_id": process_id}

    async def _monitor_output(self, process_id: str, stream, add_func):
        """Monitor subprocess output stream"""
        if stream is None:
            return

        try:
            async for line in stream:
                if line:
                    # Decode bytes to string
                    line_text = (
                        line.decode("utf-8").strip()
                        if isinstance(line, bytes)
                        else line.strip()
                    )
                    if line_text:
                        add_func(process_id, line_text)
        except Exception as e:
            add_func(process_id, f"Output monitoring error: {e}")


# Global monitor instance
_global_monitor: Optional[ProcessMonitor] = None


def get_monitor() -> ProcessMonitor:
    """Get global monitor instance"""
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = ProcessMonitor()
        _global_monitor.start_monitoring_loop()
    return _global_monitor


def show_dashboard():
    """Show current status dashboard"""
    monitor = get_monitor()
    print(monitor.get_status_dashboard())


if __name__ == "__main__":
    # Example usage
    async def test_monitor():
        monitor = get_monitor()

        # Show dashboard
        print(monitor.get_status_dashboard())

        # Test running a command
        subprocess_runner = MonitoredSubprocess(monitor)
        result = await subprocess_runner.run_with_monitoring(
            [
                "python3",
                "-c",
                "import time; print('Starting work...'); time.sleep(2); print('Work done!')",
            ],
            "Test Process",
            timeout=10,
        )

        print(f"\nResult: {result}")
        print(monitor.get_status_dashboard())

    asyncio.run(test_monitor())
