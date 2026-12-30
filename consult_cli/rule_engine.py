"""
Rule Engine - Zentralisierte Rules und dezentralisiertes Enforcement
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from enum import Enum


class RuleCategory(Enum):
    """Rule Kategorien"""
    SECURITY = "security"
    PRIVACY = "privacy"
    MILITARY_GRADE = "military_grade"
    BANKING_COMPLIANCE = "banking_compliance"
    PERFORMANCE = "performance"


class RiskLevel(Enum):
    """Risk Level für Actions"""
    CRITICAL = "critical"      # Erfordert Human Approval
    HIGH = "high"             # Auto + Monitoring
    MEDIUM = "medium"         # Auto mit Logging
    LOW = "low"               # Vollautomatisch


class RuleEngine:
    """
    Zentralisierte Rules Definition und Enforcement
    """
    
    def __init__(self):
        self.rules = self._load_rules()
        self.thresholds = self._load_thresholds()
        self.audit_log = []
        
        print("✅ Rule Engine initialisiert")
        print(f"   📋 {len(self.rules)} Rules geladen")
        print(f"   🎯 {len(self.thresholds)} Thresholds geladen")
    
    def _load_rules(self) -> Dict[str, List[Dict]]:
        """Lade zentralisierte Rules"""
        return {
            "security": [
                {
                    "id": "SEC001",
                    "name": "No Hardcoded Secrets",
                    "description": "Keine hardcoded API Keys oder Passwörter",
                    "pattern": r"(api_key|password|secret)\s*=\s*['\"][^'\"]+['\"]",
                    "severity": "critical",
                    "action": "block"
                },
                {
                    "id": "SEC002",
                    "name": "SQL Injection Prevention",
                    "description": "Keine direkten SQL Queries ohne Parameterisierung",
                    "pattern": r"execute\s*\(\s*['\"]SELECT",
                    "severity": "critical",
                    "action": "block"
                },
                {
                    "id": "SEC003",
                    "name": "Authentication Required",
                    "description": "Authentication für alle sensitiven Endpoints",
                    "pattern": r"@route.*sensitive",
                    "severity": "high",
                    "action": "warn"
                }
            ],
            "privacy": [
                {
                    "id": "PRV001",
                    "name": "PII Protection",
                    "description": "Persönliche Daten müssen verschlüsselt gespeichert werden",
                    "pattern": r"(email|phone|ssn)\s*=\s*",
                    "severity": "critical",
                    "action": "block"
                },
                {
                    "id": "PRV002",
                    "name": "Data Minimization",
                    "description": "Nur notwendige Daten sammeln",
                    "pattern": r"collect.*all.*data",
                    "severity": "medium",
                    "action": "warn"
                }
            ],
            "military_grade": [
                {
                    "id": "MIL001",
                    "name": "Redundancy Required",
                    "description": "Kritische Systeme müssen Redundanz haben",
                    "pattern": r"single.*point.*failure",
                    "severity": "high",
                    "action": "warn"
                },
                {
                    "id": "MIL002",
                    "name": "Comprehensive Testing",
                    "description": "Alle Änderungen benötigen Tests",
                    "pattern": r"deploy.*without.*test",
                    "severity": "high",
                    "action": "block"
                }
            ],
            "banking_compliance": [
                {
                    "id": "BNK001",
                    "name": "Audit Trail Required",
                    "description": "Alle finanziellen Transaktionen müssen geloggt werden",
                    "pattern": r"transaction.*without.*log",
                    "severity": "critical",
                    "action": "block"
                },
                {
                    "id": "BNK002",
                    "name": "SOC2 Compliance",
                    "description": "Security Controls müssen implementiert sein",
                    "pattern": r"production.*without.*security",
                    "severity": "critical",
                    "action": "block"
                }
            ]
        }
    
    def _load_thresholds(self) -> Dict[str, Any]:
        """Lade Risk Thresholds"""
        return {
            "critical": {
                "requires_human_approval": True,
                "requires_documentation": True,
                "requires_testing": True,
                "max_execution_time": 0  # Keine automatische Execution
            },
            "high": {
                "requires_human_approval": False,
                "requires_monitoring": True,
                "requires_documentation": True,
                "requires_testing": True,
                "max_execution_time": 300  # 5 Minuten
            },
            "medium": {
                "requires_human_approval": False,
                "requires_monitoring": False,
                "requires_documentation": False,
                "requires_testing": False,
                "requires_logging": True,
                "max_execution_time": 600  # 10 Minuten
            },
            "low": {
                "requires_human_approval": False,
                "requires_monitoring": False,
                "requires_documentation": False,
                "requires_testing": False,
                "requires_logging": True,
                "max_execution_time": 1800  # 30 Minuten
            }
        }
    
    def validate_request(
        self,
        user_request: str,
        classification: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validiere Request gegen alle Rules
        
        Args:
            user_request: User Request
            classification: Request Classification
            context: Memory Context
            
        Returns:
            Dict mit Validation Ergebnis
        """
        violations = []
        warnings = []
        
        # Check alle Rules
        for category, rules in self.rules.items():
            for rule in rules:
                violation = self._check_rule(user_request, rule)
                if violation:
                    if rule["severity"] == "critical":
                        violations.append({
                            "rule_id": rule["id"],
                            "rule_name": rule["name"],
                            "category": category,
                            "severity": rule["severity"],
                            "action": rule["action"],
                            "description": rule["description"]
                        })
                    else:
                        warnings.append({
                            "rule_id": rule["id"],
                            "rule_name": rule["name"],
                            "category": category,
                            "severity": rule["severity"],
                            "action": rule["action"],
                            "description": rule["description"]
                        })
        
        # Bestimme Risk Level
        risk_level = self._determine_risk_level(classification, violations, warnings)
        
        # Log Validation
        self._log_validation(user_request, violations, warnings, risk_level)
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "warnings": warnings,
            "risk_level": risk_level.value,
            "thresholds": self.thresholds[risk_level.value]
        }
    
    def _check_rule(self, user_request: str, rule: Dict[str, Any]) -> bool:
        """Prüfe einzelne Rule"""
        import re
        pattern = rule.get("pattern", "")
        if pattern:
            return bool(re.search(pattern, user_request, re.IGNORECASE))
        return False
    
    def _determine_risk_level(
        self,
        classification: Dict[str, Any],
        violations: List[Dict],
        warnings: List[Dict]
    ) -> RiskLevel:
        """Bestimme Risk Level"""
        # Critical Violations → Critical Risk
        if any(v["severity"] == "critical" for v in violations):
            return RiskLevel.CRITICAL
        
        # High Priority Requests → High Risk
        if classification.get("priority") == "high":
            return RiskLevel.HIGH
        
        # Strategic Requests → High Risk
        if classification.get("type") == "strategic":
            return RiskLevel.HIGH
        
        # High Severity Warnings → Medium Risk
        if any(w["severity"] == "high" for w in warnings):
            return RiskLevel.MEDIUM
        
        # Default: Medium Risk
        return RiskLevel.MEDIUM
    
    def _log_validation(
        self,
        user_request: str,
        violations: List[Dict],
        warnings: List[Dict],
        risk_level: RiskLevel
    ):
        """Logge Validation für Audit Trail"""
        from datetime import datetime
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "request": user_request[:100],  # Truncate für Log
            "violations_count": len(violations),
            "warnings_count": len(warnings),
            "risk_level": risk_level.value,
            "compliant": len(violations) == 0
        }
        
        self.audit_log.append(log_entry)
    
    def get_audit_log(self, limit: int = 50) -> List[Dict]:
        """Gibt Audit Log zurück"""
        return self.audit_log[-limit:]
    
    def get_rule_summary(self) -> Dict[str, Any]:
        """Gibt Summary über Rules zurück"""
        summary = {
            "total_rules": sum(len(rules) for rules in self.rules.values()),
            "by_category": {
                category: len(rules) for category, rules in self.rules.items()
            },
            "by_severity": {
                "critical": sum(1 for rules in self.rules.values() for r in rules if r["severity"] == "critical"),
                "high": sum(1 for rules in self.rules.values() for r in rules if r["severity"] == "high"),
                "medium": sum(1 for rules in self.rules.values() for r in rules if r["severity"] == "medium")
            }
        }
        return summary
