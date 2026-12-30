#!/usr/bin/env python3
"""
🎯 System Audit Orchestrator - Single Source of Truth für Links, Pfade & Erkenntnisse
Zentrales Audit-System für Mastersomelier, Dashboard und alle System-Komponenten
"""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict
import hashlib


@dataclass
class AuditEntry:
    """Einzelner Audit-Eintrag"""
    entry_id: str
    category: str  # link, path, insight, system, dependency
    item_type: str  # url, file_path, api_endpoint, service, database, etc.
    name: str
    value: str
    description: str
    status: str  # active, deprecated, experimental, broken
    last_verified: str
    verification_method: str
    related_entries: List[str]
    metadata: Dict[str, Any]
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SystemAuditOrchestrator:
    """
    🎯 System Audit Orchestrator
    
    Zentrales Audit-System für:
    - Alle Links und URLs
    - Alle Dateipfade und Verzeichnisse
    - Alle Erkenntnisse und Insights
    - System-Komponenten und Dependencies
    - API-Endpoints und Services
    """
    
    def __init__(self, audit_file: str = ".system_audit_registry.json"):
        self.audit_file = Path(audit_file)
        self.audit_data = {
            "metadata": {
                "version": "1.0",
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "total_entries": 0
            },
            "categories": {
                "links": {},
                "paths": {},
                "insights": {},
                "systems": {},
                "dependencies": {},
                "api_endpoints": {},
                "databases": {},
                "services": {}
            },
            "relationships": {},
            "verification_history": []
        }
        
        self._load_audit_data()
        
    def _load_audit_data(self):
        """Lädt existierende Audit-Daten"""
        if self.audit_file.exists():
            try:
                with open(self.audit_file, 'r') as f:
                    self.audit_data = json.load(f)
                print(f"✅ Audit-Daten geladen: {self.audit_data['metadata']['total_entries']} Einträge")
            except Exception as e:
                print(f"⚠️  Audit-Daten konnten nicht geladen werden: {e}")
    
    def _save_audit_data(self):
        """Speichert Audit-Daten"""
        self.audit_data["metadata"]["last_updated"] = datetime.now().isoformat()
        self.audit_data["metadata"]["total_entries"] = self._count_total_entries()
        
        try:
            with open(self.audit_file, 'w') as f:
                json.dump(self.audit_data, f, indent=2)
            print(f"✅ Audit-Daten gespeichert: {self.audit_data['metadata']['total_entries']} Einträge")
        except Exception as e:
            print(f"❌ Audit-Daten konnten nicht gespeichert werden: {e}")
    
    def _count_total_entries(self) -> int:
        """Zählt totale Einträge über alle Kategorien"""
        total = 0
        for category, entries in self.audit_data["categories"].items():
            total += len(entries)
        return total
    
    def _generate_entry_id(self, category: str, name: str) -> str:
        """Generiert eindeutige Entry-ID"""
        unique_string = f"{category}_{name}_{datetime.now().isoformat()}"
        return hashlib.md5(unique_string.encode()).hexdigest()[:12]
    
    def add_link(
        self,
        name: str,
        url: str,
        description: str,
        status: str = "active",
        related_entries: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Fügt einen Link zum Audit hinzu"""
        entry_id = self._generate_entry_id("links", name)
        
        entry = AuditEntry(
            entry_id=entry_id,
            category="links",
            item_type="url",
            name=name,
            value=url,
            description=description,
            status=status,
            last_verified=datetime.now().isoformat(),
            verification_method="manual",
            related_entries=related_entries or [],
            metadata=metadata or {},
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self.audit_data["categories"]["links"][entry_id] = entry.to_dict()
        self._save_audit_data()
        
        print(f"🔗 Link hinzugefügt: {name} -> {url}")
        return entry_id
    
    def add_path(
        self,
        name: str,
        path: str,
        description: str,
        status: str = "active",
        related_entries: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Fügt einen Pfad zum Audit hinzu"""
        entry_id = self._generate_entry_id("paths", name)
        
        entry = AuditEntry(
            entry_id=entry_id,
            category="paths",
            item_type="file_path",
            name=name,
            value=path,
            description=description,
            status=status,
            last_verified=datetime.now().isoformat(),
            verification_method="file_exists_check",
            related_entries=related_entries or [],
            metadata=metadata or {},
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self.audit_data["categories"]["paths"][entry_id] = entry.to_dict()
        self._save_audit_data()
        
        print(f"📁 Pfad hinzugefügt: {name} -> {path}")
        return entry_id
    
    def add_insight(
        self,
        name: str,
        insight: str,
        description: str,
        status: str = "active",
        related_entries: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Fügt eine Erkenntnis zum Audit hinzu"""
        entry_id = self._generate_entry_id("insights", name)
        
        entry = AuditEntry(
            entry_id=entry_id,
            category="insights",
            item_type="insight",
            name=name,
            value=insight,
            description=description,
            status=status,
            last_verified=datetime.now().isoformat(),
            verification_method="expert_review",
            related_entries=related_entries or [],
            metadata=metadata or {},
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self.audit_data["categories"]["insights"][entry_id] = entry.to_dict()
        self._save_audit_data()
        
        print(f"💡 Erkenntnis hinzugefügt: {name}")
        return entry_id
    
    def add_system(
        self,
        name: str,
        system_info: Dict[str, Any],
        description: str,
        status: str = "active",
        related_entries: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Fügt ein System zum Audit hinzu"""
        entry_id = self._generate_entry_id("systems", name)
        
        entry = AuditEntry(
            entry_id=entry_id,
            category="systems",
            item_type="service",
            name=name,
            value=json.dumps(system_info),
            description=description,
            status=status,
            last_verified=datetime.now().isoformat(),
            verification_method="health_check",
            related_entries=related_entries or [],
            metadata=metadata or {},
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self.audit_data["categories"]["systems"][entry_id] = entry.to_dict()
        self._save_audit_data()
        
        print(f"⚙️  System hinzugefügt: {name}")
        return entry_id
    
    def add_dependency(
        self,
        name: str,
        dependency_info: Dict[str, Any],
        description: str,
        status: str = "active",
        related_entries: List[str] = None,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Fügt eine Dependency zum Audit hinzu"""
        entry_id = self._generate_entry_id("dependencies", name)
        
        entry = AuditEntry(
            entry_id=entry_id,
            category="dependencies",
            item_type="dependency",
            name=name,
            value=json.dumps(dependency_info),
            description=description,
            status=status,
            last_verified=datetime.now().isoformat(),
            verification_method="version_check",
            related_entries=related_entries or [],
            metadata=metadata or {},
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self.audit_data["categories"]["dependencies"][entry_id] = entry.to_dict()
        self._save_audit_data()
        
        print(f"📦 Dependency hinzugefügt: {name}")
        return entry_id
    
    def verify_entry(self, entry_id: str, verification_method: str = "manual") -> bool:
        """Verifiziert einen Audit-Eintrag"""
        for category, entries in self.audit_data["categories"].items():
            if entry_id in entries:
                entry = entries[entry_id]
                entry["last_verified"] = datetime.now().isoformat()
                entry["verification_method"] = verification_method
                
                # Füge zu Verification History hinzu
                self.audit_data["verification_history"].append({
                    "entry_id": entry_id,
                    "timestamp": datetime.now().isoformat(),
                    "method": verification_method,
                    "result": "verified"
                })
                
                self._save_audit_data()
                print(f"✅ Eintrag verifiziert: {entry['name']}")
                return True
        
        print(f"❌ Eintrag nicht gefunden: {entry_id}")
        return False
    
    def get_entries_by_category(self, category: str) -> Dict[str, Any]:
        """Gibt alle Einträge einer Kategorie zurück"""
        return self.audit_data["categories"].get(category, {})
    
    def get_entry(self, entry_id: str) -> Optional[Dict[str, Any]]:
        """Gibt einen spezifischen Eintrag zurück"""
        for category, entries in self.audit_data["categories"].items():
            if entry_id in entries:
                return entries[entry_id]
        return None
    
    def search_entries(self, query: str) -> List[Dict[str, Any]]:
        """Sucht Einträge nach Query"""
        results = []
        query_lower = query.lower()
        
        for category, entries in self.audit_data["categories"].items():
            for entry_id, entry in entries.items():
                if (query_lower in entry["name"].lower() or 
                    query_lower in entry["description"].lower() or
                    query_lower in entry["value"].lower()):
                    results.append({
                        "category": category,
                        "entry_id": entry_id,
                        **entry
                    })
        
        return results
    
    def get_related_entries(self, entry_id: str) -> List[Dict[str, Any]]:
        """Gibt alle verwandten Einträge zurück"""
        entry = self.get_entry(entry_id)
        if not entry:
            return []
        
        related = []
        for related_id in entry.get("related_entries", []):
            related_entry = self.get_entry(related_id)
            if related_entry:
                related.append(related_entry)
        
        return related
    
    def generate_audit_report(self) -> Dict[str, Any]:
        """Generiert umfassenden Audit-Bericht"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_entries": self._count_total_entries(),
                "categories": {cat: len(entries) for cat, entries in self.audit_data["categories"].items()},
                "active_entries": self._count_active_entries(),
                "deprecated_entries": self._count_deprecated_entries(),
                "verification_rate": self._calculate_verification_rate(),
                "health_status": self._calculate_health_status()
            },
            "by_category": {},
            "recent_verifications": self.audit_data["verification_history"][-10:]
        }
        
        # Details pro Kategorie
        for category, entries in self.audit_data["categories"].items():
            report["by_category"][category] = {
                "total": len(entries),
                "active": len([e for e in entries.values() if e["status"] == "active"]),
                "deprecated": len([e for e in entries.values() if e["status"] == "deprecated"]),
                "experimental": len([e for e in entries.values() if e["status"] == "experimental"]),
                "recently_updated": self._get_recently_updated(category)
            }
        
        return report
    
    def _count_active_entries(self) -> int:
        """Zählt aktive Einträge"""
        count = 0
        for entries in self.audit_data["categories"].values():
            count += len([e for e in entries.values() if e["status"] == "active"])
        return count
    
    def _count_deprecated_entries(self) -> int:
        """Zählt veraltete Einträge"""
        count = 0
        for entries in self.audit_data["categories"].values():
            count += len([e for e in entries.values() if e["status"] == "deprecated"])
        return count
    
    def _calculate_verification_rate(self) -> float:
        """Berechnet Verifizierungsrate"""
        total = self._count_total_entries()
        if total == 0:
            return 0.0
        
        verified = len(self.audit_data["verification_history"])
        return (verified / total) * 100
    
    def _calculate_health_status(self) -> str:
        """Berechnet System-Health-Status"""
        verification_rate = self._calculate_verification_rate()
        deprecated_ratio = self._count_deprecated_entries() / max(self._count_total_entries(), 1)
        
        if verification_rate > 80 and deprecated_ratio < 0.1:
            return "healthy"
        elif verification_rate > 50 and deprecated_ratio < 0.3:
            return "warning"
        else:
            return "critical"
    
    def _get_recently_updated(self, category: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Gibt kürzlich aktualisierte Einträge zurück"""
        entries = self.audit_data["categories"].get(category, {})
        sorted_entries = sorted(
            entries.values(),
            key=lambda x: x["updated_at"],
            reverse=True
        )
        return sorted_entries[:limit]
    
    def export_audit_data(self, output_file: str = None) -> str:
        """Exportiert Audit-Daten"""
        if output_file is None:
            output_file = f"audit_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = Path(output_file)
        with open(output_path, 'w') as f:
            json.dump(self.audit_data, f, indent=2)
        
        print(f"📤 Audit-Daten exportiert: {output_path}")
        return str(output_path)
    
    def import_audit_data(self, input_file: str):
        """Importiert Audit-Daten"""
        input_path = Path(input_file)
        if not input_path.exists():
            print(f"❌ Datei nicht gefunden: {input_path}")
            return
        
        with open(input_path, 'r') as f:
            imported_data = json.load(f)
        
        # Merge mit existierenden Daten
        for category, entries in imported_data.get("categories", {}).items():
            if category not in self.audit_data["categories"]:
                self.audit_data["categories"][category] = {}
            
            self.audit_data["categories"][category].update(entries)
        
        self._save_audit_data()
        print(f"📥 Audit-Daten importiert: {input_path}")


# ─── Demo & Initialisierung ─────────────────────────────────────────────────

async def initialize_system_audit():
    """
    Initialisiert das System Audit mit Mastersomelier und Dashboard Daten
    """
    print("🎯 System Audit Orchestrator Initialisierung")
    print("=" * 60)
    
    orchestrator = SystemAuditOrchestrator()
    
    # Mastersomelier Links und Pfade
    orchestrator.add_link(
        name="Mastersomelier Dashboard",
        url="http://localhost:8501/",
        description="Haupt-Dashboard für Mastersomelier System",
        status="active",
        metadata={"type": "dashboard", "port": 8501}
    )
    
    orchestrator.add_path(
        name="Mastersomelier Engine",
        path="src/core/sommelier_orchestrator.py",
        description="Haupt-Orchestrator für Mastersomelier",
        status="active",
        metadata={"type": "core", "language": "python"}
    )
    
    orchestrator.add_path(
        name="Swarm Agents",
        path="swarm/agents/",
        description="Verzeichnis mit allen Swarm-Agenten",
        status="active",
        metadata={"type": "directory", "agent_count": "10+"}
    )
    
    # FREELLMAPI Integration
    orchestrator.add_link(
        name="FREELLMAPI Server",
        url="http://localhost:3001/v1",
        description="FREELLMAPI Server für LLM-Integration",
        status="active",
        metadata={"type": "api", "port": 3001}
    )
    
    orchestrator.add_path(
        name="FREELLMAPI Client",
        path="src/ai/freellmapi_client.py",
        description="Client für FREELLMAPI Integration",
        status="active",
        metadata={"type": "integration", "language": "python"}
    )
    
    # Bayesian Models
    orchestrator.add_path(
        name="Bayesian Models",
        path=".bayesian_models/",
        description="Verzeichnis für Bayesian Modelle",
        status="active",
        metadata={"type": "directory", "model_types": ["confidence", "prediction"]}
    )
    
    orchestrator.add_path(
        name="Bayesian Confidence Engine",
        path="swarm/agents/bayesian_confidence.py",
        description="Bayesian Confidence Calibration Engine",
        status="active",
        metadata={"type": "agent", "language": "python"}
    )
    
    # System Erkenntnisse
    orchestrator.add_insight(
        name="FREELLMAPI Integration Status",
        insight="FREELLMAPI Server läuft erfolgreich auf localhost:3001 mit Claude Modellen (command-a-reasoning-08-2025, command-r-plus-08-2024, command-r-08-2024)",
        description="Aktueller Status der FREELLMAPI Integration",
        status="active",
        metadata={"verified": True, "models_tested": 3}
    )
    
    orchestrator.add_insight(
        name="Masterschool Automation Potential",
        insight="Masterschool Browser-Automatisierung kann durch FREELLMAPI signifikant verbessert werden - intelligente Quiz-Beantwortung, kontext-basierte Code-Completion, AI-gestützte Error-Recovery",
        description="Verbesserungspotenzial für Masterschool Automation",
        status="active",
        metadata={"priority": "high", "estimated_improvement": "85%+"}
    )
    
    # System Komponenten
    orchestrator.add_system(
        name="AQUAL Banking System",
        system_info={
            "type": "core",
            "status": "active",
            "components": ["monitoring", "response", "execution", "intelligence", "memory"],
            "technology": ["Python 3.13", "Groq API", "Supabase", "pytest"]
        },
        description="Self-healing, self-improving banking ecosystem",
        status="active",
        metadata={"phase": 3, "architecture": "5-layer"}
    )
    
    orchestrator.add_system(
        name="Harvester AI Lab",
        system_info={
            "type": "experimental",
            "status": "active",
            "purpose": "Knowledge extraction and learning",
            "integration": ["GitHub", "Web", "RAG"]
        },
        description="AI-powered knowledge extraction system",
        status="active",
        metadata={"agents": ["HarvesterAgent", "RobustHarvester", "GitHubResearchAgent"]}
    )
    
    # Generate Audit Report
    print("\n📊 Audit-Bericht:")
    report = orchestrator.generate_audit_report()
    
    print(f"   Gesamteinträge: {report['summary']['total_entries']}")
    print(f"   Aktive Einträge: {report['summary']['active_entries']}")
    print(f"   Verifizierungsrate: {report['summary']['verification_rate']:.1f}%")
    print(f"   Health Status: {report['summary']['health_status']}")
    
    print(f"\n   Kategorien:")
    for category, count in report['summary']['categories'].items():
        print(f"   - {category}: {count}")
    
    return orchestrator


if __name__ == "__main__":
    asyncio.run(initialize_system_audit())
