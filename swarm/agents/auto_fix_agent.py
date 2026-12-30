#!/usr/bin/env python3
"""
🔧 Auto-Fix Agent
Generiert Playwright-Fixes aus psychology_test_report.json
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import asyncio


@dataclass
class FixDecision:
    """Entscheidung des Auto-Fix Agents"""
    issue_id: str
    severity: str  # critical | warning | info
    decision: str  # auto_fix | suggest_manual | ignore
    confidence: float  # 0.0 - 1.0
    playwright_script: Optional[str]
    rollback_hint: str
    reasoning: str
    timestamp: str


class AutoFixAgent:
    """
    🎯 Psychology-Report → Playwright-Fix Generator
    
    Priorität: critical → warning → info
    Confidence-Threshold: 0.8 für auto_fix
    """
    
    def __init__(self, report_path: Path, audit_log_path: Path):
        self.report_path = report_path
        self.audit_log_path = audit_log_path
        self.decisions: List[FixDecision] = []
        
    async def run(self) -> List[FixDecision]:
        """
        Haupt-Workflow:
        1. Report lesen
        2. Issues priorisieren
        3. Fixes generieren
        4. Audit-Log schreiben
        """
        print("🔧 Auto-Fix Agent starting...")
        
        # 1. Report laden
        report = self._load_report()
        if not report:
            print("❌ No report found")
            return []
        
        # 2. Issues priorisieren (critical → warning → info)
        issues = self._prioritize_issues(report.get("issues", []))
        print(f"📋 Found {len(issues)} issues to process")
        
        # 3. Für jedes Issue entscheiden
        for issue in issues:
            decision = await self._analyze_and_decide(issue)
            self.decisions.append(decision)
            
            if decision.playwright_script:
                await self._save_fix_script(decision)
        
        # 4. Audit-Log schreiben
        self._write_audit_log()
        
        print(f"✅ Processed {len(self.decisions)} issues")
        return self.decisions
    
    def _load_report(self) -> Optional[Dict]:
        """Liest psychology_test_report.json"""
        if not self.report_path.exists():
            return None
        
        with open(self.report_path) as f:
            return json.load(f)
    
    def _prioritize_issues(self, issues: List[Dict]) -> List[Dict]:
        """
        Sortiert Issues: critical → warning → info
        Innerhalb gleicher Priorität: höchste UX-Impact zuerst
        """
        severity_order = {"critical": 0, "warning": 1, "info": 2}
        
        return sorted(
            issues,
            key=lambda x: (
                severity_order.get(x.get("severity", "info"), 3),
                -x.get("user_impact_score", 0)  # Höherer Score = wichtiger
            )
        )
    
    async def _analyze_and_decide(self, issue: Dict) -> FixDecision:
        """
        Analysiert ein Issue und trifft Entscheidung
        
        Decision Matrix:
        - critical + confidence > 0.8 → auto_fix
        - warning + confidence > 0.6 → suggest_manual
        - info oder low confidence → ignore
        """
        severity = issue.get("severity", "info")
        issue_type = issue.get("type", "unknown")
        
        # Confidence basiert auf Issue-Typ und verfügbaren Daten
        confidence = self._calculate_confidence(issue)
        
        # Entscheidung
        if severity == "critical" and confidence > 0.8:
            decision = "auto_fix"
            script = self._generate_playwright_fix(issue)
        elif severity in ["critical", "warning"] and confidence > 0.6:
            decision = "suggest_manual"
            script = self._generate_playwright_fix(issue)  # Als Vorschlag
        else:
            decision = "ignore"
            script = None
        
        return FixDecision(
            issue_id=issue.get("id", "unknown"),
            severity=severity,
            decision=decision,
            confidence=round(confidence, 2),
            playwright_script=script,
            rollback_hint=self._generate_rollback_hint(issue),
            reasoning=self._generate_reasoning(issue, decision, confidence),
            timestamp=datetime.now().isoformat()
        )
    
    def _calculate_confidence(self, issue: Dict) -> float:
        """
        Berechnet Confidence-Score (0.0 - 1.0)
        Basierend auf:
        - Verfügbarkeit von Selector-Info
        - Reproduzierbarkeit
        - Ähnlichkeit zu bekannten Patterns
        """
        confidence = 0.5  # Base
        
        # +0.2 wenn Selector bekannt
        if issue.get("selector") or issue.get("element_path"):
            confidence += 0.2
        
        # +0.15 wenn reproduzierbar
        if issue.get("reproducible", False):
            confidence += 0.15
        
        # +0.1 wenn URL bekannt
        if issue.get("url") or issue.get("page"):
            confidence += 0.1
        
        # -0.2 wenn "flaky" oder "intermittent"
        if any(word in issue.get("description", "").lower() 
               for word in ["flaky", "intermittent", "random", "sometimes"]):
            confidence -= 0.2
        
        return min(max(confidence, 0.0), 1.0)
    
    def _generate_playwright_fix(self, issue: Dict) -> str:
        """
        Generiert Playwright-Fix basierend auf Issue-Typ
        
        Templates für häufige Probleme:
        - click_intercepted → scroll + retry
        - element_not_found → wait_for + timeout
        - timeout → slow network handling
        """
        issue_type = issue.get("type", "unknown")
        selector = issue.get("selector", issue.get("element_path", "[data-testid='element']"))
        url = issue.get("url", issue.get("page", "https://example.com"))
        
        templates = {
            "click_intercepted": f'''// Fix für: {issue.get('description', 'Click intercepted')}
async function fixClickIntercepted(page) {{
  // Scroll to element first
  await page.locator('{selector}').scrollIntoViewIfNeeded();
  await page.waitForTimeout(200);
  
  // Retry click with force option
  await page.locator('{selector}').click({{ force: true }});
}}''',
            
            "element_not_found": f'''// Fix für: {issue.get('description', 'Element not found')}
async function fixElementNotFound(page) {{
  // Wait for element with extended timeout
  await page.goto('{url}');
  await page.waitForSelector('{selector}', {{ 
    state: 'visible',
    timeout: 10000 
  }});
  
  // Additional stability wait
  await page.waitForLoadState('networkidle');
}}''',
            
            "timeout": f'''// Fix für: {issue.get('description', 'Timeout')}
async function fixTimeout(page) {{
  // Slow network handling
  await page.goto('{url}');
  
  // Wait for critical elements with retry
  await page.locator('{selector}').waitFor({{ 
    state: 'visible',
    timeout: 15000 
  }});
}}''',
            
            "visual_regression": f'''// Fix für: {issue.get('description', 'Visual regression')}
async function fixVisualRegression(page) {{
  // Ensure fonts loaded
  await page.waitForFunction(() => document.fonts.ready);
  
  // Wait for animations
  await page.waitForTimeout(500);
  
  // Screenshot with consistent viewport
  await page.setViewportSize({{ width: 1920, height: 1080 }});
}}'''
        }
        
        # Fallback für unbekannte Typen
        if issue_type not in templates:
            return f'''// Fix für: {issue.get('description', 'Unknown issue')}
async function genericFix(page) {{
  // Navigate and wait for stability
  await page.goto('{url}');
  await page.waitForLoadState('domcontentloaded');
  await page.waitForTimeout(1000);
  
  // Try to interact with element
  const element = await page.locator('{selector}');
  await element.waitFor({{ state: 'visible' }});
}}'''
        
        return templates[issue_type]
    
    def _generate_rollback_hint(self, issue: Dict) -> str:
        """Generiert Rollback-Strategie"""
        issue_type = issue.get("type", "unknown")
        
        hints = {
            "click_intercepted": "Remove force: true if element should be naturally clickable",
            "element_not_found": "Revert timeout to original value if element loads faster",
            "timeout": "Remove slow network handling if infrastructure improves",
            "visual_regression": "Revert viewport size if design changes"
        }
        
        return hints.get(issue_type, "Revert to original test code")
    
    def _generate_reasoning(self, issue: Dict, decision: str, confidence: float) -> str:
        """Generiert menschenlesbare Begründung"""
        severity = issue.get("severity", "info")
        
        if decision == "auto_fix":
            return f"High confidence ({confidence:.0%}) fix for {severity} issue. Auto-applying Playwright fix."
        elif decision == "suggest_manual":
            return f"Medium confidence ({confidence:.0%}). Fix generated but needs human review."
        else:
            return f"Low confidence ({confidence:.0%}) or minor issue. Skipping to avoid false positives."
    
    async def _save_fix_script(self, decision: FixDecision):
        """Speichert Playwright-Skript als .spec.js Datei"""
        if not decision.playwright_script:
            return
        
        fixes_dir = Path("tests/auto_fixes")
        fixes_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"fix_{decision.issue_id}_{decision.timestamp[:10]}.spec.js"
        filepath = fixes_dir / filename
        
        with open(filepath, "w") as f:
            f.write(decision.playwright_script)
        
        print(f"   💾 Saved fix script: {filepath}")
    
    def _write_audit_log(self):
        """Schreibt Audit-Log mit allen Entscheidungen"""
        audit_data = {
            "timestamp": datetime.now().isoformat(),
            "agent": "AutoFixAgent",
            "version": "1.0.0",
            "total_issues": len(self.decisions),
            "auto_fixes": len([d for d in self.decisions if d.decision == "auto_fix"]),
            "manual_suggestions": len([d for d in self.decisions if d.decision == "suggest_manual"]),
            "ignored": len([d for d in self.decisions if d.decision == "ignore"]),
            "decisions": [asdict(d) for d in self.decisions]
        }
        
        # Append to existing log
        existing_logs = []
        if self.audit_log_path.exists():
            with open(self.audit_log_path) as f:
                try:
                    existing_logs = json.load(f)
                except json.JSONDecodeError:
                    existing_logs = []
        
        if not isinstance(existing_logs, list):
            existing_logs = []
        
        existing_logs.append(audit_data)
        
        with open(self.audit_log_path, "w") as f:
            json.dump(existing_logs, f, indent=2)
        
        print(f"   📝 Audit log updated: {self.audit_log_path}")


# ═══════════════════════════════════════════════════════════
# CLI / Testing
# ═══════════════════════════════════════════════════════════

async def main():
    """Beispiel-Usage"""
    agent = AutoFixAgent(
        report_path=Path("tests/.knowledge/psychology_test_report.json"),
        audit_log_path=Path("logs/auto_fix_audit.json")
    )
    
    decisions = await agent.run()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 DECISION SUMMARY")
    print("=" * 50)
    
    for d in decisions:
        icon = "🔧" if d.decision == "auto_fix" else "💡" if d.decision == "suggest_manual" else "⏭️"
        print(f"{icon} {d.issue_id} ({d.severity}): {d.decision} @ {d.confidence:.0%}")
    
    # Critical alerts
    critical_auto = [d for d in decisions if d.severity == "critical" and d.decision == "auto_fix"]
    if critical_auto:
        print(f"\n🚨 CRITICAL AUTO-FIXES APPLIED: {len(critical_auto)}")
        for d in critical_auto:
            print(f"   - {d.issue_id}: {d.reasoning}")


if __name__ == "__main__":
    asyncio.run(main())
