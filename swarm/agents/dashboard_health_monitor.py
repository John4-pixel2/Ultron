#!/usr/bin/env python3
"""
🏥 Dashboard Health Monitor
Health Checks, Auto-Restart, Learning Agent Integration
"""

import asyncio
import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import aiohttp


@dataclass
class DashboardConfig:
    """Konfiguration für ein Dashboard"""
    name: str
    file: str
    port: int
    health_endpoint: str = "/_stcore/health"  # Streamlit default
    required: bool = True


@dataclass
class HealthStatus:
    """Health Status eines Dashboards"""
    name: str
    port: int
    is_running: bool
    response_time_ms: float
    last_check: str
    restart_count: int
    error_message: Optional[str] = None


class DashboardHealthMonitor:
    """
    🏥 Überwacht alle Dashboards
    - Health Checks alle 30 Sekunden
    - Auto-Restart bei Ausfall
    - Learning Agent Integration
    """
    
    # Dashboard Registrierung - Single Source of Truth
    DASHBOARDS = [
        DashboardConfig("🧪 Research Lab", "research_lab/dashboard.py", 8501),
        DashboardConfig("🤖 AI Production", "pages/ai_production_dashboard.py", 8502),
        DashboardConfig("🍷 Master Sommelier", "pages/master_somalier_dashboard_fixed.py", 8503),
        DashboardConfig("🌐 Navigation Hub", "pages/navigation_hub.py", 8504),
    ]
    
    def __init__(self, knowledge_base_path: Path = None, logs_path: Path = None, manifests_path: Path = None):
        self.knowledge_base_path = knowledge_base_path or Path(".knowledge/dashboard_health.json")
        self.logs_path = logs_path or Path("logs/dashboard_startup")
        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.manifests_path = manifests_path or Path("swarm/manifests")
        self.processes: Dict[str, subprocess.Popen] = {}
        self.health_history: List[HealthStatus] = []
        self.restart_counts: Dict[str, int] = {}
        self.latest_status: Dict[str, HealthStatus] = {}
        self.running = False
        self.validation_results: Dict[str, List[str]] = {}  # Manifest-Validierungsergebnisse
        
    async def start_monitoring(self):
        """Startet alle Dashboards und Health Checks"""
        print("🏥 Dashboard Health Monitor starting...")
        self.running = True
        
        # 0. Manifest-Validierung vor dem Start
        print("\n📋 Validating Dashboard Manifests...")
        all_valid = await self._validate_all_manifests()
        if not all_valid:
            print("\n❌ Some dashboards failed validation. Starting anyway but errors will be logged.")
        print()
        
        # 1. Alle Dashboards starten
        for config in self.DASHBOARDS:
            await self._start_dashboard(config)
        
        print(f"✅ Started {len(self.DASHBOARDS)} dashboards")
        print("\n📊 Dashboard URLs:")
        for config in self.DASHBOARDS:
            print(f"   {config.name}: http://localhost:{config.port}")
        
        # 2. Health Check Loop
        print("\n🔍 Starting health checks (every 30s)...")
        while self.running:
            await self._health_check_cycle()
            await asyncio.sleep(10)  # Alle 10 Sekunden für schnelleres Feedback
    
    async def _start_dashboard(self, config: DashboardConfig):
        """Startet ein einzelnes Dashboard mit Logging"""
        print(f"  🚀 Starting {config.name} on port {config.port}...")
        
        # Log-Datei erstellen
        safe_name = config.name.replace('🧪', '').replace('🤖', '').replace('🍷', '').replace('🌐', '').strip().replace(' ', '_')
        log_file = self.logs_path / f"{safe_name}_{config.port}.log"
        
        cmd = [
            "python3", "-m", "streamlit", "run", config.file,
            "--server.port", str(config.port),
            "--server.address", "0.0.0.0",
            "--server.headless", "true",
            "--browser.serverAddress", "localhost",
            "--server.runOnSave", "false"
        ]
        
        # Working Directory: Project Root (wo die Dashboard-Files liegen)
        project_root = Path(__file__).parent.parent.parent
        
        try:
            # Log-Datei öffnen
            with open(log_file, "w") as log_f:
                log_f.write(f"[{datetime.now().isoformat()}] Starting {config.name}\n")
                log_f.write(f"Command: {' '.join(cmd)}\n")
                log_f.write(f"Working dir: {project_root}\n")
                log_f.write(f"File exists: {(project_root / config.file).exists()}\n")
                log_f.write("-" * 50 + "\n")
            
            # Prozess mit stdout/stderr in Log-Datei starten
            with open(log_file, "a") as log_f:
                proc = subprocess.Popen(
                    cmd,
                    stdout=log_f,
                    stderr=subprocess.STDOUT,
                    cwd=project_root,  # WICHTIG: Root-Verzeichnis
                    text=True
                )
            
            self.processes[config.name] = proc
            self.restart_counts[config.name] = self.restart_counts.get(config.name, 0)
            
            print(f"     📄 Log: {log_file}")
            print(f"     🔄 PID: {proc.pid}")
            
            # Warte auf Startup mit Retry-Backoff
            for attempt, delay in enumerate([2, 3, 5], 1):
                await asyncio.sleep(delay)
                
                # Prüfe ob Prozess noch läuft
                if proc.poll() is not None:
                    # Prozess crasht - zeige letzte Log-Zeilen
                    print(f"     ❌ Process exited with code {proc.poll()}")
                    last_logs = self._get_last_log_lines(log_file, 10)
                    print(f"     📋 Last log lines:")
                    for line in last_logs:
                        print(f"        {line}")
                    return
                
                # Versuche Health Check
                status = await self._quick_health_check(config.port)
                if status:
                    print(f"     ✅ Dashboard responding after {sum([2,3,5][:attempt])}s")
                    return
            
            print(f"     ⚠️  Dashboard started but not responding yet...")
                
        except Exception as e:
            print(f"  ❌ Failed to start {config.name}: {e}")
    
    def _get_last_log_lines(self, log_file: Path, n: int = 10) -> List[str]:
        """Holt die letzten n Zeilen aus Log-Datei"""
        try:
            with open(log_file, "r") as f:
                lines = f.readlines()
                return [line.strip() for line in lines[-n:] if line.strip()]
        except:
            return ["(Could not read log file)"]
    
    async def _quick_health_check(self, port: int) -> bool:
        """Schneller Health Check für Startup"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"http://127.0.0.1:{port}/_stcore/health",
                    timeout=aiohttp.ClientTimeout(total=2)
                ) as response:
                    return response.status == 200
        except:
            return False
    
    async def _validate_all_manifests(self) -> bool:
        """Validiert alle Dashboard-Manifests vor dem Start"""
        import yaml
        import socket
        
        all_valid = True
        project_root = Path(__file__).parent.parent.parent
        
        for config in self.DASHBOARDS:
            # Manifest-Datei finden
            safe_name = config.name.replace('🧪', '').replace('🤖', '').replace('🍷', '').replace('🌐', '').strip().replace(' ', '_').lower()
            manifest_file = self.manifests_path / f"{safe_name}.yaml"
            
            if not manifest_file.exists():
                print(f"   ⚠️  {config.name}: No manifest found")
                self.validation_results[config.name] = ["No manifest file"]
                continue
            
            # Manifest laden und validieren
            try:
                with open(manifest_file) as f:
                    manifest = yaml.safe_load(f)
                
                errors = []
                
                # 1. Entry Point existiert?
                entry_path = project_root / manifest.get('entry_point', config.file)
                if not entry_path.exists():
                    errors.append(f"❌ Entry point not found: {manifest.get('entry_point', config.file)}")
                else:
                    print(f"   ✅ {config.name}: Entry point exists")
                
                # 2. Port verfügbar?
                port = manifest.get('port', config.port)
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(1)
                    if s.connect_ex(('localhost', port)) == 0:
                        errors.append(f"⚠️  Port {port} already in use")
                
                # 3. Dependencies check (simplified)
                deps = manifest.get('dependencies', [])
                for dep in deps:
                    pkg_name = dep.split('>=')[0].split('==')[0].split('<')[0]
                    try:
                        __import__(pkg_name)
                    except ImportError:
                        errors.append(f"❌ Missing dependency: {pkg_name}")
                
                if errors:
                    print(f"   ❌ {config.name}:")
                    for error in errors:
                        print(f"      {error}")
                    self.validation_results[config.name] = errors
                    all_valid = False
                else:
                    print(f"   ✅ {config.name}: Valid")
                    self.validation_results[config.name] = []
                    
            except Exception as e:
                print(f"   ❌ {config.name}: Manifest error: {e}")
                self.validation_results[config.name] = [f"Manifest error: {e}"]
                all_valid = False
        
        return all_valid
    
    def _get_manifest_for_dashboard(self, config: DashboardConfig) -> Optional[dict]:
        """Lädt Manifest für ein Dashboard"""
        import yaml
        
        safe_name = config.name.replace('🧪', '').replace('🤖', '').replace('🍷', '').replace('🌐', '').strip().replace(' ', '_').lower()
        manifest_file = self.manifests_path / f"{safe_name}.yaml"
        
        if not manifest_file.exists():
            return None
        
        try:
            with open(manifest_file) as f:
                return yaml.safe_load(f)
        except:
            return None
    
    async def _health_check_cycle(self):
        """Führt Health Checks für alle Dashboards durch"""
        timestamp = datetime.now().isoformat()
        
        for config in self.DASHBOARDS:
            status = await self._check_health(config)
            self.health_history.append(status)
            self.latest_status[config.name] = status  # Track latest status
            
            # Speichern
            self._save_health_data()
            
            # Auto-Restart bei Ausfall
            if not status.is_running and config.required:
                await self._handle_failure(config, status)
    
    async def _check_health(self, config: DashboardConfig) -> HealthStatus:
        """Prüft Health eines Dashboards (mehrere Versuche)"""
        start_time = time.time()
        
        # Versuche mehrere Endpoints (IPv4 + IPv6)
        endpoints = [
            f"http://127.0.0.1:{config.port}{config.health_endpoint}",
            f"http://localhost:{config.port}{config.health_endpoint}",
            f"http://0.0.0.0:{config.port}{config.health_endpoint}",
        ]
        
        for endpoint in endpoints:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        endpoint,
                        timeout=aiohttp.ClientTimeout(total=5)
                    ) as response:
                        if response.status == 200:
                            response_time = (time.time() - start_time) * 1000
                            return HealthStatus(
                                name=config.name,
                                port=config.port,
                                is_running=True,
                                response_time_ms=round(response_time, 2),
                                last_check=datetime.now().isoformat(),
                                restart_count=self.restart_counts.get(config.name, 0),
                                error_message=None
                            )
            except Exception:
                continue
        
        # Keiner der Endpoints hat funktioniert
        return HealthStatus(
            name=config.name,
            port=config.port,
            is_running=False,
            response_time_ms=0,
            last_check=datetime.now().isoformat(),
            restart_count=self.restart_counts.get(config.name, 0),
            error_message="Connection refused (all endpoints failed)"
        )
    
    async def _handle_failure(self, config: DashboardConfig, status: HealthStatus):
        """Handhabt Dashboard-Ausfall mit Auto-Restart und Diagnose"""
        print(f"\n⚠️  {config.name} is DOWN!")
        print(f"   Error: {status.error_message}")
        
        # Diagnose
        diagnosis = await self._diagnose_failure(config)
        if diagnosis:
            print(f"   🔍 {diagnosis}")
        
        # Prozess beenden falls noch läuft
        proc = self.processes.get(config.name)
        if proc and proc.poll() is None:
            proc.terminate()
            await asyncio.sleep(1)
        
        # Restart
        self.restart_counts[config.name] = self.restart_counts.get(config.name, 0) + 1
        restart_num = self.restart_counts[config.name]
        
        print(f"   🔄 Auto-Restart attempt #{restart_num}...")
        
        if restart_num > 5:
            print(f"   ❌ Too many restarts ({restart_num}). Giving up.")
            print(f"   📄 Check logs: {self.logs_path}")
            await self._log_learning_event("dashboard_gave_up", {
                "dashboard": config.name,
                "restart_count": restart_num,
                "diagnosis": diagnosis,
                "timestamp": datetime.now().isoformat()
            })
            return
        
        await self._start_dashboard(config)
        
        # Learning: Speichere für spätere Analyse
        await self._log_learning_event("dashboard_restart", {
            "dashboard": config.name,
            "restart_count": restart_num,
            "diagnosis": diagnosis,
            "timestamp": datetime.now().isoformat()
        })
    
    async def _diagnose_failure(self, config: DashboardConfig) -> str:
        """Diagnostiziert warum Connection refused"""
        import socket
        
        diagnoses = []
        
        # 1. Prüfe ob Port offen ist
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex(('127.0.0.1', config.port))
                if result != 0:
                    diagnoses.append(f"Port {config.port} not listening")
        except Exception as e:
            diagnoses.append(f"Socket check failed: {e}")
        
        # 2. Prüfe ob Prozess existiert
        proc = self.processes.get(config.name)
        if proc:
            if proc.poll() is None:
                diagnoses.append(f"Process running (PID {proc.pid}) but not listening")
                
                # Prüfe ob Streamlit im Log Fehler hat
                log_file = self.logs_path / f"{config.name.replace('🧪', '').replace('🤖', '').replace('🍷', '').replace('🌐', '').strip().replace(' ', '_')}_{config.port}.log"
                if log_file.exists():
                    last_logs = self._get_last_log_lines(log_file, 5)
                    for line in last_logs:
                        if any(err in line.lower() for err in ['error', 'exception', 'traceback', 'moduleNotFoundError', 'importerror']):
                            diagnoses.append(f"Error in log: {line[:100]}")
                            break
            else:
                diagnoses.append(f"Process crashed with exit code {proc.poll()}")
        else:
            diagnoses.append("No process found")
        
        return " | ".join(diagnoses) if diagnoses else "Unknown issue"
    
    def _save_health_data(self):
        """Speichert Health History zu Knowledge Base"""
        data = {
            "last_update": datetime.now().isoformat(),
            "dashboards": [
                {
                    "name": config.name,
                    "port": config.port,
                    "is_running": self.latest_status.get(config.name, HealthStatus(
                        name=config.name, port=config.port, is_running=False,
                        response_time_ms=0, last_check="", restart_count=0
                    )).is_running,
                    "response_time_ms": self.latest_status.get(config.name, HealthStatus(
                        name=config.name, port=config.port, is_running=False,
                        response_time_ms=0, last_check="", restart_count=0
                    )).response_time_ms,
                    "restart_count": self.restart_counts.get(config.name, 0)
                }
                for config in self.DASHBOARDS
            ],
            "health_history": [
                asdict(h) for h in self.health_history[-100:]  # Keep last 100
            ]
        }
        
        self.knowledge_base_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.knowledge_base_path, "w") as f:
            json.dump(data, f, indent=2)
    
    async def _log_learning_event(self, event_type: str, data: dict):
        """Integration mit Learning Agent Knowledge Base"""
        learning_path = Path(".knowledge/learning_agent_events.json")
        
        events = []
        if learning_path.exists():
            with open(learning_path) as f:
                events = json.load(f)
        
        events.append({
            "type": event_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        })
        
        learning_path.parent.mkdir(parents=True, exist_ok=True)
        with open(learning_path, "w") as f:
            json.dump(events, f, indent=2)
    
    def stop(self):
        """Stoppt alle Dashboards"""
        print("\n🛑 Stopping all dashboards...")
        self.running = False
        
        for name, proc in self.processes.items():
            if proc.poll() is None:
                proc.terminate()
                print(f"   ✓ {name} stopped")


# ═══════════════════════════════════════════════════════════
# Learning Agent Knowledge Base Integration
# ═══════════════════════════════════════════════════════════

class LearningAgentKnowledgeBase:
    """
    🧠 Speichert Learning Agent Ergebnisse
    Für spätere Analyse und Pattern-Erkennung
    """
    
    def __init__(self, base_path: Path = None):
        self.base_path = base_path or Path(".knowledge/learning")
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def save_project_result(self, project_id: str, result: dict):
        """Speichert ein Learning Agent Projekt-Ergebnis"""
        filepath = self.base_path / f"project_{project_id}.json"
        
        with open(filepath, "w") as f:
            json.dump(result, f, indent=2)
        
        print(f"💾 Learning result saved: {filepath}")
    
    def get_patterns(self) -> List[dict]:
        """Extrahiert wiederkehrende Patterns aus allen Projekten"""
        patterns = []
        
        for filepath in self.base_path.glob("project_*.json"):
            with open(filepath) as f:
                data = json.load(f)
                patterns.extend(data.get("patterns", []))
        
        return patterns
    
    def get_success_rate(self) -> float:
        """Berechnet Erfolgsrate aller Projekte"""
        total = 0
        success = 0
        
        for filepath in self.base_path.glob("project_*.json"):
            with open(filepath) as f:
                data = json.load(f)
                total += 1
                if data.get("status") == "completed":
                    success += 1
        
        return success / total if total > 0 else 0.0


# ═══════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════

async def main():
    """Startet Health Monitor"""
    monitor = DashboardHealthMonitor()
    
    try:
        await monitor.start_monitoring()
    except KeyboardInterrupt:
        monitor.stop()
        print("\n👋 Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())
