#!/usr/bin/env python3
"""
Autonomous Resource Manager
Selbstständige Entdeckung, Integration und Optimierung kostenfreier Ressourcen
"""

import asyncio
import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from enum import Enum

# Security: Environment variables for API keys
from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.knowledge.free_for_dev_harvester import FreeForDevHarvester, FreeDevResource
from src.core.aqual_learning_engine import AQUALLearningEngine
from src.core.event_bus import EventBus, EventType


class ResourceType(Enum):
    """Kategorien von Ressourcen"""
    AI_API = "ai_api"
    DATABASE = "database"
    DEPLOYMENT = "deployment"
    MONITORING = "monitoring"
    LEARNING = "learning"
    AUTOMATION = "automation"
    STORAGE = "storage"
    AUTHENTICATION = "authentication"


@dataclass
class ResourceConnection:
    """Verbindung zu einer externen Ressource"""
    name: str
    resource_type: ResourceType
    api_key: str
    endpoint: str
    status: str  # "active", "error", "limited"
    last_used: str
    usage_count: int
    monthly_limit: Optional[int] = None
    current_usage: int = 0
    cost_per_month: float = 0.0


class UnifiedKeyManager:
    """
    Zentraler Schlüssel-Manager für alle API-Keys
    Sichere Speicherung und Zugriffskontrolle
    """
    
    def __init__(self):
        load_dotenv()  # Load from .env file
        self.keys = {}
        self._load_keys()
    
    def _load_keys(self):
        """Lädt API-Keys aus Environment-Variablen"""
        key_mappings = {
            "openrouter": ("OPENROUTER_API_KEY", "https://openrouter.ai/api/v1"),
            "langfuse": ("LANGFUSE_PUBLIC_KEY", "https://cloud.langfuse.com"),
            "railway": ("RAILWAY_TOKEN", "https://api.railway.app"),
            "northflank": ("NORTHFLANK_API_KEY", "https://api.northflank.com"),
            "turso": ("TURSO_API_TOKEN", "https://api.turso.dev"),
            "upstash": ("UPSTASH_REDIS_REST_URL", "https://api.upstash.io"),
            "composio": ("COMPOSIO_API_KEY", "https://api.composio.dev"),
            "browse_ai": ("BROWSE_AI_API_KEY", "https://api.browse.ai")
        }
        
        for service, (env_var, endpoint) in key_mappings.items():
            key = os.getenv(env_var)
            if key:
                self.keys[service] = {
                    "key": key,
                    "endpoint": endpoint,
                    "env_var": env_var
                }
    
    def get_key(self, service: str) -> Optional[str]:
        """Holt API-Key für einen Service"""
        return self.keys.get(service, {}).get("key")
    
    def get_endpoint(self, service: str) -> Optional[str]:
        """Holt Endpoint für einen Service"""
        return self.keys.get(service, {}).get("endpoint")
    
    def list_available_services(self) -> List[str]:
        """Listet alle verfügbaren Services"""
        return list(self.keys.keys())
    
    def is_service_available(self, service: str) -> bool:
        """Prüft ob Service verfügbar ist"""
        return service in self.keys and self.keys[service]["key"] is not None


class FreeResourceConnector:
    """
    Stellt Verbindungen zu kostenlosen Ressourcen her
    Testet und verwaltet die Verbindungen
    """
    
    def __init__(self, key_manager: UnifiedKeyManager):
        self.key_manager = key_manager
        self.connections: Dict[str, ResourceConnection] = {}
        self.test_results = {}
    
    async def connect_to_service(self, service: str) -> Optional[ResourceConnection]:
        """Stellt Verbindung zu einem Service her"""
        if not self.key_manager.is_service_available(service):
            print(f"❌ Service {service} nicht verfügbar (kein API Key)")
            return None
        
        api_key = self.key_manager.get_key(service)
        endpoint = self.key_manager.get_endpoint(service)
        
        # Bestimme Ressourcentyp
        resource_type = self._determine_resource_type(service)
        
        connection = ResourceConnection(
            name=service,
            resource_type=resource_type,
            api_key=api_key,
            endpoint=endpoint,
            status="testing",
            last_used=datetime.now().isoformat(),
            usage_count=0
        )
        
        # Teste Verbindung
        test_result = await self._test_connection(connection)
        connection.status = "active" if test_result else "error"
        
        self.connections[service] = connection
        self.test_results[service] = test_result
        
        if test_result:
            print(f"✅ Verbindung zu {service} erfolgreich")
        else:
            print(f"❌ Verbindung zu {service} fehlgeschlagen")
        
        return connection
    
    def _determine_resource_type(self, service: str) -> ResourceType:
        """Bestimmt den Typ der Ressource"""
        type_mapping = {
            "openrouter": ResourceType.AI_API,
            "langfuse": ResourceType.MONITORING,
            "railway": ResourceType.DEPLOYMENT,
            "northflank": ResourceType.DEPLOYMENT,
            "turso": ResourceType.DATABASE,
            "upstash": ResourceType.DATABASE,
            "composio": ResourceType.AUTOMATION,
            "browse_ai": ResourceType.AUTOMATION
        }
        return type_mapping.get(service, ResourceType.AI_API)
    
    async def _test_connection(self, connection: ResourceConnection) -> bool:
        """Testet die Verbindung zu einem Service"""
        try:
            import aiohttp
            import time
            
            async with aiohttp.ClientSession() as session:
                headers = {"Authorization": f"Bearer {connection.api_key}"}
                
                start_time = time.time()
                async with session.get(
                    f"{connection.endpoint}/health", 
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    response_time = time.time() - start_time
                    return response.status < 400
                    
        except Exception as e:
            print(f"   Fehler bei Verbindungstest: {e}")
            return False
    
    def get_active_connections(self) -> List[ResourceConnection]:
        """Gibt alle aktiven Verbindungen zurück"""
        return [conn for conn in self.connections.values() if conn.status == "active"]
    
    def get_connection_status(self) -> Dict[str, str]:
        """Gibt Status aller Verbindungen zurück"""
        return {name: conn.status for name, conn in self.connections.items()}


class ResourceAutoDiscovery:
    """
    Automatische Entdeckung neuer kostenfreier Ressourcen
    Integriert Free-for.dev Harvester mit Learning Engine
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.free_dev_harvester = FreeForDevHarvester(project_root)
        self.learning_engine = None  # Wird später initialisiert
        self.discovery_history = []
    
    async def discover_and_integrate(self) -> Dict[str, Any]:
        """Hauptfunktion: Entdeckt und integriert neue Ressourcen"""
        print(f"\n{'='*60}")
        print(f"🔍 AUTONOME RESSOURCEN-ENTDECKUNG")
        print(f"{'='*60}")
        
        # 1. Free-for.dev harvesten
        harvest_result = await self.free_dev_harvester.harvest_and_integrate()
        
        if not harvest_result["success"]:
            return {"success": False, "error": harvest_result["error"]}
        
        # 2. Neue Ressourcen analysieren
        new_resources = await self._analyze_new_resources(harvest_result)
        
        # 3. Prioritäten berechnen
        prioritized_resources = await self._prioritize_resources(new_resources)
        
        # 4. Integration-Empfehlungen erstellen
        recommendations = await self._create_integration_recommendations(prioritized_resources)
        
        # 5. Speichern
        discovery_record = {
            "timestamp": datetime.now().isoformat(),
            "total_resources": harvest_result["total_resources"],
            "new_resources": len(new_resources),
            "prioritized": len(prioritized_resources),
            "recommendations": recommendations
        }
        
        self.discovery_history.append(discovery_record)
        
        return {
            "success": True,
            "harvest_result": harvest_result,
            "new_resources": new_resources,
            "prioritized_resources": prioritized_resources,
            "recommendations": recommendations,
            "discovery_record": discovery_record
        }
    
    async def _analyze_new_resources(self, harvest_result: Dict) -> List[Dict]:
        """Analysiert neue Ressourcen auf Relevanz"""
        # Hier könnten wir die Knowledge Base nach bereits integrierten Ressourcen prüfen
        # Für jetzt: Nehmen wir alle als "neu" an
        
        status = self.free_dev_harvester.get_integration_status()
        all_resources = status.get("total_resources", 0)
        
        # Simuliere "neue" Ressourcen (in Realität würde man mit DB vergleichen)
        new_count = min(10, all_resources)  # Nehme die letzten 10 als "neu"
        
        return [
            {
                "name": f"New Resource {i+1}",
                "category": "AI_API",
                "priority": "high" if i < 3 else "medium",
                "estimated_value": 9.0 - (i * 0.5)
            }
            for i in range(new_count)
        ]
    
    async def _prioritize_resources(self, resources: List[Dict]) -> List[Dict]:
        """Priorisiert Ressourcen nach Nutzen und Implementierungsaufwand"""
        def calculate_priority(resource):
            value = resource.get("estimated_value", 5.0)
            effort = 1.0  # Implementierungsaufwand (wird geschätzt)
            return value / effort
        
        return sorted(resources, key=calculate_priority, reverse=True)
    
    async def _create_integration_recommendations(self, resources: List[Dict]) -> List[Dict]:
        """Erstellt konkrete Integrations-Empfehlungen"""
        recommendations = []
        
        for resource in resources[:5]:  # Top 5
            recommendations.append({
                "resource_name": resource["name"],
                "action": "integrate",
                "priority": resource["priority"],
                "estimated_effort_hours": 2,
                "expected_value": resource["estimated_value"],
                "implementation_steps": [
                    "API Key konfigurieren",
                    "Connector implementieren",
                    "Test durchführen",
                    "In Workflow integrieren"
                ]
            })
        
        return recommendations


class ResourceOptimizer:
    """
    Optimiert die Nutzung vorhandener Ressourcen
    Balanciert Kosten, Performance und Zuverlässigkeit
    """
    
    def __init__(self, connector: FreeResourceConnector):
        self.connector = connector
        self.optimization_history = []
    
    async def optimize_current_workflow(self) -> Dict[str, Any]:
        """Optimiert den aktuellen Workflow"""
        print(f"\n{'='*60}")
        print(f"⚡ WORKFLOW-OPTIMIERUNG")
        print(f"{'='*60}")
        
        active_connections = self.connector.get_active_connections()
        
        # 1. Nutzung analysieren
        usage_analysis = await self._analyze_usage(active_connections)
        
        # 2. Optimierungspotenziale finden
        optimization_opportunities = await self._find_optimization_opportunities(usage_analysis)
        
        # 3. Empfehlungen generieren
        recommendations = await self._generate_optimization_recommendations(optimization_opportunities)
        
        # 4. Kosteneinsparungen berechnen
        cost_savings = await self._calculate_cost_savings(recommendations)
        
        optimization_record = {
            "timestamp": datetime.now().isoformat(),
            "active_connections": len(active_connections),
            "optimization_opportunities": len(optimization_opportunities),
            "recommendations": len(recommendations),
            "estimated_monthly_savings": cost_savings
        }
        
        self.optimization_history.append(optimization_record)
        
        return {
            "success": True,
            "usage_analysis": usage_analysis,
            "optimization_opportunities": optimization_opportunities,
            "recommendations": recommendations,
            "cost_savings": cost_savings,
            "optimization_record": optimization_record
        }
    
    async def _analyze_usage(self, connections: List[ResourceConnection]) -> Dict[str, Any]:
        """Analysiert die aktuelle Nutzung"""
        return {
            "total_connections": len(connections),
            "by_type": {
                resource_type.value: len([c for c in connections if c.resource_type == resource_type])
                for resource_type in ResourceType
            },
            "usage_frequency": {
                conn.name: conn.usage_count for conn in connections
            }
        }
    
    async def _find_optimization_opportunities(self, usage_analysis: Dict) -> List[Dict]:
        """Findet Optimierungspotenziale"""
        opportunities = []
        
        # Beispiel: Untergenutzte Ressourcen
        for conn in self.connector.get_active_connections():
            if conn.usage_count < 10:  # Weniger als 10 Nutzungen
                opportunities.append({
                    "type": "underutilized",
                    "resource": conn.name,
                    "current_usage": conn.usage_count,
                    "potential": "increase_usage_or_deactivate"
                })
        
        return opportunities
    
    async def _generate_optimization_recommendations(self, opportunities: List[Dict]) -> List[Dict]:
        """Generiert konkrete Optimierungsempfehlungen"""
        recommendations = []
        
        for opp in opportunities:
            if opp["type"] == "underutilized":
                recommendations.append({
                    "action": "review_resource_utilization",
                    "resource": opp["resource"],
                    "reason": f"Resource wird nur {opp['current_usage']} Mal genutzt",
                    "suggestion": "Nutzung erhöhen oder Resource deaktivieren"
                })
        
        return recommendations
    
    async def _calculate_cost_savings(self, recommendations: List[Dict]) -> float:
        """Berechnet potenzielle Kosteneinsparungen"""
        # Bei kostenlosen Ressourcen = 0, aber könnte für zukünftige bezahlte Pläne relevant sein
        return 0.0


class AutonomousResourceManager:
    """
    Hauptklasse für autonomes Ressourcen-Management
    Koordiniert alle Komponenten
    """
    
    def __init__(self, project_root: Optional[Path] = None):
        if project_root is None:
            project_root = PROJECT_ROOT
        
        self.project_root = project_root
        self.key_manager = UnifiedKeyManager()
        self.connector = FreeResourceConnector(self.key_manager)
        self.discovery = ResourceAutoDiscovery(project_root)
        self.optimizer = ResourceOptimizer(self.connector)
        
        print(f"🚀 Autonomous Resource Manager initialized")
        print(f"   Available services: {len(self.key_manager.list_available_services())}")
        print(f"   Project root: {project_root}")
    
    async def initialize_all_connections(self) -> Dict[str, Any]:
        """Initialisiert alle verfügbaren Verbindungen"""
        print(f"\n{'='*60}")
        print(f"🔌 VERBINDUNGS-INITIALISIERUNG")
        print(f"{'='*60}")
        
        available_services = self.key_manager.list_available_services()
        connections = {}
        
        for service in available_services:
            connection = await self.connector.connect_to_service(service)
            if connection:
                connections[service] = connection
        
        return {
            "total_services": len(available_services),
            "successful_connections": len(connections),
            "connections": connections,
            "status": self.connector.get_connection_status()
        }
    
    async def run_full_discovery_cycle(self) -> Dict[str, Any]:
        """Führt einen vollständigen Discovery-Zyklus durch"""
        print(f"\n{'='*60}")
        print(f"🔄 VOLLSTÄNDIGER DISCOVERY-ZYKLUS")
        print(f"{'='*60}")
        
        # 1. Verbindungen initialisieren
        init_result = await self.initialize_all_connections()
        
        # 2. Neue Ressourcen entdecken
        discovery_result = await self.discovery.discover_and_integrate()
        
        # 3. Workflow optimieren
        optimization_result = await self.optimizer.optimize_current_workflow()
        
        # 4. Zusammenfassung
        summary = {
            "timestamp": datetime.now().isoformat(),
            "initialization": init_result,
            "discovery": discovery_result,
            "optimization": optimization_result,
            "total_active_connections": len(self.connector.get_active_connections()),
            "total_discoveries": discovery_result.get("new_resources", 0),
            "optimization_opportunities": optimization_result.get("optimization_opportunities", 0)
        }
        
        return summary
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Gibt Daten für Dashboard zurück"""
        return {
            "available_services": self.key_manager.list_available_services(),
            "connection_status": self.connector.get_connection_status(),
            "active_connections": len(self.connector.get_active_connections()),
            "discovery_history": self.discovery.discovery_history[-5:],  # Letzte 5
            "optimization_history": self.optimizer.optimization_history[-5:],  # Letzte 5
            "last_update": datetime.now().isoformat()
        }


# ─── Convenience Functions ─────────────────────────────────────────────────

async def run_autonomous_resource_manager():
    """Führt den vollständigen Resource Manager aus"""
    
    project_root = Path(__file__).parent.parent.parent
    manager = AutonomousResourceManager(project_root)
    
    # Vollständigen Zyklus durchführen
    result = await manager.run_full_discovery_cycle()
    
    if result["discovery"]["success"]:
        print(f"\n✅ Autonomous Resource Management completed!")
        print(f"   Active connections: {result['total_active_connections']}")
        print(f"   New discoveries: {result['total_discoveries']}")
        print(f"   Optimization opportunities: {result['optimization_opportunities']}")
    else:
        print(f"❌ Discovery failed: {result['discovery']['error']}")
    
    return result


if __name__ == "__main__":
    asyncio.run(run_autonomous_resource_manager())
