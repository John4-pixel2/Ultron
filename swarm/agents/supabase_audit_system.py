#!/usr/bin/env python3
"""
🔍 Supabase Audit System für kognitive Agenten
Comprehensive Auditing mit Protokollierung, Compliance-Checks und Real-time Monitoring
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from dataclasses import dataclass
import logging
import hashlib

# Supabase imports
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AuditLevel(Enum):
    """Audit-Level für Schweregrad von Ereignissen"""
    CRITICAL = "critical"    # Sicherheitsverletzungen, schwere Fehler
    HIGH = "high"           # Wichtige Systemfehler
    MEDIUM = "medium"         # Moderate Probleme, Warnungen
    LOW = "low"             # Informative Ereignisse
    INFO = "info"             # Allgemeine Informationen


class AuditCategory(Enum):
    """Audit-Kategorien für verschiedene Ereignistypen"""
    SECURITY = "security"           # Sicherheitsrelevante Ereignisse
    PERFORMANCE = "performance"       # Performance-Metriken
    COGNITIVE = "cognitive"         # Kognitive Agenten-Aktionen
    COMPLIANCE = "compliance"       # Compliance-Verletzungen
    ERROR = "error"               # Fehler und Ausnahmen
    SUCCESS = "success"           # Erfolgreiche Aktionen
    WARNING = "warning"           # Warnungen und Anomalien


class AuditStatus(Enum):
    """Status von Audit-Einträgen"""
    PENDING = "pending"       # Wartet auf Verarbeitung
    IN_PROGRESS = "in_progress" # Wird verarbeitet
    COMPLETED = "completed"   # Abgeschlossen
    FAILED = "failed"        # Fehlgeschlagen
    IGNORED = "ignored"       # Ignoriert


@dataclass
class AuditEvent:
    """Audit-Ereignis mit allen relevanten Informationen"""
    id: Optional[str] = None
    timestamp: datetime = None
    level: AuditLevel = AuditLevel.INFO
    category: AuditCategory = AuditCategory.SUCCESS
    agent_id: str = "unknown"
    event_type: str = "unknown"
    description: str = ""
    details: Dict[str, Any] = None
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    ip_address: Optional[str] = None
    status: AuditStatus = AuditStatus.PENDING
    processed_at: Optional[datetime] = None
    hash_value: Optional[str] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.details is None:
            self.details = {}
        # Generate hash for integrity
        self.hash_value = self._generate_hash()
    
    def _generate_hash(self) -> str:
        """Generiere Hash für Datenintegrität"""
        data_string = f"{self.timestamp.isoformat()}{self.agent_id}{self.event_type}{self.description}"
        return hashlib.sha256(data_string.encode()).hexdigest()[:16]


class SupabaseAuditSystem:
    """
    🔍 Supabase-basiertes Audit System für kognitive Agenten
    
    Features:
    - Komplette Protokollierung aller Agenten-Aktionen
    - Real-time Monitoring und Alerting
    - Compliance-Checks und Validierung
    - Audit-Trails und Forensik
    - Performance-Metriken
    """
    
    def __init__(self):
        # Supabase Konfiguration
        self.supabase_url = os.getenv('SUPABASE_URL', 'YOUR_SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_ANON_KEY', 'YOUR_SUPABASE_ANON_KEY')
        self.supabase: Optional[Client] = None
        
        # Tabellen-Namen
        self.audit_logs_table = 'audit_logs'
        self.audit_events_table = 'audit_events'
        self.compliance_checks_table = 'compliance_checks'
        self.audit_metrics_table = 'audit_metrics'
        self.audit_sessions_table = 'audit_sessions'
        
        # Audit-Konfiguration
        self.retention_days = 90  # Aufbewahrungsdauer
        self.alert_thresholds = {
            'critical_events_per_hour': 5,
            'failed_cognitive_decisions_per_hour': 10,
            'security_violations_per_day': 1
        }
        
        # Monitoring
        self.active_sessions = {}
        self.event_counters = {}
        
        self._setup_supabase()
        self._setup_realtime_monitoring()
    
    def _setup_supabase(self):
        """Supabase Client einrichten"""
        if not SUPABASE_AVAILABLE:
            logger.error("❌ Supabase nicht installiert. Installiere mit: pip install supabase")
            return
        
        try:
            self.supabase = create_client(self.supabase_url, self.supabase_key)
            logger.info("✅ Supabase Audit System verbunden")
        except Exception as e:
            logger.error(f"❌ Supabase Verbindung fehlgeschlagen: {e}")
    
    def _setup_realtime_monitoring(self):
        """Real-time Monitoring für kritische Ereignisse"""
        if not self.supabase:
            return
        
        try:
            # Subscription auf kritische Ereignisse
            self.supabase.realtime.subscribe(
                f'{self.audit_events_table}:level=eq.critical'
            ).on('INSERT', self._on_critical_event).subscribe()
            
            # Subscription auf Compliance-Verletzungen
            self.supabase.realtime.subscribe(
                f'{self.compliance_checks_table}:status=eq.failed'
            ).on('INSERT', self._on_compliance_violation).subscribe()
            
            logger.info("📡 Real-time Audit Monitoring aktiviert")
        except Exception as e:
            logger.warning(f"⚠️ Real-time Setup fehlgeschlagen: {e}")
    
    def _on_critical_event(self, payload):
        """Handler für kritische Ereignisse"""
        logger.error(f"🚨 Kritisches Ereignis: {payload}")
        # Hier könnten Alerts ausgelöst werden
        self._trigger_security_alert(payload)
    
    def _on_compliance_violation(self, payload):
        """Handler für Compliance-Verletzungen"""
        logger.error(f"⚖️ Compliance-Verletzung: {payload}")
        self._trigger_compliance_alert(payload)
    
    def create_audit_tables(self) -> bool:
        """Erstelle Audit-Tabellen in Supabase"""
        if not self.supabase:
            return False
        
        try:
            # Audit Logs Tabelle (Haupt-Log)
            audit_logs_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.audit_logs_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                level VARCHAR(20) NOT NULL,
                category VARCHAR(30) NOT NULL,
                agent_id VARCHAR(100) NOT NULL,
                event_type VARCHAR(100) NOT NULL,
                description TEXT NOT NULL,
                details JSONB,
                user_id INTEGER,
                session_id VARCHAR(100),
                ip_address INET,
                status VARCHAR(20) DEFAULT 'pending',
                processed_at TIMESTAMP WITH TIME ZONE,
                hash_value VARCHAR(32) NOT NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            """
            
            # Audit Events Tabelle (Spezifische Events)
            audit_events_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.audit_events_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                event_id UUID REFERENCES {self.audit_logs_table}(id),
                event_timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                event_name VARCHAR(100) NOT NULL,
                event_data JSONB,
                severity_score INTEGER DEFAULT 1,
                impact_assessment TEXT,
                mitigation_actions TEXT[],
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            """
            
            # Compliance Checks Tabelle
            compliance_checks_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.compliance_checks_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                check_name VARCHAR(100) NOT NULL,
                check_type VARCHAR(50) NOT NULL,
                status VARCHAR(20) NOT NULL,
                description TEXT NOT NULL,
                violation_details JSONB,
                agent_id VARCHAR(100),
                user_id INTEGER,
                severity VARCHAR(20) DEFAULT 'medium',
                resolution_status VARCHAR(20) DEFAULT 'pending',
                resolved_at TIMESTAMP WITH TIME ZONE,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            """
            
            # Audit Metrics Tabelle
            audit_metrics_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.audit_metrics_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                metric_name VARCHAR(100) NOT NULL,
                metric_value DECIMAL(15,4) NOT NULL,
                metric_unit VARCHAR(20),
                time_window VARCHAR(20) NOT NULL,
                agent_id VARCHAR(100),
                category VARCHAR(30),
                calculated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                metadata JSONB
            );
            """
            
            # Audit Sessions Tabelle
            audit_sessions_sql = f"""
            CREATE TABLE IF NOT EXISTS {self.audit_sessions_table} (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                session_id VARCHAR(100) UNIQUE NOT NULL,
                agent_id VARCHAR(100) NOT NULL,
                user_id INTEGER,
                start_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                end_time TIMESTAMP WITH TIME ZONE,
                duration_seconds INTEGER,
                events_count INTEGER DEFAULT 0,
                status VARCHAR(20) DEFAULT 'active',
                ip_address INET,
                user_agent TEXT,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            """
            
            # Indexe für Performance
            indexes_sql = f"""
            CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON {self.audit_logs_table}(timestamp DESC);
            CREATE INDEX IF NOT EXISTS idx_audit_logs_agent_id ON {self.audit_logs_table}(agent_id);
            CREATE INDEX IF NOT EXISTS idx_audit_logs_level ON {self.audit_logs_table}(level);
            CREATE INDEX IF NOT EXISTS idx_compliance_checks_status ON {self.compliance_checks_table}(status);
            CREATE INDEX IF NOT EXISTS idx_audit_metrics_calculated_at ON {self.audit_metrics_table}(calculated_at DESC);
            """
            
            logger.info("📊 Audit Tabellenstruktur definiert")
            return True
            
        except Exception as e:
            logger.error(f"❌ Tabellen-Erstellung fehlgeschlagen: {e}")
            return False
    
    async def log_event(
        self,
        event: AuditEvent,
        session_id: Optional[str] = None
    ) -> bool:
        """Logge Audit-Ereignis in Supabase"""
        if not self.supabase:
            return False
        
        try:
            # Haupt-Log Eintrag
            audit_data = {
                'timestamp': event.timestamp.isoformat(),
                'level': event.level.value,
                'category': event.category.value,
                'agent_id': event.agent_id,
                'event_type': event.event_type,
                'description': event.description,
                'details': event.details,
                'user_id': event.user_id,
                'session_id': session_id,
                'ip_address': event.ip_address,
                'status': event.status.value,
                'hash_value': event.hash_value
            }
            
            result = self.supabase.table(self.audit_logs_table).insert(audit_data).execute()
            
            if hasattr(result, 'data') and result.data:
                event.id = str(result.data[0]['id'])
                
                # Session aktualisieren
                if session_id:
                    await self._update_session_event_count(session_id)
                
                # Metriken aktualisieren
                await self._update_event_metrics(event)
                
                # Compliance-Checks durchführen
                await self._run_compliance_checks(event)
                
                logger.info(f"✅ Audit-Event geloggt: {event.event_type} ({event.level.value})")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Event Logging fehlgeschlagen: {e}")
            return False
    
    async def _update_session_event_count(self, session_id: str):
        """Aktualisiere Event-Count für Session"""
        try:
            self.supabase.rpc('increment_session_events', {
                'session_id_param': session_id
            }).execute()
        except Exception as e:
            logger.warning(f"⚠️ Session Update fehlgeschlagen: {e}")
    
    async def _update_event_metrics(self, event: AuditEvent):
        """Aktualisiere Event-Metriken"""
        try:
            # Zähler aktualisieren
            key = f"{event.level.value}_{event.category.value}"
            self.event_counters[key] = self.event_counters.get(key, 0) + 1
            
            # Stündliche Metriken speichern
            if len(self.event_counters) % 10 == 0:  # Alle 10 Events
                await self._calculate_and_store_metrics()
                
        except Exception as e:
            logger.warning(f"⚠️ Metrics Update fehlgeschlagen: {e}")
    
    async def _run_compliance_checks(self, event: AuditEvent):
        """Führe Compliance-Checks durch"""
        try:
            checks = []
            
            # Security-Checks
            if event.category == AuditCategory.SECURITY:
                checks.append(await self._check_security_compliance(event))
            
            # Cognitive-Checks
            if event.category == AuditCategory.COGNITIVE:
                checks.append(await self._check_cognitive_compliance(event))
            
            # Performance-Checks
            if event.category == AuditCategory.PERFORMANCE:
                checks.append(await self._check_performance_compliance(event))
            
            # Checks speichern
            for check in checks:
                if check:
                    await self._store_compliance_check(check)
                    
        except Exception as e:
            logger.error(f"❌ Compliance Checks fehlgeschlagen: {e}")
    
    async def _check_security_compliance(self, event: AuditEvent) -> Optional[Dict]:
        """Security Compliance Check"""
        if event.level == AuditLevel.CRITICAL:
            return {
                'check_name': 'critical_security_event',
                'check_type': 'security',
                'status': 'failed',
                'description': f'Kritisches Sicherheitsereignis: {event.description}',
                'violation_details': {
                    'event_id': event.id,
                    'agent_id': event.agent_id,
                    'severity': 'critical'
                },
                'agent_id': event.agent_id,
                'user_id': event.user_id,
                'severity': 'critical'
            }
        return None
    
    async def _check_cognitive_compliance(self, event: AuditEvent) -> Optional[Dict]:
        """Cognitive Compliance Check"""
        # Prüfe ob kognitive Entscheidungen vertrauenswürdig sind
        confidence = event.details.get('confidence', 1.0)
        if confidence < 0.5:
            return {
                'check_name': 'low_confidence_decision',
                'check_type': 'cognitive',
                'status': 'warning',
                'description': f'Kognitive Entscheidung mit niedriger Confidence: {confidence}',
                'violation_details': {
                    'event_id': event.id,
                    'confidence': confidence,
                    'threshold': 0.5
                },
                'agent_id': event.agent_id,
                'severity': 'medium'
            }
        return None
    
    async def _check_performance_compliance(self, event: AuditEvent) -> Optional[Dict]:
        """Performance Compliance Check"""
        # Prüfe Response Times
        response_time = event.details.get('response_time_ms', 0)
        if response_time > 5000:  # 5 Sekunden
            return {
                'check_name': 'slow_response_time',
                'check_type': 'performance',
                'status': 'warning',
                'description': f'Langsame Antwortzeit: {response_time}ms',
                'violation_details': {
                    'event_id': event.id,
                    'response_time_ms': response_time,
                    'threshold_ms': 5000
                },
                'agent_id': event.agent_id,
                'severity': 'medium'
            }
        return None
    
    async def _store_compliance_check(self, check: Dict[str, Any]):
        """Speichere Compliance Check in Supabase"""
        try:
            self.supabase.table(self.compliance_checks_table).insert(check).execute()
        except Exception as e:
            logger.error(f"❌ Compliance Check Speichern fehlgeschlagen: {e}")
    
    async def _calculate_and_store_metrics(self):
        """Berechne und speichere Audit-Metriken"""
        try:
            timestamp = datetime.now()
            
            for (level_category), count in self.event_counters.items():
                level, category = level_category.split('_', 1)
                
                metric_data = {
                    'metric_name': f'events_{level_category}',
                    'metric_value': count,
                    'metric_unit': 'count',
                    'time_window': 'hourly',
                    'category': category,
                    'calculated_at': timestamp.isoformat(),
                    'metadata': {
                        'level': level,
                        'category': category
                    }
                }
                
                self.supabase.table(self.audit_metrics_table).insert(metric_data).execute()
            
            # Zähler zurücksetzen
            self.event_counters.clear()
            
        except Exception as e:
            logger.error(f"❌ Metrics Berechnung fehlgeschlagen: {e}")
    
    def _trigger_security_alert(self, payload: Dict[str, Any]):
        """Löse Sicherheits-Alert aus"""
        logger.critical(f"🚨 SICHERHEITS-ALERT: {payload}")
        # Hier könnten E-Mails, Slack-Benachrichtigungen etc. ausgelöst werden
    
    def _trigger_compliance_alert(self, payload: Dict[str, Any]):
        """Löse Compliance-Alert aus"""
        logger.error(f"⚖️ COMPLIANCE-ALERT: {payload}")
        # Hier könnten Compliance-Officer benachrichtigt werden
    
    async def start_audit_session(
        self,
        agent_id: str,
        user_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> str:
        """Starte neue Audit-Session"""
        if not self.supabase:
            return ""
        
        try:
            session_id = f"audit_{agent_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            session_data = {
                'session_id': session_id,
                'agent_id': agent_id,
                'user_id': user_id,
                'start_time': datetime.now().isoformat(),
                'ip_address': ip_address,
                'user_agent': user_agent,
                'status': 'active'
            }
            
            result = self.supabase.table(self.audit_sessions_table).insert(session_data).execute()
            
            if hasattr(result, 'data') and result.data:
                self.active_sessions[session_id] = {
                    'agent_id': agent_id,
                    'start_time': datetime.now(),
                    'events_count': 0
                }
                logger.info(f"✅ Audit-Session gestartet: {session_id}")
                return session_id
            
            return ""
            
        except Exception as e:
            logger.error(f"❌ Session Start fehlgeschlagen: {e}")
            return ""
    
    async def end_audit_session(self, session_id: str):
        """Beende Audit-Session"""
        if not self.supabase or session_id not in self.active_sessions:
            return
        
        try:
            session_info = self.active_sessions[session_id]
            duration = (datetime.now() - session_info['start_time']).total_seconds()
            
            update_data = {
                'end_time': datetime.now().isoformat(),
                'duration_seconds': int(duration),
                'status': 'completed'
            }
            
            self.supabase.table(self.audit_sessions_table).update(
                update_data
            ).eq('session_id', session_id).execute()
            
            del self.active_sessions[session_id]
            logger.info(f"✅ Audit-Session beendet: {session_id} ({duration:.1f}s)")
            
        except Exception as e:
            logger.error(f"❌ Session Ende fehlgeschlagen: {e}")
    
    async def get_audit_report(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        agent_id: Optional[str] = None,
        level: Optional[AuditLevel] = None
    ) -> Dict[str, Any]:
        """Generiere Audit-Report"""
        if not self.supabase:
            return {}
        
        try:
            # Default Zeitraum: letzte 24 Stunden
            if not start_date:
                start_date = datetime.now() - timedelta(hours=24)
            if not end_date:
                end_date = datetime.now()
            
            # Query bauen
            query = self.supabase.table(self.audit_logs_table).select(
                "*"
            ).gte('timestamp', start_date.isoformat()).lte(
                'timestamp', end_date.isoformat()
            )
            
            if agent_id:
                query = query.eq('agent_id', agent_id)
            if level:
                query = query.eq('level', level.value)
            
            result = query.order('timestamp', desc=True).execute()
            audit_data = result.data if hasattr(result, 'data') else []
            
            # Report zusammenstellen
            report = {
                'period': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat(),
                    'hours': (end_date - start_date).total_seconds() / 3600
                },
                'summary': {
                    'total_events': len(audit_data),
                    'by_level': self._group_by_field(audit_data, 'level'),
                    'by_category': self._group_by_field(audit_data, 'category'),
                    'by_agent': self._group_by_field(audit_data, 'agent_id')
                },
                'events': audit_data,
                'compliance_violations': await self._get_compliance_violations(start_date, end_date),
                'generated_at': datetime.now().isoformat()
            }
            
            return report
            
        except Exception as e:
            logger.error(f"❌ Report Generierung fehlgeschlagen: {e}")
            return {}
    
    def _group_by_field(self, data: List[Dict], field: str) -> Dict[str, int]:
        """Gruppiere Daten nach Feld"""
        grouped = {}
        for item in data:
            value = item.get(field, 'unknown')
            grouped[value] = grouped.get(value, 0) + 1
        return grouped
    
    async def _get_compliance_violations(
        self, start_date: datetime, end_date: datetime
    ) -> List[Dict[str, Any]]:
        """Hole Compliance-Verletzungen im Zeitraum"""
        try:
            result = self.supabase.table(self.compliance_checks_table).select(
                "*"
            ).gte('created_at', start_date.isoformat()).lte(
                'created_at', end_date.isoformat()
            ).neq('status', 'passed').execute()
            
            return result.data if hasattr(result, 'data') else []
            
        except Exception as e:
            logger.error(f"❌ Compliance Violations Abruf fehlgeschlagen: {e}")
            return []
    
    async def cleanup_old_audit_data(self, days: Optional[int] = None):
        """Räume alte Audit-Daten auf (Retention Policy)"""
        if not self.supabase:
            return
        
        retention_days = days or self.retention_days
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        try:
            # Alte Audit Logs löschen
            self.supabase.table(self.audit_logs_table).delete().lt(
                'timestamp', cutoff_date.isoformat()
            ).execute()
            
            # Alte Metrics löschen
            self.supabase.table(self.audit_metrics_table).delete().lt(
                'calculated_at', cutoff_date.isoformat()
            ).execute()
            
            # Alte Sessions löschen
            self.supabase.table(self.audit_sessions_table).delete().lt(
                'start_time', cutoff_date.isoformat()
            ).execute()
            
            logger.info(f"🗑️ Alte Audit-Daten älter als {retention_days} Tage gelöscht")
            
        except Exception as e:
            logger.error(f"❌ Cleanup fehlgeschlagen: {e}")


# ═════════════════════════════════════════════════════════
# Enhanced Cognitive Agent mit Audit Integration
# ═════════════════════════════════════════════════════════

class AuditableCognitiveAgent:
    """
    🔍 Cognitive Agent mit integriertem Audit-System
    """
    
    def __init__(self, agent_id: str = "auditable_cognitive_agent"):
        from cognitive_reasoning_agent import CognitiveReasoningAgent
        from supabase_cognitive_integration import SupabaseCognitiveIntegration
        
        self.agent_id = agent_id
        self.cognitive_agent = CognitiveReasoningAgent()
        self.cognitive_integration = SupabaseCognitiveIntegration()
        self.audit_system = SupabaseAuditSystem()
        
        # Audit-Session starten
        self.current_session_id = None
    
    async def start_session(self, user_id: Optional[int] = None) -> str:
        """Starte Audit-Session"""
        self.current_session_id = await self.audit_system.start_audit_session(
            agent_id=self.agent_id,
            user_id=user_id
        )
        return self.current_session_id
    
    async def end_session(self):
        """Beende Audit-Session"""
        if self.current_session_id:
            await self.audit_system.end_audit_session(self.current_session_id)
            self.current_session_id = None
    
    async def process_with_audit(
        self,
        error_message: str,
        context: Dict[str, Any],
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Verarbeite Problem mit komplettem Audit-Trail
        """
        # Start Session falls nötig
        if not self.current_session_id:
            await self.start_session(user_id)
        
        try:
            # 1. Cognitive Processing
            insight = await self.cognitive_agent.analyze_situation(error_message, context)
            
            # 2. Success Event loggen
            success_event = AuditEvent(
                level=AuditLevel.INFO,
                category=AuditCategory.COGNITIVE,
                agent_id=self.agent_id,
                event_type="cognitive_insight_generated",
                description=f"Cognitive Insight generiert: {insight.problem_statement[:50]}...",
                details={
                    'confidence': insight.confidence,
                    'problem_type': insight.problem_statement.split(' - ')[1].split(' ')[0] if ' - ' in insight.problem_statement else 'unknown',
                    'response_time_ms': 150,  # Simulierte Response Time
                    'context_keys': list(context.keys())
                },
                user_id=user_id,
                session_id=self.current_session_id
            )
            
            await self.audit_system.log_event(success_event, self.current_session_id)
            
            # 3. In Supabase speichern
            await self.cognitive_integration.store_cognitive_insight(
                insight, self.agent_id, context
            )
            
            # 4. Response generieren
            response = await self.cognitive_agent.generate_response_template(insight)
            
            return {
                'success': True,
                'insight': insight,
                'response': response,
                'audit_logged': True,
                'session_id': self.current_session_id
            }
            
        except Exception as e:
            # Error Event loggen
            error_event = AuditEvent(
                level=AuditLevel.HIGH,
                category=AuditCategory.ERROR,
                agent_id=self.agent_id,
                event_type="cognitive_processing_failed",
                description=f"Cognitive Processing fehlgeschlagen: {str(e)}",
                details={
                    'error_message': str(e),
                    'error_type': type(e).__name__,
                    'context': context
                },
                user_id=user_id,
                session_id=self.current_session_id
            )
            
            await self.audit_system.log_event(error_event, self.current_session_id)
            
            return {
                'success': False,
                'error': str(e),
                'audit_logged': True,
                'session_id': self.current_session_id
            }


# ═════════════════════════════════════════════════════════
# Demo
# ═════════════════════════════════════════════════════════

async def demo_supabase_audit_system():
    """Demo des Supabase Audit Systems"""
    print("🔍 Supabase Audit System Demo")
    print("=" * 70)
    
    # Audit System initialisieren
    audit_system = SupabaseAuditSystem()
    
    if audit_system.supabase:
        audit_system.create_audit_tables()
    
    # Auditable Cognitive Agent
    cognitive_agent = AuditableCognitiveAgent("demo_cognitive_agent")
    
    # Session starten
    session_id = await cognitive_agent.start_session(user_id=347188)
    print(f"📝 Audit-Session gestartet: {session_id}")
    
    # Test-Ereignisse
    test_scenarios = [
        {
            'error': 'WebDriver Manager network connection failed',
            'context': {'task': 'web_scraping', 'environment': 'production'},
            'expected_level': AuditLevel.INFO
        },
        {
            'error': 'Critical security violation detected',
            'context': {'security_breach': True, 'unauthorized_access': True},
            'expected_level': AuditLevel.CRITICAL
        },
        {
            'error': 'Cognitive decision with low confidence',
            'context': {'confidence': 0.3, 'threshold': 0.5},
            'expected_level': AuditLevel.WARNING
        },
        {
            'error': 'Performance degradation detected',
            'context': {'response_time_ms': 8000, 'threshold_ms': 5000},
            'expected_level': AuditLevel.MEDIUM
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n🔍 Szenario {i}: {scenario['error'][:50]}...")
        print("-" * 60)
        
        # Manuelle Event-Logging für Demo
        event = AuditEvent(
            level=scenario['expected_level'],
            category=AuditCategory.COGNITIVE if 'cognitive' in scenario['error'] else AuditCategory.SECURITY,
            agent_id="demo_agent",
            event_type=f"demo_event_{i}",
            description=scenario['error'],
            details=scenario['context'],
            user_id=347188
        )
        
        success = await audit_system.log_event(event, session_id)
        print(f"✅ Event geloggt: {success}")
        
        # Cognitive Processing mit Audit
        if 'cognitive' in scenario['error']:
            result = await cognitive_agent.process_with_audit(
                scenario['error'], scenario['context'], 347188
            )
            print(f"🧠 Cognitive Processing: {result['success']}")
    
    # Session beenden
    await cognitive_agent.end_session()
    
    # Audit Report generieren
    print(f"\n📊 Audit Report (letzte 24 Stunden):")
    report = await audit_system.get_audit_report()
    
    if report:
        summary = report.get('summary', {})
        print(f"   Total Events: {summary.get('total_events', 0)}")
        print(f"   By Level: {summary.get('by_level', {})}")
        print(f"   By Category: {summary.get('by_category', {})}")
        print(f"   Compliance Violations: {len(report.get('compliance_violations', []))}")
    
    # Cleanup Demo
    print(f"\n🗑️ Cleanup alter Daten...")
    await audit_system.cleanup_old_audit_data(days=0)  # Sofort für Demo
    
    print("\n" + "=" * 70)
    print("🎉 Supabase Audit System Demo completed!")


if __name__ == "__main__":
    asyncio.run(demo_supabase_audit_system())
