#!/usr/bin/env python3
"""
🛡️ Military-Grade Validation System
Konkrete, quantifizierbare Validation-Regeln für Banking-Security
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import re

logger = logging.getLogger(__name__)

class ValidationLevel(Enum):
    """Validation-Level"""
    PASSED = "passed"
    WARNING = "warning"
    FAILED = "failed"
    QUESTIONABLE = "questionable"

class SecurityStandard(Enum):
    """Security Standards"""
    MILITARY_GRADE = "military_grade"
    BANKING_STANDARD = "banking_standard"
    ENTERPRISE = "enterprise"
    BASIC = "basic"

@dataclass
class ValidationRule:
    """Einzelne Validation-Regel"""
    name: str
    description: str
    standard: SecurityStandard
    validator: Callable[[Dict], bool]
    weight: float = 1.0
    critical: bool = False

@dataclass
class ValidationResult:
    """Ergebnis einer Validation"""
    rule_name: str
    passed: bool
    score: float
    details: str
    standard: SecurityStandard
    critical: bool

@dataclass
class ValidationReport:
    """Vollständiger Validation-Report"""
    overall_score: float
    overall_level: ValidationLevel
    passed_rules: int
    total_rules: int
    critical_failures: List[str]
    results: List[ValidationResult]
    recommendations: List[str]
    timestamp: str

class MilitaryGradeValidator:
    """
    Military-Grade Validator mit konkreten, quantifizierbaren Regeln
    """
    
    def __init__(self):
        self.validation_rules = self._initialize_validation_rules()
        self.banking_rules = self._initialize_banking_rules()
        self.enterprise_rules = self._initialize_enterprise_rules()
        
        logger.info(f"🛡️ Military-Grade Validator initialisiert mit {len(self.validation_rules)} Regeln")
    
    def _initialize_validation_rules(self) -> List[ValidationRule]:
        """Initialisiert Military-Grade Validation-Regeln"""
        
        rules = [
            # Encryption Standards
            ValidationRule(
                name="encryption_at_rest_aes256",
                description="Datenverschlüsselung im Ruhezustand mit AES-256",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("encryption_at_rest") == "AES-256" or 
                                 cfg.get("db_encryption") == "AES-256",
                weight=2.0,
                critical=True
            ),
            
            ValidationRule(
                name="encryption_in_transit_tls13",
                description="Verschlüsselung während Übertragung mit TLS 1.3+",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: self._check_tls_version(cfg.get("tls_version", "")),
                weight=2.0,
                critical=True
            ),
            
            # Authentication Standards
            ValidationRule(
                name="multi_factor_auth_required",
                description="Multi-Faktor-Authentifizierung erforderlich",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("auth_factors", 0) >= 2,
                weight=2.0,
                critical=True
            ),
            
            ValidationRule(
                name="hardware_token_support",
                description="Hardware-Token-Unterstützung verfügbar",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("hardware_tokens", False),
                weight=1.5,
                critical=False
            ),
            
            # Audit & Logging
            ValidationRule(
                name="immutable_audit_logging",
                description="Unveränderliche Audit-Logs (WORM Storage)",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("log_storage") == "WORM" or 
                                 cfg.get("audit_immutable", False),
                weight=1.5,
                critical=True
            ),
            
            ValidationRule(
                name="real_time_alerting",
                description="Echtzeit-Alerting für Security-Ereignisse",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("real_time_alerts", False),
                weight=1.0,
                critical=False
            ),
            
            # Network Security
            ValidationRule(
                name="zero_trust_architecture",
                description="Zero-Trust-Architektur implementiert",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("zero_trust", False),
                weight=1.5,
                critical=False
            ),
            
            ValidationRule(
                name="network_segmentation",
                description="Netzwerk-Segmentierung implementiert",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("network_segments", 0) >= 3,
                weight=1.0,
                critical=False
            ),
            
            # Compliance & Testing
            ValidationRule(
                name="regular_penetration_testing",
                description="Regelmäßige Penetration-Tests (≤ 90 Tage)",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: self._check_pen_test_freshness(cfg.get("last_pen_test_days")),
                weight=1.5,
                critical=True
            ),
            
            ValidationRule(
                name="compliance_certifications",
                description="Relevante Compliance-Zertifizierungen vorhanden",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: self._check_compliance_certs(cfg.get("compliance_certs", [])),
                weight=1.0,
                critical=False
            ),
            
            # Data Protection
            ValidationRule(
                name="data_classification_system",
                description="Data-Classification-System implementiert",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("data_classification", False),
                weight=1.0,
                critical=False
            ),
            
            ValidationRule(
                name="data_loss_prevention",
                description="Data-Loss-Prevention-System aktiv",
                standard=SecurityStandard.MILITARY_GRADE,
                validator=lambda cfg: cfg.get("dlp_enabled", False),
                weight=1.0,
                critical=False
            )
        ]
        
        return rules
    
    def _initialize_banking_rules(self) -> List[ValidationRule]:
        """Banking-spezifische Validation-Regeln"""
        
        return [
            ValidationRule(
                name="bait_compliance",
                description="BAIT (Bankaufsichtliche Anforderungen an die IT) Konformität",
                standard=SecurityStandard.BANKING_STANDARD,
                validator=lambda cfg: cfg.get("bait_compliant", False),
                weight=2.0,
                critical=True
            ),
            
            ValidationRule(
                name="marisk_compliance",
                description="MaRisk (Mindestanforderungen an das Risikomanagement) Konformität",
                standard=SecurityStandard.BANKING_STANDARD,
                validator=lambda cfg: cfg.get("marisk_compliant", False),
                weight=2.0,
                critical=True
            ),
            
            ValidationRule(
                name="transaction_monitoring",
                description="Transaktions-Monitoring implementiert",
                standard=SecurityStandard.BANKING_STANDARD,
                validator=lambda cfg: cfg.get("transaction_monitoring", False),
                weight=1.5,
                critical=True
            ),
            
            ValidationRule(
                name="fraud_detection",
                description="Betrugserkennungs-System aktiv",
                standard=SecurityStandard.BANKING_STANDARD,
                validator=lambda cfg: cfg.get("fraud_detection", False),
                weight=1.5,
                critical=False
            ),
            
            ValidationRule(
                name="kyc_aml_processes",
                description="KYC/AML-Prozesse implementiert",
                standard=SecurityStandard.BANKING_STANDARD,
                validator=lambda cfg: cfg.get("kyc_aml", False),
                weight=1.0,
                critical=False
            )
        ]
    
    def _initialize_enterprise_rules(self) -> List[ValidationRule]:
        """Enterprise-spezifische Validation-Regeln"""
        
        return [
            ValidationRule(
                name="iso27001_certified",
                description="ISO 27001 Zertifizierung vorhanden",
                standard=SecurityStandard.ENTERPRISE,
                validator=lambda cfg: "ISO27001" in cfg.get("compliance_certs", []),
                weight=1.5,
                critical=False
            ),
            
            ValidationRule(
                name="gdpr_compliance",
                description="DSGVO-Konformität sichergestellt",
                standard=SecurityStandard.ENTERPRISE,
                validator=lambda cfg: cfg.get("gdpr_compliant", False),
                weight=1.0,
                critical=False
            ),
            
            ValidationRule(
                name="backup_disaster_recovery",
                description="Backup & Disaster-Recovery-Plan vorhanden",
                standard=SecurityStandard.ENTERPRISE,
                validator=lambda cfg: cfg.get("backup_dr", False),
                weight=1.0,
                critical=False
            )
        ]
    
    def _check_tls_version(self, tls_version: str) -> bool:
        """Prüft TLS-Version"""
        if not tls_version:
            return False
        
        # Akzeptierte TLS-Versionen
        accepted_versions = ["1.3", "TLS 1.3", "TLSv1.3"]
        return any(version in tls_version for version in accepted_versions)
    
    def _check_pen_test_freshness(self, last_pen_test_days: Optional[int]) -> bool:
        """Prüft Frische des letzten Penetration-Tests"""
        if last_pen_test_days is None:
            return False
        
        return last_pen_test_days <= 90
    
    def _check_compliance_certs(self, certs: List[str]) -> bool:
        """Prüft Compliance-Zertifizierungen"""
        if not certs:
            return False
        
        # Akzeptierte Zertifizierungen
        accepted_certs = [
            "ISO27001", "SOC2", "PCI-DSS", "BAIT", "MaRisk", 
            "GDPR", "CCPA", "HIPAA", "FedRAMP"
        ]
        
        return any(cert in accepted_certs for cert in certs)
    
    def validate_configuration(self, config: Dict, 
                             required_standard: SecurityStandard = SecurityStandard.MILITARY_GRADE) -> ValidationReport:
        """
        Validiert Konfiguration gegen gewählten Standard
        """
        
        # Regeln basierend auf Standard auswählen
        if required_standard == SecurityStandard.MILITARY_GRADE:
            applicable_rules = self.validation_rules + self.banking_rules + self.enterprise_rules
        elif required_standard == SecurityStandard.BANKING_STANDARD:
            applicable_rules = self.banking_rules + self.enterprise_rules
        elif required_standard == SecurityStandard.ENTERPRISE:
            applicable_rules = self.enterprise_rules
        else:
            applicable_rules = []
        
        # Validation durchführen
        results = []
        total_weight = 0.0
        achieved_weight = 0.0
        critical_failures = []
        
        for rule in applicable_rules:
            try:
                passed = rule.validator(config)
                score = rule.weight if passed else 0.0
                
                result = ValidationResult(
                    rule_name=rule.name,
                    passed=passed,
                    score=score,
                    details=self._generate_rule_details(rule, passed, config),
                    standard=rule.standard,
                    critical=rule.critical
                )
                
                results.append(result)
                
                total_weight += rule.weight
                achieved_weight += score
                
                if not passed and rule.critical:
                    critical_failures.append(rule.name)
                    
            except Exception as e:
                logger.error(f"❌ Validation-Regel {rule.name} fehlgeschlagen: {e}")
                # Bei Fehler: als fehlgeschlagen werten
                results.append(ValidationResult(
                    rule_name=rule.name,
                    passed=False,
                    score=0.0,
                    details=f"Validation-Fehler: {str(e)}",
                    standard=rule.standard,
                    critical=rule.critical
                ))
                
                total_weight += rule.weight
                if rule.critical:
                    critical_failures.append(rule.name)
        
        # Overall Score berechnen
        overall_score = achieved_weight / total_weight if total_weight > 0 else 0.0
        
        # Overall Level bestimmen
        overall_level = self._determine_validation_level(overall_score, critical_failures, required_standard)
        
        # Recommendations generieren
        recommendations = self._generate_recommendations(results, critical_failures, required_standard)
        
        return ValidationReport(
            overall_score=round(overall_score, 3),
            overall_level=overall_level,
            passed_rules=len([r for r in results if r.passed]),
            total_rules=len(results),
            critical_failures=critical_failures,
            results=results,
            recommendations=recommendations,
            timestamp=datetime.now().isoformat()
        )
    
    def _generate_rule_details(self, rule: ValidationRule, passed: bool, config: Dict) -> str:
        """Generiert detaillierte Beschreibung für Validation-Ergebnis"""
        
        if passed:
            return f"✅ {rule.description} - Erfüllt"
        else:
            # Spezifische Details je nach Regel
            if "encryption" in rule.name.lower():
                current_value = config.get("encryption_at_rest", config.get("db_encryption", "Nicht konfiguriert"))
                return f"❌ {rule.description} - Aktuell: {current_value}, Erforderlich: AES-256"
            
            elif "tls" in rule.name.lower():
                current_version = config.get("tls_version", "Nicht konfiguriert")
                return f"❌ {rule.description} - Aktuell: {current_version}, Erforderlich: TLS 1.3+"
            
            elif "auth_factors" in rule.name.lower():
                current_factors = config.get("auth_factors", 0)
                return f"❌ {rule.description} - Aktuell: {current_factors} Faktoren, Erforderlich: 2+"
            
            elif "pen_test" in rule.name.lower():
                last_test = config.get("last_pen_test_days", "Nicht definiert")
                return f"❌ {rule.description} - Letzter Test: {last_test} Tage her, Erforderlich: ≤ 90 Tage"
            
            else:
                return f"❌ {rule.description} - Nicht erfüllt"
    
    def _determine_validation_level(self, overall_score: float, 
                                   critical_failures: List[str], 
                                   required_standard: SecurityStandard) -> ValidationLevel:
        """Bestimmt das overall Validation-Level"""
        
        # Critical Failures immer FAILED
        if critical_failures:
            return ValidationLevel.FAILED
        
        # Score-basierte Bewertung
        if required_standard == SecurityStandard.MILITARY_GRADE:
            if overall_score >= 0.95:
                return ValidationLevel.PASSED
            elif overall_score >= 0.80:
                return ValidationLevel.WARNING
            elif overall_score >= 0.60:
                return ValidationLevel.QUESTIONABLE
            else:
                return ValidationLevel.FAILED
        
        elif required_standard == SecurityStandard.BANKING_STANDARD:
            if overall_score >= 0.90:
                return ValidationLevel.PASSED
            elif overall_score >= 0.75:
                return ValidationLevel.WARNING
            elif overall_score >= 0.60:
                return ValidationLevel.QUESTIONABLE
            else:
                return ValidationLevel.FAILED
        
        else:  # ENTERPRISE or BASIC
            if overall_score >= 0.80:
                return ValidationLevel.PASSED
            elif overall_score >= 0.60:
                return ValidationLevel.WARNING
            else:
                return ValidationLevel.QUESTIONABLE
    
    def _generate_recommendations(self, results: List[ValidationResult], 
                                critical_failures: List[str],
                                required_standard: SecurityStandard) -> List[str]:
        """Generiert konkrete Empfehlungen"""
        
        recommendations = []
        
        # Critical Failures zuerst
        if critical_failures:
            recommendations.append("🚨 KRITISCHE FEHLER BEHEBEN:")
            for failure in critical_failures:
                result = next((r for r in results if r.rule_name == failure), None)
                if result:
                    recommendations.append(f"   • {result.details}")
        
        # Verbesserungsempfehlungen
        failed_rules = [r for r in results if not r.passed and not r.critical]
        if failed_rules:
            recommendations.append("\n🔧 VERBESSERUNGEN EMPFOHLEN:")
            for rule in failed_rules[:5]:  # Top 5
                recommendations.append(f"   • {rule.details}")
        
        # Standard-spezifische Empfehlungen
        if required_standard == SecurityStandard.MILITARY_GRADE:
            recommendations.append("\n🎯 MILITARY-GRADE EMPFEHLUNGEN:")
            recommendations.append("   • Implementiere Zero-Trust-Architektur")
            recommendations.append("   • Führe vierteljährliche Penetration-Tests durch")
            recommendations.append("   • Nutze Hardware-Tokens für privilegierte Accounts")
        
        elif required_standard == SecurityStandard.BANKING_STANDARD:
            recommendations.append("\n🏦 BANKING-STANDARD EMPFEHLUNGEN:")
            recommendations.append("   • Stelle BAIT/MaRisk-Konformität sicher")
            recommendations.append("   • Implementiere Transaktions-Monitoring")
            recommendations.append("   • Führe KYC/AML-Prozesse ein")
        
        return recommendations
    
    def get_validation_summary(self, report: ValidationReport) -> Dict[str, any]:
        """Gibt Zusammenfassung des Validation-Reports zurück"""
        
        return {
            "overall_score": report.overall_score,
            "overall_level": report.overall_level.value,
            "pass_rate": report.passed_rules / report.total_rules if report.total_rules > 0 else 0.0,
            "critical_issues": len(report.critical_failures),
            "total_rules": report.total_rules,
            "passed_rules": report.passed_rules,
            "recommendations_count": len(report.recommendations),
            "validation_timestamp": report.timestamp,
            "status": "✅ PASSED" if report.overall_level == ValidationLevel.PASSED else 
                      "⚠️  WARNING" if report.overall_level == ValidationLevel.WARNING else
                      "❌ FAILED" if report.overall_level == ValidationLevel.FAILED else
                      "❓ QUESTIONABLE"
        }

# Globale Instanz
military_validator: Optional[MilitaryGradeValidator] = None

def get_military_validator() -> MilitaryGradeValidator:
    """Gibt globale Military-Grade Validator Instanz zurück"""
    global military_validator
    if military_validator is None:
        military_validator = MilitaryGradeValidator()
    return military_validator

def validate_military_grade(config: Dict, 
                          standard: SecurityStandard = SecurityStandard.MILITARY_GRADE) -> ValidationReport:
    """Convenience Funktion für Military-Grade Validation"""
    validator = get_military_validator()
    return validator.validate_configuration(config, standard)

if __name__ == "__main__":
    # Demo der Military-Grade Validation
    validator = MilitaryGradeValidator()
    
    # Test-Konfiguration
    test_config = {
        "encryption_at_rest": "AES-256",
        "tls_version": "TLS 1.3",
        "auth_factors": 2,
        "hardware_tokens": True,
        "audit_immutable": True,
        "real_time_alerts": True,
        "zero_trust": False,
        "network_segments": 2,
        "last_pen_test_days": 45,
        "compliance_certs": ["ISO27001", "BAIT"],
        "bait_compliant": True,
        "marisk_compliant": True,
        "transaction_monitoring": True,
        "fraud_detection": False,
        "kyc_aml": True
    }
    
    print("🛡️ Military-Grade Validation Demo:")
    report = validator.validate_configuration(test_config, SecurityStandard.MILITARY_GRADE)
    
    print(f"\n📊 Overall Score: {report.overall_score:.3f}")
    print(f"🎯 Overall Level: {report.overall_level.value}")
    print(f"✅ Passed Rules: {report.passed_rules}/{report.total_rules}")
    
    if report.critical_failures:
        print(f"🚨 Critical Failures: {report.critical_failures}")
    
    print(f"\n💡 Recommendations ({len(report.recommendations)}):")
    for rec in report.recommendations[:5]:
        print(f"   {rec}")
    
    # Summary
    summary = validator.get_validation_summary(report)
    print(f"\n📋 Summary: {summary}")
