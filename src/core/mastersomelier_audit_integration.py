#!/usr/bin/env python3
"""
🎯 Mastersomelier Audit Integration
Integriert das System Audit Orchestrator mit Mastersomelier
"""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from .system_audit_orchestrator import SystemAuditOrchestrator


class MastersomelierAuditIntegration:
    """
    🎯 Mastersomelier Audit Integration
    
    Verbindet Mastersomelier mit dem System Audit Orchestrator:
    - Automatische Sammlung von Mastersomelier-Aktivitäten
    - Audit von Agent-Entscheidungen und -Ergebnissen
    - Tracking von System-Zuständen und Performance
    """
    
    def __init__(self, audit_orchestrator: SystemAuditOrchestrator = None):
        self.audit_orchestrator = audit_orchestrator or SystemAuditOrchestrator()
        self.mastersomelier_config = self._load_mastersomelier_config()
        self.audit_history = []
        
    def _load_mastersomelier_config(self) -> Dict[str, Any]:
        """Lädt Mastersomelier Konfiguration"""
        config_files = [
            "config/agents.json",
            "config/agent_model_mapping.json",
            "config/agent_skills.json"
        ]
        
        config = {}
        for config_file in config_files:
            config_path = Path(config_file)
            if config_path.exists():
                try:
                    with open(config_path, 'r') as f:
                        config[config_file] = json.load(f)
                except Exception as e:
                    print(f"⚠️  Konnte {config_file} nicht laden: {e}")
        
        return config
    
    async def audit_mastersomelier_state(self) -> Dict[str, Any]:
        """Auditiert aktuellen Mastersomelier-Zustand"""
        print("🔍 Auditing Mastersomelier State...")
        
        # Audit Swarm Agents
        await self._audit_swarm_agents()
        
        # Audit System Performance
        await self._audit_system_performance()
        
        # Audit FREELLMAPI Integration
        await self._audit_freellmapi_integration()
        
        # Audit Bayesian Models
        await self._audit_bayesian_models()
        
        # Generate Report
        report = self.audit_orchestrator.generate_audit_report()
        
        return report
    
    async def _audit_swarm_agents(self):
        """Auditiert Swarm Agents"""
        print("📋 Auditing Swarm Agents...")
        
        swarm_dir = Path("swarm/agents")
        if swarm_dir.exists():
            agent_files = list(swarm_dir.glob("*.py"))
            
            self.audit_orchestrator.add_system(
                name="Swarm Agents",
                system_info={
                    "type": "agent_system",
                    "total_agents": len(agent_files),
                    "agent_files": [f.name for f in agent_files],
                    "status": "active"
                },
                description="Swarm Agent System für Mastersomelier",
                status="active",
                metadata={"directory": str(swarm_dir), "last_audit": datetime.now().isoformat()}
            )
            
            # Individuelle Agents auditieren
            for agent_file in agent_files:
                agent_name = agent_file.stem
                self.audit_orchestrator.add_path(
                    name=f"Agent: {agent_name}",
                    path=str(agent_file),
                    description=f"Swarm Agent: {agent_name}",
                    status="active",
                    metadata={"type": "agent", "language": "python"}
                )
    
    async def _audit_system_performance(self):
        """Auditiert System Performance"""
        print("⚡ Auditing System Performance...")
        
        # Performance Metriken sammeln
        performance_data = {
            "cpu_usage": self._get_cpu_usage(),
            "memory_usage": self._get_memory_usage(),
            "disk_usage": self._get_disk_usage(),
            "network_status": self._get_network_status()
        }
        
        self.audit_orchestrator.add_insight(
            name="System Performance",
            insight=json.dumps(performance_data),
            description="Aktuelle System Performance Metriken",
            status="active",
            metadata={"timestamp": datetime.now().isoformat()}
        )
    
    async def _audit_freellmapi_integration(self):
        """Auditiert FREELLMAPI Integration"""
        print("🤖 Auditing FREELLMAPI Integration...")
        
        # FREELLMAPI Status prüfen
        freellmapi_status = await self._check_freellmapi_status()
        
        self.audit_orchestrator.add_insight(
            name="FREELLMAPI Status",
            insight=json.dumps(freellmapi_status),
            description="Aktueller Status der FREELLMAPI Integration",
            status="active" if freellmapi_status.get("available") else "broken",
            metadata={"checked_at": datetime.now().isoformat()}
        )
    
    async def _audit_bayesian_models(self):
        """Auditiert Bayesian Models"""
        print("🎯 Auditing Bayesian Models...")
        
        bayesian_dir = Path(".bayesian_models")
        if bayesian_dir.exists():
            model_files = list(bayesian_dir.glob("*.json"))
            
            self.audit_orchestrator.add_system(
                name="Bayesian Models",
                system_info={
                    "type": "ml_models",
                    "total_models": len(model_files),
                    "model_files": [f.name for f in model_files],
                    "status": "active"
                },
                description="Bayesian Modelle für Confidence Calibration",
                status="active",
                metadata={"directory": str(bayesian_dir), "last_audit": datetime.now().isoformat()}
            )
            
            # Individuelle Modelle auditieren
            for model_file in model_files:
                try:
                    with open(model_file, 'r') as f:
                        model_data = json.load(f)
                    
                    self.audit_orchestrator.add_insight(
                        name=f"Bayesian Model: {model_file.stem}",
                        insight=json.dumps(model_data),
                        description=f"Bayesian Model: {model_file.stem}",
                        status="active",
                        metadata={"file": str(model_file), "evidence_count": model_data.get("evidence_count", 0)}
                    )
                except Exception as e:
                    print(f"⚠️  Konnte {model_file} nicht lesen: {e}")
    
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
    
    async def _check_freellmapi_status(self) -> Dict[str, Any]:
        """Prüft FREELLMAPI Status"""
        try:
            import requests
            response = requests.get("http://localhost:3001/v1/models", timeout=5)
            
            if response.status_code == 200:
                models_data = response.json()
                return {
                    "available": True,
                    "status": "operational",
                    "models": [model.get("id") for model in models_data.get("data", [])],
                    "total_models": len(models_data.get("data", []))
                }
            else:
                return {
                    "available": False,
                    "status": f"error_{response.status_code}",
                    "error": response.text
                }
        except Exception as e:
            return {
                "available": False,
                "status": "unreachable",
                "error": str(e)
            }
    
    async def track_agent_decision(
        self,
        agent_name: str,
        decision_type: str,
        decision_data: Dict[str, Any],
        outcome: str
    ):
        """Trackt Agent-Entscheidung für Audit"""
        decision_id = self.audit_orchestrator._generate_entry_id("agent_decisions", agent_name)
        
        self.audit_orchestrator.add_insight(
            name=f"Agent Decision: {agent_name}",
            insight=json.dumps({
                "decision_type": decision_type,
                "decision_data": decision_data,
                "outcome": outcome,
                "timestamp": datetime.now().isoformat()
            }),
            description=f"Entscheidung von Agent {agent_name}",
            status="active",
            metadata={
                "agent": agent_name,
                "decision_type": decision_type,
                "outcome": outcome
            }
        )
    
    async def track_system_event(
        self,
        event_type: str,
        event_data: Dict[str, Any],
        severity: str = "info"
    ):
        """Trackt System-Event für Audit"""
        self.audit_orchestrator.add_insight(
            name=f"System Event: {event_type}",
            insight=json.dumps(event_data),
            description=f"System Event: {event_type}",
            status="active",
            metadata={
                "event_type": event_type,
                "severity": severity,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    def get_mastersomelier_audit_summary(self) -> Dict[str, Any]:
        """Gibt Mastersomelier Audit-Zusammenfassung zurück"""
        report = self.audit_orchestrator.generate_audit_report()
        
        # Mastersomelier-spezifische Zusammenfassung
        mastersomelier_summary = {
            "timestamp": datetime.now().isoformat(),
            "total_entries": report["summary"]["total_entries"],
            "health_status": report["summary"]["health_status"],
            "mastersomelier_components": {
                "swarm_agents": len(self.audit_orchestrator.get_entries_by_category("systems")),
                "agent_paths": len(self.audit_orchestrator.get_entries_by_category("paths")),
                "decisions_tracked": len([e for e in self.audit_orchestrator.get_entries_by_category("insights").values() if "decision" in e["name"].lower()]),
                "system_events": len([e for e in self.audit_orchestrator.get_entries_by_category("insights").values() if "event" in e["name"].lower()])
            },
            "integration_status": {
                "freellmapi": self._get_freellmapi_audit_status(),
                "bayesian_models": self._get_bayesian_audit_status(),
                "dashboard": self._get_dashboard_audit_status()
            }
        }
        
        return mastersomelier_summary
    
    def _get_freellmapi_audit_status(self) -> str:
        """Gibt FREELLMAPI Audit-Status zurück"""
        freellmapi_entries = self.audit_orchestrator.search_entries("FREELLMAPI")
        if freellmapi_entries:
            latest_entry = max(freellmapi_entries, key=lambda x: x["updated_at"])
            return latest_entry.get("status", "unknown")
        return "not_audited"
    
    def _get_bayesian_audit_status(self) -> str:
        """Gibt Bayesian Audit-Status zurück"""
        bayesian_entries = self.audit_orchestrator.search_entries("Bayesian")
        if bayesian_entries:
            return "audited"
        return "not_audited"
    
    def _get_dashboard_audit_status(self) -> str:
        """Gibt Dashboard Audit-Status zurück"""
        dashboard_entries = self.audit_orchestrator.search_entries("Dashboard")
        if dashboard_entries:
            return "audited"
        return "not_audited"


# ─── Demo & Testing ─────────────────────────────────────────────────

async def demo_mastersomelier_audit():
    """
    Demo der Mastersomelier Audit Integration
    """
    print("🎯 Mastersomelier Audit Integration Demo")
    print("=" * 60)
    
    integration = MastersomelierAuditIntegration()
    
    # Audit durchführen
    report = await integration.audit_mastersomelier_state()
    
    print(f"\n📊 Mastersomelier Audit Report:")
    print(f"   Gesamteinträge: {report['summary']['total_entries']}")
    print(f"   Health Status: {report['summary']['health_status']}")
    print(f"   Verifizierungsrate: {report['summary']['verification_rate']:.1f}%")
    
    # Mastersomelier-spezifische Zusammenfassung
    summary = integration.get_mastersomelier_audit_summary()
    print(f"\n🎯 Mastersomelier Komponenten:")
    print(f"   Swarm Agents: {summary['mastersomelier_components']['swarm_agents']}")
    print(f"   Agent Paths: {summary['mastersomelier_components']['agent_paths']}")
    print(f"   Decisions Tracked: {summary['mastersomelier_components']['decisions_tracked']}")
    print(f"   System Events: {summary['mastersomelier_components']['system_events']}")
    
    print(f"\n🔗 Integration Status:")
    print(f"   FREELLMAPI: {summary['integration_status']['freellmapi']}")
    print(f"   Bayesian Models: {summary['integration_status']['bayesian_models']}")
    print(f"   Dashboard: {summary['integration_status']['dashboard']}")
    
    # Simuliere Agent-Entscheidung
    await integration.track_agent_decision(
        agent_name="TriageAgent",
        decision_type="refactoring_plan",
        decision_data={"complexity": 23, "threshold": 20},
        outcome="success"
    )
    
    # Simuliere System-Event
    await integration.track_system_event(
        event_type="performance_alert",
        event_data={"metric": "cpu_usage", "value": 85.5, "threshold": 80},
        severity="warning"
    )
    
    print(f"\n✅ Demo abgeschlossen!")
    
    return integration


if __name__ == "__main__":
    asyncio.run(demo_mastersomelier_audit())
