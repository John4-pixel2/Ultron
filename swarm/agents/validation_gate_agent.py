#!/usr/bin/env python3
"""
📋 Dashboard Manifest System
Validierung und Promotion-Pipeline für Dashboards
"""

import yaml
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum


class PromotionLevel(Enum):
    """Promotions-Stufen"""
    SANDBOX = "sandbox"      # Dev/Testing
    STAGING = "staging"      # Validierung
    PRODUCTION = "production"  # Live


@dataclass
class DashboardManifest:
    """Manifest für ein Dashboard"""
    name: str
    type: str  # streamlit, fastapi, etc.
    entry_point: str
    port: int
    dependencies: List[str]
    health_check: Dict[str, Any]
    promotion: Dict[str, Any]
    
    @classmethod
    def from_yaml(cls, path: Path) -> "DashboardManifest":
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)
    
    def validate(self, project_root: Path) -> List[str]:
        """Validiert das Manifest und gibt Fehler zurück"""
        errors = []
        
        # 1. Entry Point existiert?
        entry_path = project_root / self.entry_point
        if not entry_path.exists():
            errors.append(f"❌ Entry point not found: {self.entry_point}")
        
        # 2. Dependencies installiert?
        for dep in self.dependencies:
            try:
                __import__(dep.split('>=')[0].split('==')[0])
            except ImportError:
                errors.append(f"❌ Missing dependency: {dep}")
        
        # 3. Port verfügbar?
        if not self._is_port_available(self.port):
            errors.append(f"⚠️  Port {self.port} already in use")
        
        return errors
    
    def _is_port_available(self, port: int) -> bool:
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('localhost', port)) != 0


class ValidationGateAgent:
    """
    🚪 Validation Gate Agent
    
    Entscheidet über Promotion basierend auf:
    - Manifest-Validierung
    - Test-Ergebnisse
    - Performance-Metriken
    - Human-Approval (falls required)
    """
    
    def __init__(self, manifests_path: Path = None):
        self.manifests_path = manifests_path or Path("swarm/manifests")
        self.manifests_path.mkdir(parents=True, exist_ok=True)
        self.decisions_log = Path(".knowledge/promotion_decisions.json")
        
    def validate_component(self, manifest_path: Path, project_root: Path) -> Dict:
        """
        Validiert eine Komponente vor Promotion
        
        Returns:
            {
                "can_promote": bool,
                "errors": [str],
                "warnings": [str],
                "recommendation": "PROMOTE" | "HOLD" | "REJECT",
                "requires_human": bool
            }
        """
        try:
            manifest = DashboardManifest.from_yaml(manifest_path)
        except Exception as e:
            return {
                "can_promote": False,
                "errors": [f"Invalid manifest: {e}"],
                "warnings": [],
                "recommendation": "REJECT",
                "requires_human": False
            }
        
        errors = manifest.validate(project_root)
        warnings = []
        
        # Auto-Promote prüfen
        auto_promote = manifest.promotion.get('auto_promote', False)
        requires_tests = manifest.promotion.get('requires_tests', [])
        
        # Tests prüfen (simplifiziert)
        test_results = self._check_tests(requires_tests)
        if test_results['failed'] > 0:
            errors.append(f"Tests failed: {test_results['failed']}/{test_results['total']}")
        
        # Performance-Metriken (simplifiziert)
        perf_ok = self._check_performance(manifest.name)
        if not perf_ok:
            warnings.append("Performance below threshold")
        
        # Decision
        can_promote = len(errors) == 0
        requires_human = not auto_promote or len(warnings) > 0
        
        recommendation = "REJECT" if not can_promote else (
            "HOLD" if requires_human else "PROMOTE"
        )
        
        result = {
            "can_promote": can_promote,
            "errors": errors,
            "warnings": warnings,
            "recommendation": recommendation,
            "requires_human": requires_human,
            "manifest": manifest.name,
            "timestamp": datetime.now().isoformat()
        }
        
        # Log decision
        self._log_decision(result)
        
        return result
    
    def _check_tests(self, required_tests: List[str]) -> Dict:
        """Prüft ob Tests existieren und bestanden sind"""
        # Simplifiziert - in echt würde hier pytest o.ä. laufen
        return {"total": len(required_tests), "passed": len(required_tests), "failed": 0}
    
    def _check_performance(self, component_name: str) -> bool:
        """Prüft Performance-Metriken"""
        # Simplifiziert - würde historische Daten vergleichen
        return True
    
    def _log_decision(self, decision: Dict):
        """Speichert Entscheidung"""
        decisions = []
        if self.decisions_log.exists():
            with open(self.decisions_log) as f:
                decisions = json.load(f)
        
        decisions.append(decision)
        
        self.decisions_log.parent.mkdir(parents=True, exist_ok=True)
        with open(self.decisions_log, "w") as f:
            json.dump(decisions[-100:], f, indent=2)
    
    def human_approve(self, manifest_name: str, approved: bool, feedback: str = None):
        """Human-in-the-Loop Approval"""
        decision = {
            "manifest": manifest_name,
            "human_decision": "APPROVED" if approved else "REJECTED",
            "feedback": feedback,
            "timestamp": datetime.now().isoformat()
        }
        self._log_decision(decision)
        return decision


# ═══════════════════════════════════════════════════════════
# Beispiel-Manifests
# ═══════════════════════════════════════════════════════════

EXAMPLE_MANIFESTS = {
    "research_lab.yaml": """
name: Research Lab Dashboard
type: streamlit
entry_point: research_lab/dashboard.py
port: 8501
dependencies:
  - streamlit>=1.30.0
  - pandas
  - plotly
health_check:
  endpoint: /_stcore/health
  timeout: 45s
  retries: 3
promotion:
  auto_promote: false
  requires_tests:
    - unit_tests
    - ui_smoke_test
  performance_threshold:
    load_time_seconds: 5.0
    response_time_ms: 500
""",
    
    "ai_production.yaml": """
name: AI Production Dashboard
type: streamlit
entry_point: pages/ai_production_dashboard.py
port: 8502
dependencies:
  - streamlit>=1.30.0
  - pandas
health_check:
  endpoint: /_stcore/health
  timeout: 30s
promotion:
  auto_promote: true
  requires_tests:
    - smoke_test
""",
    
    "master_sommelier.yaml": """
name: Master Sommelier Dashboard
type: streamlit
entry_point: pages/master_somalier_dashboard_fixed.py
port: 8503
dependencies:
  - streamlit>=1.30.0
health_check:
  endpoint: /_stcore/health
  timeout: 30s
promotion:
  auto_promote: false
  requires_human_review: true
"""
}


def create_example_manifests(manifests_path: Path):
    """Erstellt Beispiel-Manifests"""
    manifests_path.mkdir(parents=True, exist_ok=True)
    
    for filename, content in EXAMPLE_MANIFESTS.items():
        filepath = manifests_path / filename
        with open(filepath, "w") as f:
            f.write(content)
        print(f"✅ Created manifest: {filepath}")


# ═══════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════

def main():
    """Demo: Manifest Validation"""
    import sys
    
    agent = ValidationGateAgent()
    project_root = Path(__file__).parent.parent.parent
    
    # Beispiel-Manifests erstellen falls nicht vorhanden
    if not any(agent.manifests_path.glob("*.yaml")):
        print("📁 Creating example manifests...")
        create_example_manifests(agent.manifests_path)
    
    print("\n🔍 Validating Dashboard Manifests...")
    print("=" * 50)
    
    for manifest_file in agent.manifests_path.glob("*.yaml"):
        print(f"\n📋 {manifest_file.name}")
        
        result = agent.validate_component(manifest_file, project_root)
        
        if result['errors']:
            print("   ❌ Errors:")
            for error in result['errors']:
                print(f"      {error}")
        
        if result['warnings']:
            print("   ⚠️  Warnings:")
            for warning in result['warnings']:
                print(f"      {warning}")
        
        status_icon = "✅" if result['recommendation'] == "PROMOTE" else (
            "⏳" if result['recommendation'] == "HOLD" else "❌"
        )
        print(f"   {status_icon} Recommendation: {result['recommendation']}")
        
        if result['requires_human']:
            print(f"   👤 Requires human approval")
    
    print("\n💡 Usage in Health Monitor:")
    print("   1. Validate manifest before starting")
    print("   2. Show clear errors (no restart loops)")
    print("   3. Human approval for non-auto-promote")


if __name__ == "__main__":
    main()
