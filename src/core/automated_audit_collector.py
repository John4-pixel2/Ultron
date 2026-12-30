#!/usr/bin/env python3
"""
🎯 Automated Audit Collector
Automatische Audit-Sammlung auf Schedule oder Event-basiert
"""

import asyncio
try:
    import schedule
    SCHEDULE_AVAILABLE = True
except ImportError:
    SCHEDULE_AVAILABLE = False
    print("⚠️  'schedule' module not available - scheduler functionality will be limited")
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import json

from .system_audit_orchestrator import SystemAuditOrchestrator
from .mastersomelier_audit_integration import MastersomelierAuditIntegration


class AutomatedAuditCollector:
    """
    🎯 Automated Audit Collector
    
    Führt automatische Audits auf Schedule oder Event-basiert durch:
    - Regelmäßige System-Checks
    - Performance-Monitoring
    - Dependency-Updates
    - Health-Checks
    """
    
    def __init__(self, audit_orchestrator: SystemAuditOrchestrator = None):
        self.audit_orchestrator = audit_orchestrator or SystemAuditOrchestrator()
        self.mastersomelier_integration = MastersomelierAuditIntegration(self.audit_orchestrator)
        self.audit_schedule = {
            "hourly": [],
            "daily": [],
            "weekly": []
        }
        self.is_running = False
        
    def schedule_hourly_audit(self, audit_function):
        """Plant stündlichen Audit"""
        if not SCHEDULE_AVAILABLE:
            print("⚠️  Scheduler not available - hourly audit not scheduled")
            return
        self.audit_schedule["hourly"].append(audit_function)
        schedule.every().hour.do(audit_function)
        
    def schedule_daily_audit(self, audit_function, time_str="02:00"):
        """Plant täglichen Audit"""
        if not SCHEDULE_AVAILABLE:
            print("⚠️  Scheduler not available - daily audit not scheduled")
            return
        self.audit_schedule["daily"].append(audit_function)
        schedule.every().day.at(time_str).do(audit_function)
        
    def schedule_weekly_audit(self, audit_function, day="monday", time_str="03:00"):
        """Plant wöchentlichen Audit"""
        if not SCHEDULE_AVAILABLE:
            print("⚠️  Scheduler not available - weekly audit not scheduled")
            return
        self.audit_schedule["weekly"].append(audit_function)
        getattr(schedule.every(), day.lower()).at(time_str).do(audit_function)
    
    async def run_full_audit(self):
        """Führt vollständigen Audit durch"""
        print(f"🎯 Running Full Audit at {datetime.now().isoformat()}")
        
        # Mastersomelier Audit
        await self.mastersomelier_integration.audit_mastersomelier_state()
        
        # System Performance Audit
        await self._audit_system_performance()
        
        # Dependency Audit
        await self._audit_dependencies()
        
        # Generate Report
        report = self.audit_orchestrator.generate_audit_report()
        
        # Save Report
        self._save_audit_report(report)
        
        print(f"✅ Full Audit completed: {report['summary']['total_entries']} entries")
        
    async def _audit_system_performance(self):
        """Auditiert System Performance"""
        print("⚡ Auditing System Performance...")
        
        performance_data = {
            "cpu_usage": self._get_cpu_usage(),
            "memory_usage": self._get_memory_usage(),
            "disk_usage": self._get_disk_usage(),
            "network_status": self._get_network_status()
        }
        
        self.audit_orchestrator.add_insight(
            name="Automated Performance Check",
            insight=json.dumps(performance_data),
            description="Automatischer Performance-Check",
            status="active",
            metadata={"timestamp": datetime.now().isoformat(), "type": "automated"}
        )
    
    async def _audit_dependencies(self):
        """Auditiert Dependencies"""
        print("📦 Auditing Dependencies...")
        
        # Check Python dependencies
        requirements_file = Path("requirements.txt")
        if requirements_file.exists():
            with open(requirements_file) as f:
                requirements = f.read()
            
            self.audit_orchestrator.add_insight(
                name="Python Dependencies",
                insight=requirements,
                description="Aktuelle Python Dependencies",
                status="active",
                metadata={"file": str(requirements_file), "type": "dependencies"}
            )
    
    def _get_cpu_usage(self) -> float:
        """Gibt CPU-Nutzung zurück"""
        try:
            import psutil
            return psutil.cpu_percent(interval=1)
        except ImportError:
            return 0.0
    
    def _get_memory_usage(self) -> Dict[str, float]:
        """Gibt Speichernutzung zurück"""
        try:
            import psutil
            mem = psutil.virtual_memory()
            return {
                "total": mem.total,
                "available": mem.available,
                "percent": mem.percent
            }
        except ImportError:
            return {"total": 0, "available": 0, "percent": 0}
    
    def _get_disk_usage(self) -> Dict[str, float]:
        """Gibt Festplattennutzung zurück"""
        try:
            import psutil
            disk = psutil.disk_usage('/')
            return {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": disk.percent
            }
        except ImportError:
            return {"total": 0, "used": 0, "free": 0, "percent": 0}
    
    def _get_network_status(self) -> str:
        """Gibt Netzwerkstatus zurück"""
        try:
            import socket
            socket.create_connection(("localhost", 3001), timeout=1)
            return "connected"
        except:
            return "disconnected"
    
    def _save_audit_report(self, report: Dict[str, Any]):
        """Speichert Audit-Bericht"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = Path(f".audit_reports/audit_report_{timestamp}.json")
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📄 Audit report saved: {report_file}")
    
    def start_scheduler(self):
        """Startet den Scheduler"""
        if not SCHEDULE_AVAILABLE:
            print("⚠️  Scheduler not available - cannot start automated scheduling")
            print("💡 Install with: pip install schedule")
            return False
        
        print("🚀 Starting Automated Audit Collector...")
        
        # Schedule Audits
        self.schedule_hourly_audit(lambda: asyncio.run(self._audit_system_performance()))
        self.schedule_daily_audit(lambda: asyncio.run(self.run_full_audit()), "02:00")
        
        self.is_running = True
        
        # Run scheduler
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)
        
        return True
    
    def stop_scheduler(self):
        """Stoppt den Scheduler"""
        self.is_running = False
        if SCHEDULE_AVAILABLE:
            schedule.clear()
        print("⏹️  Automated Audit Collector stopped")


# ─── Demo & Testing ─────────────────────────────────────────────────

async def demo_automated_collector():
    """
    Demo des Automated Audit Collector
    """
    print("🎯 Automated Audit Collector Demo")
    print("=" * 60)
    
    collector = AutomatedAuditCollector()
    
    # Führe sofortigen Audit durch
    await collector.run_full_audit()
    
    print("\n✅ Demo abgeschlossen!")
    print("💡 Für kontinuierliche Operationen: collector.start_scheduler()")


if __name__ == "__main__":
    asyncio.run(demo_automated_collector())
