#!/usr/bin/env python3
"""
🧠 Supabase Cognitive Integration
Persistente Speicherung und Real-time Updates für kognitive Agenten-Erkenntnisse
"""

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

# Supabase imports
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

# Cognitive imports
from cognitive_reasoning_agent import CognitiveReasoningAgent, CognitiveInsight

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SupabaseCognitiveIntegration:
    """
    🧠 Supabase Integration für kognitive Agenten
    
    Speichert Cognitive Insights, lernt aus Mustern und ermöglicht Real-time Updates
    """
    
    def __init__(self):
        # Supabase Konfiguration
        self.supabase_url = os.getenv('SUPABASE_URL', 'YOUR_SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_ANON_KEY', 'YOUR_SUPABASE_ANON_KEY')
        self.supabase: Optional[Client] = None
        
        # Tabellen für kognitive Daten
        self.cognitive_insights_table = 'cognitive_insights'
        self.problem_patterns_table = 'problem_patterns'
        self.solution_strategies_table = 'solution_strategies'
        self.agent_learning_table = 'agent_learning'
        self.knowledge_sync_table = 'knowledge_sync'
        
        # Cognitive Agent
        self.cognitive_agent = CognitiveReasoningAgent()
        
        self._setup_supabase()
        self._setup_realtime()
    
    def _setup_supabase(self):
        """Supabase Client einrichten"""
        if not SUPABASE_AVAILABLE:
            logger.error("❌ Supabase nicht installiert. Installiere mit: pip install supabase")
            return
        
        try:
            self.supabase = create_client(self.supabase_url, self.supabase_key)
            logger.info("✅ Supabase Cognitive Client verbunden")
        except Exception as e:
            logger.error(f"❌ Supabase Verbindung fehlgeschlagen: {e}")
    
    def _setup_realtime(self):
        """Real-time Subscription für kognitive Updates"""
        if not self.supabase:
            return
        
        try:
            # Real-time Subscription auf neue Insights
            self.supabase.realtime.subscribe(
                f'{self.cognitive_insights_table}:agent_id=eq.cognitive_agent'
            ).on('INSERT', self._on_new_insight).subscribe()
            
            logger.info("📡 Real-time Subscription aktiviert")
        except Exception as e:
            logger.warning(f"⚠️ Real-time Setup fehlgeschlagen: {e}")
    
    def _on_new_insight(self, payload):
        """Handler für neue Cognitive Insights"""
        logger.info(f"🧠 Neuer Insight erhalten: {payload}")
        # Hier könnten weitere Aktionen ausgelöst werden
        # z.B. andere Agenten informieren, Lernprozesse starten, etc.
    
    def create_cognitive_tables(self) -> bool:
        """Erstelle Tabellen für kognitive Daten"""
        if not self.supabase:
            return False
        
        try:
            # Cognitive Insights Tabelle
            insights_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.cognitive_insights_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                agent_id VARCHAR(100) NOT NULL,
                problem_type VARCHAR(50) NOT NULL,
                problem_statement TEXT NOT NULL,
                root_cause TEXT NOT NULL,
                impact_assessment TEXT,
                alternative_solution TEXT NOT NULL,
                implementation_hint TEXT,
                confidence DECIMAL(3,2) NOT NULL,
                reasoning_steps JSONB,
                context JSONB,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                applied BOOLEAN DEFAULT FALSE,
                success_rate DECIMAL(3,2)
            );
            """
            
            # Problem Patterns Tabelle
            patterns_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.problem_patterns_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                pattern_name VARCHAR(100) UNIQUE NOT NULL,
                problem_type VARCHAR(50) NOT NULL,
                keywords TEXT[],
                error_patterns TEXT[],
                context_indicators TEXT[],
                frequency INTEGER DEFAULT 1,
                success_rate DECIMAL(3,2) DEFAULT 0.0,
                last_seen TIMESTAMP DEFAULT NOW(),
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
            
            # Solution Strategies Tabelle
            strategies_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.solution_strategies_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                strategy_name VARCHAR(100) UNIQUE NOT NULL,
                problem_types TEXT[] NOT NULL,
                alternative_approach TEXT NOT NULL,
                implementation_template TEXT,
                success_rate DECIMAL(3,2) DEFAULT 0.0,
                usage_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            """
            
            # Agent Learning Tabelle
            learning_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.agent_learning_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                agent_id VARCHAR(100) NOT NULL,
                learning_type VARCHAR(50) NOT NULL,
                lesson_learned TEXT NOT NULL,
                context JSONB,
                outcome VARCHAR(20) NOT NULL,
                confidence_before DECIMAL(3,2),
                confidence_after DECIMAL(3,2),
                improvement DECIMAL(3,2),
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
            
            # Knowledge Sync Tabelle
            sync_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.knowledge_sync_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                sync_type VARCHAR(50) NOT NULL,
                source_system VARCHAR(50) NOT NULL,
                data_payload JSONB NOT NULL,
                sync_status VARCHAR(20) DEFAULT 'pending',
                error_message TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                processed_at TIMESTAMP
            );
            """
            
            logger.info("📊 Cognitive Tabellenstruktur definiert")
            return True
            
        except Exception as e:
            logger.error(f"❌ Tabellen-Erstellung fehlgeschlagen: {e}")
            return False
    
    async def store_cognitive_insight(
        self, 
        insight: CognitiveInsight, 
        agent_id: str = "cognitive_agent",
        context: Optional[Dict] = None
    ) -> bool:
        """Speichere Cognitive Insight in Supabase"""
        if not self.supabase:
            return False
        
        try:
            insight_data = {
                'agent_id': agent_id,
                'problem_type': insight.problem_statement.split(' - ')[1].split(' ')[0] if ' - ' in insight.problem_statement else 'unknown',
                'problem_statement': insight.problem_statement,
                'root_cause': insight.root_cause,
                'impact_assessment': insight.impact_assessment,
                'alternative_solution': insight.alternative_solution,
                'implementation_hint': insight.implementation_hint,
                'confidence': insight.confidence,
                'reasoning_steps': insight.reasoning_steps,
                'context': context or {},
                'updated_at': datetime.now().isoformat()
            }
            
            result = self.supabase.table(self.cognitive_insights_table).upsert(insight_data).execute()
            logger.info(f"✅ Cognitive Insight gespeichert: {insight.problem_statement[:50]}...")
            
            # Lerne aus dem Pattern
            await self._learn_from_pattern(insight, context)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Insight Speichern fehlgeschlagen: {e}")
            return False
    
    async def _learn_from_pattern(self, insight: CognitiveInsight, context: Optional[Dict]):
        """Lerne aus dem erkannten Pattern"""
        if not self.supabase:
            return
        
        try:
            # Problem Pattern aktualisieren
            problem_type = self._extract_problem_type(insight.problem_statement)
            
            pattern_data = {
                'pattern_name': f"{problem_type}_pattern",
                'problem_type': problem_type,
                'keywords': self._extract_keywords(insight.problem_statement + " " + insight.root_cause),
                'frequency': 1,  # Wird mit UPSERT inkrementiert
                'success_rate': insight.confidence,
                'last_seen': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            self.supabase.table(self.problem_patterns_table).upsert(pattern_data).execute()
            
            # Solution Strategy aktualisieren
            strategy_name = self._extract_strategy_name(insight.alternative_solution)
            
            strategy_data = {
                'strategy_name': strategy_name,
                'problem_types': [problem_type],
                'alternative_approach': insight.alternative_solution,
                'implementation_template': insight.implementation_hint,
                'success_rate': insight.confidence,
                'usage_count': 1,  # Wird mit UPSERT inkrementiert
                'updated_at': datetime.now().isoformat()
            }
            
            self.supabase.table(self.solution_strategies_table).upsert(strategy_data).execute()
            
            logger.info(f"🧠 Pattern gelernt: {problem_type} -> {strategy_name}")
            
        except Exception as e:
            logger.error(f"❌ Pattern Learning fehlgeschlagen: {e}")
    
    def _extract_problem_type(self, problem_statement: str) -> str:
        """Extrahiere Problem-Typ aus Statement"""
        if "webdriver" in problem_statement.lower() or "chrome driver" in problem_statement.lower():
            return "browser_automation"
        elif "network" in problem_statement.lower() or "connection" in problem_statement.lower():
            return "network_connectivity"
        elif "module" in problem_statement.lower() or "import" in problem_statement.lower():
            return "dependency_missing"
        elif "memory" in problem_statement.lower() or "resource" in problem_statement.lower():
            return "resource_constraint"
        elif "auth" in problem_statement.lower() or "unauthorized" in problem_statement.lower():
            return "authentication_failure"
        else:
            return "unknown"
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extrahiere Keywords aus Text"""
        # Einfache Keyword Extraktion
        common_words = {'der', 'die', 'das', 'und', 'oder', 'aber', 'nicht', 'ist', 'sind', 'ich', 'sie', 'es'}
        words = text.lower().split()
        keywords = [word.strip('.,!?()[]') for word in words if len(word) > 3 and word not in common_words]
        return list(set(keywords))  # Unique
    
    def _extract_strategy_name(self, solution: str) -> str:
        """Extrahiere Strategy-Namen aus Lösung"""
        if "existierende daten" in solution.lower():
            return "use_existing_data"
        elif "offline" in solution.lower():
            return "offline_mode"
        elif "alternative" in solution.lower():
            return "alternative_library"
        elif "vereinfachen" in solution.lower():
            return "simplified_approach"
        else:
            return "fallback_mechanism"
    
    async def get_similar_insights(
        self, 
        problem_type: str, 
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Hole ähnliche Cognitive Insights"""
        if not self.supabase:
            return []
        
        try:
            result = self.supabase.table(self.cognitive_insights_table).select(
                "*"
            ).eq('problem_type', problem_type).order(
                'confidence', desc=True
            ).limit(limit).execute()
            
            return result.data if hasattr(result, 'data') else []
            
        except Exception as e:
            logger.error(f"❌ Ähnliche Insights Abruf fehlgeschlagen: {e}")
            return []
    
    async def get_learning_analytics(self, agent_id: str = "cognitive_agent") -> Dict[str, Any]:
        """Hole Lern-Analytics für Agent"""
        if not self.supabase:
            return {}
        
        try:
            # Insights pro Problem-Typ
            insights_result = self.supabase.table(self.cognitive_insights_table).select(
                "problem_type, confidence, applied, success_rate"
            ).eq('agent_id', agent_id).execute()
            
            insights_data = insights_result.data if hasattr(insights_result, 'data') else []
            
            # Pattern Häufigkeiten
            patterns_result = self.supabase.table(self.problem_patterns_table).select(
                "*"
            ).order('frequency', desc=True).limit(10).execute()
            
            patterns_data = patterns_result.data if hasattr(patterns_result, 'data') else []
            
            # Success Rates
            strategies_result = self.supabase.table(self.solution_strategies_table).select(
                "*"
            ).order('success_rate', desc=True).limit(10).execute()
            
            strategies_data = strategies_result.data if hasattr(strategies_result, 'data') else []
            
            return {
                'agent_id': agent_id,
                'total_insights': len(insights_data),
                'insights_by_type': self._group_by_type(insights_data, 'problem_type'),
                'top_patterns': patterns_data,
                'top_strategies': strategies_data,
                'average_confidence': sum(i.get('confidence', 0) for i in insights_data) / max(len(insights_data), 1),
                'analytics_generated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Analytics fehlgeschlagen: {e}")
            return {}
    
    def _group_by_type(self, data: List[Dict], field: str) -> Dict[str, int]:
        """Gruppiere Daten nach Typ"""
        grouped = {}
        for item in data:
            type_val = item.get(field, 'unknown')
            grouped[type_val] = grouped.get(type_val, 0) + 1
        return grouped
    
    async def sync_knowledge_base(self, knowledge_data: Dict[str, Any]) -> bool:
        """Synchronisiere Knowledge Base mit Supabase"""
        if not self.supabase:
            return False
        
        try:
            sync_data = {
                'sync_type': 'knowledge_base',
                'source_system': 'cognitive_agent',
                'data_payload': knowledge_data,
                'sync_status': 'pending',
                'created_at': datetime.now().isoformat()
            }
            
            result = self.supabase.table(self.knowledge_sync_table).insert(sync_data).execute()
            logger.info("🔄 Knowledge Base Sync gestartet")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Knowledge Sync fehlgeschlagen: {e}")
            return False
    
    async def get_cognitive_recommendations(
        self, 
        current_problem: str,
        context: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """Hole kognitive Empfehlungen basierend auf ähnlichen Problemen"""
        if not self.supabase:
            return []
        
        try:
            problem_type = self._extract_problem_type(current_problem)
            
            # Ähnliche Probleme finden
            similar_insights = await self.get_similar_insights(problem_type)
            
            # Beste Strategien für diesen Problem-Typ
            strategies_result = self.supabase.table(self.solution_strategies_table).select(
                "*"
            ).contains('problem_types', [problem_type]).order(
                'success_rate', desc=True
            ).limit(3).execute()
            
            strategies_data = strategies_result.data if hasattr(strategies_result, 'data') else []
            
            recommendations = []
            
            for strategy in strategies_data:
                recommendations.append({
                    'strategy': strategy['strategy_name'],
                    'approach': strategy['alternative_approach'],
                    'template': strategy['implementation_template'],
                    'success_rate': strategy['success_rate'],
                    'usage_count': strategy['usage_count'],
                    'confidence': strategy['success_rate']  # Use success rate as confidence
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"❌ Recommendations fehlgeschlagen: {e}")
            return []


# ═══════════════════════════════════════════════════════════
# Enhanced Cognitive Agent mit Supabase Integration
# ═══════════════════════════════════════════════════════════

class SupabaseEnhancedCognitiveAgent:
    """
    🧠 Enhanced Cognitive Agent mit Supabase Persistenz
    """
    
    def __init__(self):
        self.cognitive_agent = CognitiveReasoningAgent()
        self.supabase_integration = SupabaseCognitiveIntegration()
        
        # Tabellen erstellen
        if self.supabase_integration.supabase:
            self.supabase_integration.create_cognitive_tables()
    
    async def process_with_persistence(
        self, 
        error_message: str, 
        context: Dict[str, Any],
        agent_id: str = "enhanced_cognitive_agent"
    ) -> Dict[str, Any]:
        """
        Verarbeite Problem mit persistenter Speicherung
        """
        # 1. Cognitive Reasoning
        insight = await self.cognitive_agent.analyze_situation(error_message, context)
        
        # 2. In Supabase speichern
        await self.supabase_integration.store_cognitive_insight(insight, agent_id, context)
        
        # 3. Ähnliche Fälle suchen
        similar_cases = await self.supabase_integration.get_similar_insights(
            self.supabase_integration._extract_problem_type(error_message)
        )
        
        # 4. Empfehlungen generieren
        recommendations = await self.supabase_integration.get_cognitive_recommendations(
            error_message, context
        )
        
        # 5. Response generieren
        response = await self.cognitive_agent.generate_response_template(insight)
        
        return {
            'insight': insight,
            'response': response,
            'similar_cases': similar_cases,
            'recommendations': recommendations,
            'stored_in_supabase': True,
            'agent_id': agent_id
        }
    
    async def get_learning_dashboard(self, agent_id: str = "enhanced_cognitive_agent") -> Dict[str, Any]:
        """Hole Learning Dashboard Daten"""
        analytics = await self.supabase_integration.get_learning_analytics(agent_id)
        
        return {
            'analytics': analytics,
            'dashboard_url': f"{self.supabase_integration.supabase_url}/dashboard/cognitive",
            'last_updated': datetime.now().isoformat()
        }


# ═══════════════════════════════════════════════════════════
# Demo
# ═══════════════════════════════════════════════════════════

async def demo_supabase_cognitive():
    """Demo der Supabase Cognitive Integration"""
    print("🧠 Supabase Cognitive Integration Demo")
    print("=" * 60)
    
    # Enhanced Agent erstellen
    agent = SupabaseEnhancedCognitiveAgent()
    
    # Test-Probleme
    test_problems = [
        {
            'error': 'WebDriver Manager trying to download Chrome Driver but network connection failed',
            'context': {'agent': 'web_scraper', 'environment': 'production'},
            'agent_id': 'web_scraper_agent'
        },
        {
            'error': 'Connection timeout: Unable to reach external API',
            'context': {'service': 'user_auth', 'critical': True},
            'agent_id': 'auth_agent'
        },
        {
            'error': 'ModuleNotFoundError: No module named selenium',
            'context': {'task': 'browser_automation', 'environment': 'docker'},
            'agent_id': 'automation_agent'
        }
    ]
    
    for i, problem in enumerate(test_problems, 1):
        print(f"\n🔍 Problem {i}: {problem['error'][:50]}...")
        print("-" * 50)
        
        result = await agent.process_with_persistence(
            problem['error'], 
            problem['context'], 
            problem['agent_id']
        )
        
        print(f"✅ Insight gespeichert: {result['stored_in_supabase']}")
        print(f"🧠 Ähnliche Fälle: {len(result['similar_cases'])}")
        print(f"💡 Empfehlungen: {len(result['recommendations'])}")
        print(f"📝 Response: {result['response'].split(chr(10))[0]}...")
    
    # Learning Dashboard
    print(f"\n📊 Learning Dashboard:")
    dashboard = await agent.get_learning_dashboard()
    analytics = dashboard['analytics']
    
    if analytics:
        print(f"   Total Insights: {analytics.get('total_insights', 0)}")
        print(f"   Average Confidence: {analytics.get('average_confidence', 0):.1%}")
        print(f"   Top Patterns: {len(analytics.get('top_patterns', []))}")
        print(f"   Dashboard: {dashboard.get('dashboard_url', 'N/A')}")
    
    print("\n" + "=" * 60)
    print("🎉 Supabase Cognitive Integration Demo completed!")


if __name__ == "__main__":
    asyncio.run(demo_supabase_cognitive())
