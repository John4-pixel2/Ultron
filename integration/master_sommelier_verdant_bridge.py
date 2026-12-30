#!/usr/bin/env python3
"""
🍷🚀 Master Sommelier - Verdent AI Hybrid Bridge
Intelligente Task-Verteilung zwischen lokalen LLM und Verdent's Multi-Agent-System
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
import sys
import os

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import Master Sommelier Components
from src.ai.agents.master_sommelier import MasterSommelierAgent, ProactiveInsight
from src.ai.swarm_coordinator import SwarmCoordinator
from src.core.knowledge.centralized_manager import KnowledgeEntry, knowledge_manager
from src.core.confidence_calibration import calibrate_confidence, record_task_outcome
from src.core.military_grade_validation import validate_military_grade, SecurityStandard

# Import Verdent Components (wenn verfügbar)
try:
    from services.verdant_gateway import VerdentGateway, AgentType, initialize_verdent_gateway
    VERDENT_AVAILABLE = True
except ImportError:
    VERDENT_AVAILABLE = False
    print("⚠️  Verdent Gateway nicht gefunden - nutze lokalen Modus")

logger = logging.getLogger(__name__)

@dataclass
class TaskAnalysis:
    """Ergebnis der Task-Komplexitätsanalyse"""
    complexity: str  # low, medium, high
    requires_parallel: bool
    privacy_level: str  # high, medium, low
    estimated_time: int  # Minuten
    recommended_approach: str  # local, verdant, hybrid
    confidence: float
    reasoning: str

@dataclass
class HybridTaskResult:
    """Ergebnis der Hybrid-Task-Ausführung"""
    task_id: str
    original_request: str
    execution_engine: str  # master_sommelier, verdant, hybrid
    analysis: TaskAnalysis
    result: Dict[str, Any]
    execution_time: float
    success: bool
    confidence: float
    metadata: Dict[str, Any]

class MasterSommelierVerdentBridge:
    """
    Intelligente Brücke zwischen Master Sommelier und Verdent AI
    Entscheidet automatisch: Lokal vs Verdent vs Hybrid
    """
    
    def __init__(self):
        self.master_sommelier = MasterSommelierAgent()
        self.swarm_coordinator = SwarmCoordinator()
        self.verdent_gateway: Optional[Any] = None
        
        # Verdent initialisieren wenn verfügbar
        if VERDENT_AVAILABLE:
            self._init_verdent()
        
        # Performance-Metriken
        self.routing_metrics = {
            "total_requests": 0,
            "local_executions": 0,
            "verdant_executions": 0,
            "hybrid_executions": 0,
            "average_routing_time": 0.0,
            "success_rate": 0.0
        }
        
        logger.info("🍷🚀 Master Sommelier-Verdent Bridge initialisiert")
    
    def _init_verdent(self):
        """Initialisiere Verdent Gateway"""
        try:
            config = {
                "base_url": os.getenv("VERDANT_BASE_URL", "http://localhost:3000/api"),
                "api_key": os.getenv("VERDANT_API_KEY", "demo_key"),
                "workspace_id": os.getenv("VERDANT_WORKSPACE_ID", "demo_workspace"),
                "mcp_servers": {}  # Wird von MCP config geladen
            }
            
            self.verdent_gateway = initialize_verdent_gateway(config)
            logger.info("✅ Verdent Gateway erfolgreich initialisiert")
            
        except Exception as e:
            logger.warning(f"⚠️  Verdent Gateway Initialisierung fehlgeschlagen: {e}")
            self.verdent_gateway = None
    
    async def intelligent_task_distribution(self, user_request: str, 
                                      context: Dict[str, Any] = None) -> HybridTaskResult:
        """
        Haupthandler für intelligente Task-Verteilung
        Analysiert Request und routet an optimale Engine
        """
        start_time = datetime.now()
        task_id = f"task_{datetime.now().timestamp()}"
        
        try:
            logger.info(f"🎯 Analysiere Task: {user_request[:50]}...")
            
            # Step 1: Task-Komplexität analysieren
            analysis = await self._analyze_task_complexity(user_request, context)
            
            # Step 2: Routing-Entscheidung
            execution_engine = self._decide_execution_engine(analysis)
            
            # Step 3: Task ausführen
            if execution_engine == "local":
                result = await self._execute_local(user_request, analysis, context)
            elif execution_engine == "verdant":
                result = await self._execute_verdent(user_request, analysis, context)
            else:  # hybrid
                result = await self._execute_hybrid(user_request, analysis, context)
            
            # Step 4: Metriken aktualisieren
            execution_time = (datetime.now() - start_time).total_seconds()
            self._update_metrics(execution_engine, execution_time, result.get("success", False))
            
            # Step 5: Lernen & Knowledge Base aktualisieren
            await self._learn_from_execution(user_request, analysis, result, execution_engine)
            
            hybrid_result = HybridTaskResult(
                task_id=task_id,
                original_request=user_request,
                execution_engine=execution_engine,
                analysis=analysis,
                result=result,
                execution_time=execution_time,
                success=result.get("success", False),
                confidence=result.get("confidence", 0.0),
                metadata={
                    "routing_decision": analysis.reasoning,
                    "timestamp": datetime.now().isoformat()
                }
            )
            
            logger.info(f"✅ Task {task_id} abgeschlossen via {execution_engine}")
            return hybrid_result
            
        except Exception as e:
            logger.error(f"❌ Task-Verteilung fehlgeschlagen: {e}")
            return HybridTaskResult(
                task_id=task_id,
                original_request=user_request,
                execution_engine="error",
                analysis=TaskAnalysis("unknown", False, "medium", 0, "local", 0.0, "Error occurred"),
                result={"error": str(e)},
                execution_time=0.0,
                success=False,
                confidence=0.0,
                metadata={"error": str(e)}
            )
    
    async def _analyze_task_complexity(self, user_request: str, 
                                   context: Dict[str, Any] = None) -> TaskAnalysis:
        """Intelligente Task-Komplexitätsanalyse"""
        
        request_lower = user_request.lower()
        
        # Komplexitäts-Indikatoren
        complexity_indicators = {
            "high": ["build", "create", "implement", "develop", "architect", "design"],
            "medium": ["analyze", "review", "optimize", "improve", "fix"],
            "low": ["check", "validate", "test", "verify", "show"]
        }
        
        # Parallel-Indikatoren
        parallel_indicators = ["and", "plus", "also", "additionally", "multiple"]
        
        # Privacy-Indikatoren
        privacy_indicators = {
            "high": ["password", "secret", "key", "token", "private", "sensitive"],
            "medium": ["user", "account", "personal", "data", "profile"],
            "low": ["public", "demo", "example", "test", "sample"]
        }
        
        # Komplexität bestimmen
        complexity = "medium"
        for level, indicators in complexity_indicators.items():
            if any(indicator in request_lower for indicator in indicators):
                complexity = level
                break
        
        # Parallel-Execution benötigt?
        requires_parallel = any(indicator in request_lower for indicator in parallel_indicators)
        
        # Privacy-Level bestimmen
        privacy_level = "low"
        for level, indicators in privacy_indicators.items():
            if any(indicator in request_lower for indicator in indicators):
                privacy_level = level
                break
        
        # Empfohlener Ansatz
        if privacy_level == "high" or not self.verdent_gateway:
            recommended_approach = "local"
        elif complexity == "high" or requires_parallel:
            recommended_approach = "verdant"
        else:
            recommended_approach = "hybrid"
        
        # Geschätzte Zeit
        time_mapping = {"low": 5, "medium": 15, "high": 45}
        estimated_time = time_mapping.get(complexity, 15)
        
        # Reasoning
        reasoning = f"Complexity: {complexity}, Privacy: {privacy_level}, Parallel: {requires_parallel}"
        
        return TaskAnalysis(
            complexity=complexity,
            requires_parallel=requires_parallel,
            privacy_level=privacy_level,
            estimated_time=estimated_time,
            recommended_approach=recommended_approach,
            confidence=0.8,
            reasoning=reasoning
        )
    
    def _decide_execution_engine(self, analysis: TaskAnalysis) -> str:
        """Entscheidet über die Execution Engine"""
        
        # Privacy-First: Sensitive Daten immer lokal
        if analysis.privacy_level == "high":
            return "local"
        
        # Verdent nicht verfügbar: Lokal fallback
        if not self.verdent_gateway:
            return "local"
        
        # Komplexe, parallele Tasks: Verdent
        if analysis.complexity == "high" or analysis.requires_parallel:
            return "verdant"
        
        # Einfache Tasks: Lokal (schneller)
        if analysis.complexity == "low":
            return "local"
        
        # Standard: Hybrid
        return "hybrid"
    
    async def _execute_local(self, user_request: str, analysis: TaskAnalysis,
                          context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Führt Task mit Master Sommelier lokal aus"""
        
        try:
            # Master Sommelier nutzen
            response = await self.master_sommelier.chat_with_context(
                user_request, 
                context or {}
            )
            
            # Raw Confidence (vor Calibration)
            raw_confidence = 0.9 if analysis.complexity == "low" else 0.7
            
            # Confidence kalibrieren
            calibrated_confidence = calibrate_confidence(
                raw_confidence, user_request, "local", analysis.complexity
            )
            
            # Security Validation für Banking-Requests
            security_validation = None
            if "banking" in user_request.lower() or "security" in user_request.lower():
                # Mock-Konfiguration für Demo
                mock_config = {
                    "encryption_at_rest": "AES-256",
                    "tls_version": "TLS 1.3",
                    "auth_factors": 2,
                    "audit_immutable": True,
                    "bait_compliant": True,
                    "last_pen_test_days": 30
                }
                security_validation = validate_military_grade(mock_config, SecurityStandard.BANKING_STANDARD)
            
            result = {
                "success": True,
                "response": response,
                "engine": "master_sommelier",
                "privacy_compliant": True,
                "execution_time": analysis.estimated_time * 60,
                "confidence": calibrated_confidence,
                "raw_confidence": raw_confidence,
                "calibration_applied": True,
                "security_validation": security_validation.get_validation_summary(security_validation) if security_validation else None
            }
            
            # Outcome für Learning aufzeichnen
            record_task_outcome(
                user_request, raw_confidence, calibrated_confidence,
                "local", analysis.complexity, "success"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Lokale Ausführung fehlgeschlagen: {e}")
            
            # Auch Fehler aufzeichnen für Learning
            record_task_outcome(
                user_request, 0.5, 0.0, "local", analysis.complexity, "failed"
            )
            
            return {
                "success": False,
                "error": str(e),
                "engine": "master_sommelier",
                "confidence": 0.0
            }
    
    async def _execute_verdent(self, user_request: str, analysis: TaskAnalysis,
                            context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Führt Task mit Verdent Swarm aus"""
        
        if not self.verdent_gateway:
            return {
                "success": False,
                "error": "Verdent Gateway nicht verfügbar",
                "engine": "verdant"
            }
        
        try:
            # Agent-Typen basierend auf Task bestimmen
            agent_types = self._map_task_to_agents(user_request)
            
            # Verdent Swarm orchestrieren
            swarm_result = await self.verdent_gateway.orchestrate_swarm(
                mission=user_request,
                agents=agent_types,
                context=context or {}
            )
            
            return {
                "success": swarm_result.failed_agents == 0,
                "swarm_result": swarm_result,
                "engine": "verdant",
                "agents_deployed": len(agent_types),
                "successful_agents": swarm_result.completed_agents,
                "execution_time": swarm_result.execution_time,
                "confidence": swarm_result.completed_agents / swarm_result.total_agents if swarm_result.total_agents > 0 else 0.0
            }
            
        except Exception as e:
            logger.error(f"❌ Verdent Ausführung fehlgeschlagen: {e}")
            return {
                "success": False,
                "error": str(e),
                "engine": "verdant"
            }
    
    async def _execute_hybrid(self, user_request: str, analysis: TaskAnalysis,
                           context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Führt Task mit Hybrid-Ansatz aus"""
        
        try:
            # Step 1: Lokale Analyse mit Master Sommelier
            local_analysis = await self.master_sommelier.chat_with_context(
                f"Analysiere diesen Task für Verdent: {user_request}",
                context or {}
            )
            
            # Step 2: Enhanced Context für Verdent
            enhanced_context = {
                **(context or {}),
                "local_analysis": local_analysis,
                "hybrid_mode": True
            }
            
            # Step 3: Verdent mit subset ausführen
            if self.verdent_gateway:
                priority_agents = self._map_task_to_agents(user_request)[:2]  # Top 2 Agenten
                
                swarm_result = await self.verdent_gateway.orchestrate_swarm(
                    mission=user_request,
                    agents=priority_agents,
                    context=enhanced_context
                )
                
                return {
                    "success": swarm_result.failed_agents == 0,
                    "local_analysis": local_analysis,
                    "verdant_result": swarm_result,
                    "engine": "hybrid",
                    "agents_deployed": len(priority_agents),
                    "successful_agents": swarm_result.completed_agents,
                    "execution_time": swarm_result.execution_time,
                    "confidence": min(0.9, swarm_result.completed_agents / swarm_result.total_agents if swarm_result.total_agents > 0 else 0.0)
                }
            else:
                # Fallback zu lokal
                return await self._execute_local(user_request, analysis, context)
                
        except Exception as e:
            logger.error(f"❌ Hybrid Ausführung fehlgeschlagen: {e}")
            return {
                "success": False,
                "error": str(e),
                "engine": "hybrid"
            }
    
    def _map_task_to_agents(self, user_request: str) -> List[Any]:
        """Mappt Task zu passenden Verdent Agent-Typen"""
        
        if not VERDENT_AVAILABLE:
            return []
        
        request_lower = user_request.lower()
        agent_mapping = {
            "frontend": ["frontend", "ui", "react", "typescript", "interface"],
            "backend": ["backend", "api", "server", "fastapi", "endpoint"],
            "testing": ["test", "testing", "pytest", "unit", "integration"],
            "security": ["security", "auth", "login", "password", "secure"],
            "devops": ["deploy", "ci", "cd", "docker", "pipeline"],
            "database": ["database", "db", "sql", "schema", "migration"],
            "review": ["review", "code", "quality", "analysis"]
        }
        
        selected_agents = []
        for agent_type, keywords in agent_mapping.items():
            if any(keyword in request_lower for keyword in keywords):
                try:
                    selected_agents.append(AgentType(agent_type))
                except ValueError:
                    pass
        
        # Fallback: Backend Agent
        if not selected_agents:
            selected_agents = [AgentType.BACKEND]
        
        return selected_agents
    
    def _update_metrics(self, execution_engine: str, execution_time: float, success: bool):
        """Aktualisiert Performance-Metriken"""
        
        self.routing_metrics["total_requests"] += 1
        
        if execution_engine == "local":
            self.routing_metrics["local_executions"] += 1
        elif execution_engine == "verdant":
            self.routing_metrics["verdant_executions"] += 1
        elif execution_engine == "hybrid":
            self.routing_metrics["hybrid_executions"] += 1
        
        # Success Rate aktualisieren
        if success:
            current_success = self.routing_metrics.get("successful_tasks", 0)
            self.routing_metrics["successful_tasks"] = current_success + 1
        
        # Average execution time
        total_time = self.routing_metrics["average_routing_time"] * (self.routing_metrics["total_requests"] - 1)
        self.routing_metrics["average_routing_time"] = (total_time + execution_time) / self.routing_metrics["total_requests"]
        
        # Success Rate berechnen
        successful = self.routing_metrics.get("successful_tasks", 0)
        self.routing_metrics["success_rate"] = successful / self.routing_metrics["total_requests"]
    
    async def _learn_from_execution(self, user_request: str, analysis: TaskAnalysis,
                                 result: Dict[str, Any], execution_engine: str):
        """Lernt aus Ausführungsergebnissen"""
        
        try:
            learning_entry = KnowledgeEntry(
                id=f"hybrid_routing_{datetime.now().timestamp()}",
                category="task_routing",
                source="master_sommelier_verdent_bridge",
                content={
                    "request": user_request,
                    "analysis": analysis.__dict__,
                    "execution_engine": execution_engine,
                    "result": result,
                    "success": result.get("success", False)
                },
                confidence=result.get("confidence", 0.0),
                created_at=datetime.now().isoformat(),
                updated_at=datetime.now().isoformat(),
                tags=["routing", execution_engine, analysis.complexity],
                metadata={
                    "execution_time": result.get("execution_time", 0),
                    "privacy_level": analysis.privacy_level,
                    "success": result.get("success", False)
                }
            )
            
            self.master_sommelier.knowledge.add_entry(learning_entry)
            
        except Exception as e:
            logger.error(f"❌ Lernen fehlgeschlagen: {e}")
    
    async def get_proactive_insights(self) -> List[ProactiveInsight]:
        """Holt proaktive Insights von beiden Systemen"""
        
        # Master Sommelier Insights
        sommelier_insights = await self.master_sommelier.generate_proactive_insights()
        
        # Verdent-spezifische Insights
        verdant_insights = []
        
        if self.verdent_gateway:
            metrics = self.verdent_gateway.get_metrics()
            
            # Agent-Nutzung optimieren
            low_utilization = [
                agent for agent, count in metrics["agent_utilization"].items()
                if count == 0
            ]
            
            if low_utilization:
                verdant_insights.append(ProactiveInsight(
                    type="optimization",
                    title="Unterutzte Verdent Agenten",
                    description=f"Agenten nicht genutzt: {', '.join(low_utilization)}",
                    confidence=0.7,
                    action_items=[
                        f"Nutze {', '.join(low_utilization[:3])} Agenten",
                        "Überprüfe Task-Routing-Logik",
                        "Aktiviere Multi-Agent-Workflows"
                    ],
                    priority="medium",
                    context={"unused_agents": low_utilization}
                ))
        
        # Kombinieren und sortieren
        all_insights = sommelier_insights + verdant_insights
        all_insights.sort(key=lambda x: (
            {'high': 3, 'medium': 2, 'low': 1}[x.priority],
            x.confidence
        ), reverse=True)
        
        return all_insights[:10]  # Top 10
    
    def get_routing_metrics(self) -> Dict[str, Any]:
        """Gibt Routing-Metriken zurück"""
        
        base_metrics = self.routing_metrics.copy()
        
        # Prozentuale Verteilung
        if base_metrics["total_requests"] > 0:
            base_metrics["local_percentage"] = (base_metrics["local_executions"] / base_metrics["total_requests"]) * 100
            base_metrics["verdant_percentage"] = (base_metrics["verdant_executions"] / base_metrics["total_requests"]) * 100
            base_metrics["hybrid_percentage"] = (base_metrics["hybrid_executions"] / base_metrics["total_requests"]) * 100
        else:
            base_metrics["local_percentage"] = 0
            base_metrics["verdant_percentage"] = 0
            base_metrics["hybrid_percentage"] = 0
        
        # System-Status
        base_metrics["verdant_available"] = self.verdent_gateway is not None
        base_metrics["master_sommelier_available"] = True
        
        return base_metrics

# Globale Instanz
hybrid_bridge: Optional[MasterSommelierVerdentBridge] = None

def initialize_hybrid_bridge() -> MasterSommelierVerdentBridge:
    """Initialisiert globale Hybrid Bridge Instanz"""
    global hybrid_bridge
    hybrid_bridge = MasterSommelierVerdentBridge()
    return hybrid_bridge

def get_hybrid_bridge() -> Optional[MasterSommelierVerdentBridge]:
    """Gibt globale Hybrid Bridge Instanz zurück"""
    return hybrid_bridge

if __name__ == "__main__":
    # Demo der Hybrid Bridge
    async def demo():
        bridge = initialize_hybrid_bridge()
        
        test_requests = [
            "Überprüfe die Security des Banking Systems",
            "Erstelle eine neue REST API für User Management",
            "Analysiere die Performance der Datenbank",
            "Baue ein Frontend für das Dashboard"
        ]
        
        for request in test_requests:
            print(f"\n🎯 Request: {request}")
            result = await bridge.intelligent_task_distribution(request)
            print(f"✅ Engine: {result.execution_engine}")
            print(f"⏱️  Zeit: {result.execution_time:.2f}s")
            print(f"🎯 Confidence: {result.confidence:.2f}")
    
    asyncio.run(demo())
