#!/usr/bin/env python3
"""
Error Detection & Alerting System - Proaktive Fehlererkennung und Benachrichtigung
"""

import json
import sqlite3
import smtplib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import uuid
import traceback

class ErrorDetectionAlerting:
    """Proaktives Error Detection & Alerting System"""
    
    def __init__(self):
        self.name = "Error Detection & Alerting System"
        self.db_path = "data/error_alerts.db"
        self.alert_thresholds = {
            "critical": 1,      # Immediate alert
            "high": 3,          # Alert after 3 occurrences
            "medium": 5,        # Alert after 5 occurrences  
            "low": 10          # Alert after 10 occurrences
        }
        self._init_database()
        
    def _init_database(self):
        """Initialisiert die Error Alert Database"""
        
        Path("data").mkdir(exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Error patterns table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS error_patterns (
                id TEXT PRIMARY KEY,
                pattern_hash TEXT UNIQUE,
                error_type TEXT NOT NULL,
                error_message TEXT NOT NULL,
                dashboard TEXT,
                file_path TEXT,
                line_number INTEGER,
                stack_trace TEXT,
                first_occurrence TEXT NOT NULL,
                last_occurrence TEXT NOT NULL,
                occurrence_count INTEGER DEFAULT 1,
                severity TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'active',
                alert_sent BOOLEAN DEFAULT FALSE
            )
        """)
        
        # Alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id TEXT PRIMARY KEY,
                error_pattern_id TEXT,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                dashboard TEXT,
                timestamp TEXT NOT NULL,
                acknowledged BOOLEAN DEFAULT FALSE,
                resolved_at TEXT,
                resolution_notes TEXT
            )
        """)
        
        # Alert subscriptions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alert_subscriptions (
                id TEXT PRIMARY KEY,
                dashboard TEXT,
                severity TEXT,
                notification_method TEXT,
                recipient TEXT,
                active BOOLEAN DEFAULT TRUE
            )
        """)
        
        conn.commit()
        conn.close()
    
    def detect_error(self, error: Exception, dashboard: str = None, 
                    context: Dict[str, Any] = None) -> str:
        """Erkennt und kategorisiert einen Fehler"""
        
        error_info = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "dashboard": dashboard,
            "file_path": context.get("file_path") if context else None,
            "line_number": context.get("line_number") if context else None,
            "stack_trace": traceback.format_exc(),
            "timestamp": datetime.now().isoformat()
        }
        
        # Create pattern hash
        pattern_hash = self._create_pattern_hash(error_info)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if pattern already exists
        cursor.execute("""
            SELECT id, occurrence_count, alert_sent FROM error_patterns 
            WHERE pattern_hash = ?
        """, (pattern_hash,))
        
        existing = cursor.fetchone()
        
        if existing:
            # Update existing pattern
            pattern_id, count, alert_sent = existing
            cursor.execute("""
                UPDATE error_patterns 
                SET occurrence_count = occurrence_count + 1,
                    last_occurrence = ?,
                    alert_sent = ?
                WHERE id = ?
            """, (error_info["timestamp"], False, pattern_id))
            
            # Check if alert should be sent
            new_count = count + 1
            severity = self._determine_severity(error_info["error_type"])
            threshold = self.alert_thresholds.get(severity, 5)
            
            if new_count >= threshold and not alert_sent:
                self._send_alert(pattern_id, error_info, severity)
                cursor.execute("""
                    UPDATE error_patterns 
                    SET alert_sent = TRUE 
                    WHERE id = ?
                """, (pattern_id,))
        else:
            # Create new pattern
            pattern_id = str(uuid.uuid4())
            severity = self._determine_severity(error_info["error_type"])
            
            cursor.execute("""
                INSERT INTO error_patterns
                (id, pattern_hash, error_type, error_message, dashboard, file_path, 
                 line_number, stack_trace, first_occurrence, last_occurrence, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                pattern_id, pattern_hash, error_info["error_type"], 
                error_info["error_message"], dashboard, error_info["file_path"],
                error_info["line_number"], error_info["stack_trace"],
                error_info["timestamp"], error_info["timestamp"], severity
            ))
            
            # Send immediate alert for critical errors
            if severity == "critical":
                self._send_alert(pattern_id, error_info, severity)
                cursor.execute("""
                    UPDATE error_patterns 
                    SET alert_sent = TRUE 
                    WHERE id = ?
                """, (pattern_id,))
        
        conn.commit()
        conn.close()
        
        return pattern_id
    
    def _create_pattern_hash(self, error_info: Dict[str, Any]) -> str:
        """Erstellt einen Hash für das Fehlermuster"""
        
        # Create hash based on error type, message, and location
        pattern_data = f"{error_info['error_type']}:{error_info['error_message']}:{error_info.get('file_path', '')}:{error_info.get('line_number', '')}"
        return str(hash(pattern_data))
    
    def _determine_severity(self, error_type: str) -> str:
        """Bestimmt die Schwere des Fehlers"""
        
        severity_mapping = {
            "SyntaxError": "critical",
            "ImportError": "critical", 
            "NameError": "high",
            "TypeError": "high",
            "ValueError": "medium",
            "KeyError": "medium",
            "AttributeError": "medium",
            "FileNotFoundError": "low",
            "PermissionError": "medium"
        }
        
        return severity_mapping.get(error_type, "medium")
    
    def _send_alert(self, pattern_id: str, error_info: Dict[str, Any], severity: str):
        """Sendet eine Alert-Benachrichtigung"""
        
        alert_id = str(uuid.uuid4())
        
        # Create alert message
        message = f"""
ALERT: {severity.upper()} ERROR DETECTED

Dashboard: {error_info.get('dashboard', 'Unknown')}
Error Type: {error_info['error_type']}
Error Message: {error_info['error_message']}
File: {error_info.get('file_path', 'Unknown')}
Line: {error_info.get('line_number', 'Unknown')}
Time: {error_info['timestamp']}

Stack Trace:
{error_info['stack_trace'][:500]}...
"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO alerts
            (id, error_pattern_id, alert_type, severity, message, dashboard, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            alert_id, pattern_id, "error_detection", severity, 
            message, error_info.get('dashboard'), datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        # Log alert
        self._log_alert(alert_id, severity, message)
    
    def _log_alert(self, alert_id: str, severity: str, message: str):
        """Loggt die Alert-Benachrichtigung"""
        
        log_entry = {
            "alert_id": alert_id,
            "severity": severity,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        
        # Save to alert log file
        log_file = Path("data/alerts.log")
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        print(f"ALERT SENT: {severity.upper()} - {alert_id}")
    
    def get_error_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Gibt eine Zusammenfassung der Fehler zurück"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        # Error patterns summary
        cursor.execute("""
            SELECT error_type, COUNT(*) as count, severity, dashboard
            FROM error_patterns 
            WHERE first_occurrence > ?
            GROUP BY error_type, severity, dashboard
            ORDER BY count DESC
        """, (cutoff_time,))
        
        error_summary = cursor.fetchall()
        
        # Active alerts
        cursor.execute("""
            SELECT severity, COUNT(*) as count
            FROM alerts 
            WHERE timestamp > ? AND acknowledged = FALSE
            GROUP BY severity
        """, (cutoff_time,))
        
        active_alerts = cursor.fetchall()
        
        # Top error patterns
        cursor.execute("""
            SELECT error_message, occurrence_count, dashboard, severity
            FROM error_patterns 
            WHERE first_occurrence > ?
            ORDER BY occurrence_count DESC
            LIMIT 10
        """, (cutoff_time,))
        
        top_patterns = cursor.fetchall()
        
        conn.close()
        
        return {
            "period": f"Last {hours} hours",
            "timestamp": datetime.now().isoformat(),
            "error_summary": [
                {
                    "error_type": row[0],
                    "count": row[1],
                    "severity": row[2],
                    "dashboard": row[3]
                }
                for row in error_summary
            ],
            "active_alerts": [
                {
                    "severity": row[0],
                    "count": row[1]
                }
                for row in active_alerts
            ],
            "top_patterns": [
                {
                    "message": row[0][:100] + "..." if len(row[0]) > 100 else row[0],
                    "count": row[1],
                    "dashboard": row[2],
                    "severity": row[3]
                }
                for row in top_patterns
            ]
        }
    
    def get_alert_statistics(self) -> Dict[str, Any]:
        """Gibt Alert-Statistiken zurück"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total alerts
        cursor.execute("SELECT COUNT(*) FROM alerts")
        total_alerts = cursor.fetchone()[0]
        
        # Alerts by severity
        cursor.execute("""
            SELECT severity, COUNT(*) 
            FROM alerts 
            GROUP BY severity
        """)
        alerts_by_severity = dict(cursor.fetchall())
        
        # Unacknowledged alerts
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE acknowledged = FALSE")
        unacknowledged = cursor.fetchone()[0]
        
        # Resolution rate
        cursor.execute("""
            SELECT COUNT(*) FROM alerts 
            WHERE resolved_at IS NOT NULL
        """)
        resolved = cursor.fetchone()[0]
        
        resolution_rate = (resolved / total_alerts * 100) if total_alerts > 0 else 0
        
        conn.close()
        
        return {
            "total_alerts": total_alerts,
            "alerts_by_severity": alerts_by_severity,
            "unacknowledged_alerts": unacknowledged,
            "resolved_alerts": resolved,
            "resolution_rate": round(resolution_rate, 2)
        }
    
    def create_sample_errors(self):
        """Erstellt Beispiele zum Testen"""
        
        sample_errors = [
            (NameError("name 'masterschool_data' is not defined"), 
             "enhanced_masterschool_dashboard.py", {"line_number": 319}),
            
            (ImportError("No module named 'streamlit'"), 
             "feedback_dashboard.py", {"line_number": 1}),
            
            (ValueError("Cannot accept list of column references"), 
             "feedback_dashboard.py", {"line_number": 211}),
            
            (AttributeError("'SommelierRecommendations' object has no attribute 'get_recommendation_summary'"),
             "pages/supervisor_dashboard.py", {"line_number": 150}),
            
            (FileNotFoundError("No such file: 'data/feedback_data.json'"),
             "feedback_dashboard.py", {"line_number": 45})
        ]
        
        for error, dashboard, context in sample_errors:
            self.detect_error(error, dashboard, context)
    
    def generate_error_trends(self) -> Dict[str, Any]:
        """Generiert Fehler-Trends"""
        
        summary = self.get_error_summary()
        stats = self.get_alert_statistics()
        
        trends = {
            "error_trend": "increasing" if len(summary["error_summary"]) > 5 else "stable",
            "alert_trend": "high" if stats["unacknowledged_alerts"] > 3 else "normal",
            "severity_distribution": stats["alerts_by_severity"],
            "resolution_efficiency": "good" if stats["resolution_rate"] > 80 else "needs_improvement"
        }
        
        return trends

def main():
    """Führt das Error Detection & Alerting System durch"""
    
    print("=== ERROR DETECTION & ALERTING SYSTEM ===")
    print("Proaktive Fehlererkennung und Benachrichtigung")
    print()
    
    alerting = ErrorDetectionAlerting()
    
    # Create sample errors
    print("Erstelle Beispielfehler...")
    alerting.create_sample_errors()
    
    # Get error summary
    summary = alerting.get_error_summary()
    print(f"Error Period: {summary['period']}")
    print()
    
    # Show error summary
    print("ERROR SUMMARY:")
    for error in summary["error_summary"]:
        severity_emoji = " " if error["severity"] == "critical" else " " if error["severity"] == "high" else " "
        print(f"{severity_emoji} {error['error_type']}: {error['count']} occurrences")
        print(f"   Dashboard: {error['dashboard']}")
        print(f"   Severity: {error['severity']}")
    print()
    
    # Show active alerts
    if summary["active_alerts"]:
        print("ACTIVE ALERTS:")
        for alert in summary["active_alerts"]:
            emoji = " " if alert["severity"] == "critical" else " " if alert["severity"] == "high" else " "
            print(f"{emoji} {alert['severity'].upper()}: {alert['count']} unacknowledged")
        print()
    
    # Show top patterns
    print("TOP ERROR PATTERNS:")
    for i, pattern in enumerate(summary["top_patterns"][:5], 1):
        print(f"{i}. {pattern['message']}")
        print(f"   Count: {pattern['count']} | Dashboard: {pattern['dashboard']} | Severity: {pattern['severity']}")
    print()
    
    # Show statistics
    stats = alerting.get_alert_statistics()
    print("ALERT STATISTICS:")
    print(f"  Total Alerts: {stats['total_alerts']}")
    print(f"  Unacknowledged: {stats['unacknowledged_alerts']}")
    print(f"  Resolved: {stats['resolved_alerts']}")
    print(f"  Resolution Rate: {stats['resolution_rate']}%")
    print()
    
    # Show trends
    trends = alerting.generate_error_trends()
    print("ERROR TRENDS:")
    print(f"  Error Trend: {trends['error_trend']}")
    print(f"  Alert Trend: {trends['alert_trend']}")
    print(f"  Resolution Efficiency: {trends['resolution_efficiency']}")
    print()
    
    print("=== ALERTING SYSTEM AKTIV ===")
    print("Fehler werden proaktiv erkannt und gemeldet!")
    print("Alerts werden gespeichert und können verfolgt werden.")

if __name__ == "__main__":
    main()
