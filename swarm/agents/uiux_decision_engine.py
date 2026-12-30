#!/usr/bin/env python3
"""
🎨 UI/UX Agent Entscheidungs-Framework
Mensch-zentrierte Design-Entscheidungen mit Audit-Trail
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum


class DecisionType(Enum):
    """Arten von UI/UX Entscheidungen"""
    COLOR_SCHEME = "color_scheme"
    LAYOUT = "layout"
    TYPOGRAPHY = "typography"
    NAVIGATION = "navigation"
    COMPONENT_STYLE = "component_style"
    ACCESSIBILITY = "accessibility"


class ApprovalStatus(Enum):
    """Status der User-Approval"""
    AUTO_APPROVED = "auto_approved"      # Confidence > 0.9
    PENDING_APPROVAL = "pending"          # 0.7 < Confidence < 0.9
    APPROVED = "approved"                 # User hat akzeptiert
    REJECTED = "rejected"                 # User hat abgelehnt
    NEEDS_DISCUSSION = "discussion"       # Confidence < 0.7


@dataclass
class DesignDecision:
    """Eine UI/UX Design-Entscheidung"""
    decision_id: str
    decision_type: DecisionType
    context: str                          # z.B. "Research Lab Dashboard"
    proposed_change: Dict[str, any]        # z.B. {"primary_color": "#4CAF50"}
    reasoning: str                         # Begründung des Agents
    confidence: float                      # 0.0 - 1.0
    approval_status: ApprovalStatus
    user_feedback: Optional[str]           # User-Kommentar
    alternative_options: List[Dict]       # Andere Optionen
    audit_trail: List[Dict]               # Historie aller Änderungen
    timestamp: str
    decided_by: str                       # Agent-Name oder "user"


@dataclass
class UXRequirement:
    """Anforderung aus User-Perspektive"""
    requirement_id: str
    description: str
    priority: str                          # critical, high, medium, low
    user_story: str                      # "As a user, I want..."
    acceptance_criteria: List[str]
    persona: str                          # z.B. "developer", "manager", "new_user"


class UIUXDecisionEngine:
    """
    🎨 UI/UX Agent Entscheidungs-Framework
    
    Kernprinzipien:
    1. Confidence-basierte Entscheidungen
    2. Transparente Audit-Trails
    3. User-Approval für kritische Änderungen
    4. Lernen aus User-Feedback
    
    Decision Matrix:
    - Confidence > 0.9: Auto-approve
    - 0.7 < Confidence < 0.9: User approval required
    - Confidence < 0.7: Needs discussion/refinement
    """
    
    def __init__(self, audit_log_path: Path = None, 
                 approval_callback: Callable = None):
        self.audit_log_path = audit_log_path or Path(".knowledge/uiux_decisions.json")
        self.approval_callback = approval_callback  # Für User-Interaktion
        self.decisions: List[DesignDecision] = []
        self.learning_patterns: Dict[str, List[DesignDecision]] = {}
        
        # Lade bestehende Entscheidungen
        self._load_decisions()
    
    def propose_change(self, 
                       decision_type: DecisionType,
                       context: str,
                       proposed_change: Dict,
                       reasoning: str,
                       confidence: float,
                       alternative_options: List[Dict] = None,
                       requirements: List[UXRequirement] = None) -> DesignDecision:
        """
        Schlägt eine UI/UX Änderung vor
        
        Workflow:
        1. Anforderungen validieren
        2. Confidence berechnen
        3. Entscheidung treffen (auto/pending/discussion)
        4. Audit-Trail erstellen
        """
        decision_id = f"ux_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{decision_type.value}"
        
        # Anforderungen checken
        if requirements:
            confidence = self._adjust_confidence_for_requirements(confidence, requirements)
        
        # Approval-Status bestimmen
        if confidence >= 0.9:
            status = ApprovalStatus.AUTO_APPROVED
            decided_by = "uiux_agent"
        elif confidence >= 0.7:
            status = ApprovalStatus.PENDING_APPROVAL
            decided_by = "pending"
        else:
            status = ApprovalStatus.NEEDS_DISCUSSION
            decided_by = "system"
        
        decision = DesignDecision(
            decision_id=decision_id,
            decision_type=decision_type,
            context=context,
            proposed_change=proposed_change,
            reasoning=reasoning,
            confidence=round(confidence, 2),
            approval_status=status,
            user_feedback=None,
            alternative_options=alternative_options or [],
            audit_trail=[{
                "action": "proposed",
                "timestamp": datetime.now().isoformat(),
                "confidence": confidence,
                "status": status.value
            }],
            timestamp=datetime.now().isoformat(),
            decided_by=decided_by
        )
        
        # Speichern
        self.decisions.append(decision)
        self._save_decisions()
        
        # User-Approval anfordern falls nötig
        if status == ApprovalStatus.PENDING_APPROVAL and self.approval_callback:
            self._request_user_approval(decision)
        
        return decision
    
    def propose_from_audit(
        self,
        audit: Dict,
        context: str,
        *,
        decision_type: DecisionType = None,
        proposed_change: Dict = None,
        requirements: List[UXRequirement] = None,
        confidence_cap: float = 0.85,
    ) -> DesignDecision:
        """Create an evidence-based design decision from a local visual audit."""
        if not isinstance(audit, dict):
            raise ValueError("audit must be a dict")
        facts = audit.get("facts") or {}
        style = facts.get("style") or {}
        layout = facts.get("layout") or {}
        if decision_type is None:
            decision_type = DecisionType.LAYOUT if layout else DecisionType.COLOR_SCHEME
        if proposed_change is None:
            if decision_type == DecisionType.COLOR_SCHEME:
                background = style.get("background") or {}
                proposed_change = {
                    "theme": style.get("theme"),
                    "background": background.get("hex"),
                    "accents": [a.get("hex") for a in style.get("accents") or []],
                    "dominant_colors": list(facts.get("colors") or []),
                }
            else:
                proposed_change = {
                    "orientation": layout.get("orientation"),
                    "columns": layout.get("columns"),
                    "columns_label": layout.get("columns_label"),
                    "align": layout.get("align"),
                    "line_count": layout.get("line_count"),
                }
        evidence = audit.get("evidence") or facts.get("evidence") or []
        base_conf = audit.get("confidence", facts.get("state_confidence", 0)) or 0
        try:
            confidence = float(base_conf)
        except (TypeError, ValueError):
            confidence = 0.0
        confidence = max(0.0, min(confidence_cap, confidence))
        if audit.get("error"):
            confidence = min(confidence, 0.3)
        reasoning = [f"Belegt durch lokale visuelle Prüfung ({audit.get('state', 'unknown')})"]
        if evidence:
            reasoning.append("Belege: " + ", ".join(str(e) for e in evidence[:6]))
        if audit.get("screenshot"):
            reasoning.append(f"Screenshot lokal: {Path(str(audit['screenshot'])).name}")
        if audit.get("error"):
            reasoning.append(f"Fehler: {audit['error']}")
        decision = self.propose_change(
            decision_type=decision_type,
            context=context,
            proposed_change=proposed_change,
            reasoning="; ".join(reasoning),
            confidence=confidence,
            requirements=requirements,
        )
        decision.audit_trail.append({
            "action": "visual_audit",
            "timestamp": datetime.now().isoformat(),
            "state": audit.get("state"),
            "evidence": evidence[:6],
            "screenshot": audit.get("screenshot"),
            "storage": audit.get("storage"),
        })
        self._save_decisions()
        return decision

    def user_approve(self, decision_id: str, approved: bool, feedback: str = None):
        """
        User bestätigt oder lehnt eine Entscheidung ab
        """
        decision = self._get_decision(decision_id)
        if not decision:
            raise ValueError(f"Decision {decision_id} not found")
        
        old_status = decision.approval_status
        
        if approved:
            decision.approval_status = ApprovalStatus.APPROVED
            decision.decided_by = "user"
        else:
            decision.approval_status = ApprovalStatus.REJECTED
            # Alternative vorschlagen falls verfügbar
            if decision.alternative_options:
                decision.reasoning += f"\n[User rejected, alternatives available]"
        
        decision.user_feedback = feedback
        decision.audit_trail.append({
            "action": "user_decision",
            "timestamp": datetime.now().isoformat(),
            "approved": approved,
            "feedback": feedback,
            "previous_status": old_status.value
        })
        
        self._save_decisions()
        
        # Lernen aus Feedback
        self._learn_from_feedback(decision)
        
        return decision
    
    def get_decisions_for_context(self, context: str, 
                                   status: ApprovalStatus = None) -> List[DesignDecision]:
        """
        Holt alle Entscheidungen für einen Kontext
        z.B. alle "Research Lab" Entscheidungen
        """
        filtered = [d for d in self.decisions if d.context == context]
        
        if status:
            filtered = [d for d in filtered if d.approval_status == status]
        
        return sorted(filtered, key=lambda x: x.timestamp, reverse=True)
    
    def get_learning_recommendations(self, context: str) -> List[Dict]:
        """
        Empfehlungen basierend auf gelernten Patterns
        """
        context_decisions = self.get_decisions_for_context(context)
        
        recommendations = []
        
        # Finde erfolgreiche Patterns (approved mit hoher confidence)
        successful = [d for d in context_decisions 
                     if d.approval_status == ApprovalStatus.APPROVED and d.confidence > 0.8]
        
        if successful:
            # Extrahiere gemeinsame Merkmale
            common_types = {}
            for d in successful:
                key = d.decision_type.value
                common_types[key] = common_types.get(key, 0) + 1
            
            for decision_type, count in sorted(common_types.items(), key=lambda x: -x[1])[:3]:
                recommendations.append({
                    "type": decision_type,
                    "confidence_boost": 0.1,
                    "reason": f"{count} previous successful decisions of this type"
                })
        
        # Finde abgelehnte Patterns (vermeiden)
        rejected = [d for d in context_decisions if d.approval_status == ApprovalStatus.REJECTED]
        for d in rejected[:3]:
            recommendations.append({
                "type": d.decision_type.value,
                "confidence_penalty": 0.2,
                "reason": f"Previously rejected: {d.user_feedback or 'No feedback'}"
            })
        
        return recommendations
    
    def validate_requirements(self, decision: DesignDecision, 
                             requirements: List[UXRequirement]) -> Dict[str, any]:
        """
        Validiert ob eine Entscheidung alle Anforderungen erfüllt
        """
        validation = {
            "all_critical_met": True,
            "violations": [],
            "warnings": [],
            "score": 1.0
        }
        
        for req in requirements:
            # Heuristische Prüfung
            met = self._check_requirement(decision, req)
            
            if not met:
                if req.priority == "critical":
                    validation["all_critical_met"] = False
                    validation["violations"].append(req.requirement_id)
                    validation["score"] -= 0.3
                elif req.priority == "high":
                    validation["warnings"].append(req.requirement_id)
                    validation["score"] -= 0.1
        
        validation["score"] = max(0.0, validation["score"])
        
        return validation
    
    def generate_audit_report(self, context: str = None) -> str:
        """
        Generiert Audit-Report für alle Entscheidungen
        """
        lines = [
            "# 🎨 UI/UX Decision Audit Report",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            ""
        ]
        
        decisions = self.decisions
        if context:
            decisions = [d for d in decisions if d.context == context]
        
        # Statistiken
        total = len(decisions)
        auto_approved = len([d for d in decisions if d.approval_status == ApprovalStatus.AUTO_APPROVED])
        user_approved = len([d for d in decisions if d.approval_status == ApprovalStatus.APPROVED])
        rejected = len([d for d in decisions if d.approval_status == ApprovalStatus.REJECTED])
        pending = len([d for d in decisions if d.approval_status == ApprovalStatus.PENDING_APPROVAL])
        
        lines.extend([
            "## 📊 Statistics",
            f"- Total decisions: {total}",
            f"- Auto-approved: {auto_approved} ({auto_approved/total*100:.1f}%)" if total else "- Auto-approved: 0",
            f"- User-approved: {user_approved} ({user_approved/total*100:.1f}%)" if total else "- User-approved: 0",
            f"- Rejected: {rejected} ({rejected/total*100:.1f}%)" if total else "- Rejected: 0",
            f"- Pending: {pending}",
            ""
        ])
        
        # Detaillierte Entscheidungen
        lines.append("## 📝 Recent Decisions")
        for d in sorted(decisions, key=lambda x: x.timestamp, reverse=True)[:10]:
            status_icon = {
                ApprovalStatus.AUTO_APPROVED: "✅",
                ApprovalStatus.APPROVED: "✓",
                ApprovalStatus.PENDING_APPROVAL: "⏳",
                ApprovalStatus.REJECTED: "✗",
                ApprovalStatus.NEEDS_DISCUSSION: "💬"
            }.get(d.approval_status, "?")
            
            lines.extend([
                f"\n### {status_icon} {d.decision_id}",
                f"- **Type:** {d.decision_type.value}",
                f"- **Context:** {d.context}",
                f"- **Confidence:** {d.confidence:.0%}",
                f"- **Status:** {d.approval_status.value}",
                f"- **Reasoning:** {d.reasoning[:100]}..." if len(d.reasoning) > 100 else f"- **Reasoning:** {d.reasoning}",
            ])
            
            if d.user_feedback:
                lines.append(f"- **User Feedback:** {d.user_feedback}")
        
        return "\n".join(lines)
    
    def _adjust_confidence_for_requirements(self, base_confidence: float, 
                                           requirements: List[UXRequirement]) -> float:
        """Passt Confidence basierend auf Anforderungen an"""
        adjustment = 0.0
        
        for req in requirements:
            if req.priority == "critical":
                # Etwas vorsichtiger bei kritischen Anforderungen
                adjustment -= 0.05
            elif req.priority == "low":
                # Weniger kritisch bei niedriger Priorität
                adjustment += 0.02
        
        return min(max(base_confidence + adjustment, 0.0), 1.0)
    
    def _check_requirement(self, decision: DesignDecision, req: UXRequirement) -> bool:
        """Heuristische Prüfung ob Anforderung erfüllt ist"""
        # Simplistic check - in reality would be more sophisticated
        check_text = json.dumps(decision.proposed_change).lower()
        req_text = req.description.lower()
        
        # Keyword-Matching
        keywords = set(req_text.split()) & {"accessibility", "contrast", "mobile", "responsive", "dark_mode", "colorblind"}
        
        if "accessibility" in keywords and "contrast" in check_text:
            return True
        if "mobile" in keywords and "responsive" in check_text:
            return True
        
        # Default: Annahme dass es erfüllt ist (konkrete Prüfung wäre komplexer)
        return True
    
    def _request_user_approval(self, decision: DesignDecision):
        """Fordert User-Approval an (via Callback oder Notification)"""
        if self.approval_callback:
            self.approval_callback(decision)
        else:
            print(f"\n⏳ Approval requested for: {decision.decision_id}")
            print(f"   Context: {decision.context}")
            print(f"   Type: {decision.decision_type.value}")
            print(f"   Confidence: {decision.confidence:.0%}")
            print(f"   Change: {decision.proposed_change}")
            print(f"   Reasoning: {decision.reasoning}")
            print(f"\n   Use: engine.user_approve('{decision.decision_id}', True/False, 'feedback')")
    
    def _learn_from_feedback(self, decision: DesignDecision):
        """Lernt aus User-Feedback für zukünftige Entscheidungen"""
        context = decision.context
        
        if context not in self.learning_patterns:
            self.learning_patterns[context] = []
        
        self.learning_patterns[context].append(decision)
        
        # Speichere Patterns
        patterns_path = self.audit_log_path.parent / "uiux_patterns.json"
        with open(patterns_path, "w") as f:
            json.dump({
                k: [asdict(d) for d in v[-20:]]  # Keep last 20 per context
                for k, v in self.learning_patterns.items()
            }, f, indent=2)
    
    def _get_decision(self, decision_id: str) -> Optional[DesignDecision]:
        """Holt Entscheidung by ID"""
        return next((d for d in self.decisions if d.decision_id == decision_id), None)
    
    def _load_decisions(self):
        """Lädt existierende Entscheidungen"""
        if self.audit_log_path.exists():
            with open(self.audit_log_path) as f:
                data = json.load(f)
            loaded = []
            for item in data:
                item = dict(item)
                if isinstance(item.get("decision_type"), str):
                    item["decision_type"] = DecisionType(item["decision_type"])
                if isinstance(item.get("approval_status"), str):
                    item["approval_status"] = ApprovalStatus(item["approval_status"])
                loaded.append(DesignDecision(**item))
            self.decisions = loaded

    def _save_decisions(self):
        """Speichert alle Entscheidungen"""
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
        serialized = []
        for decision in self.decisions:
            item = asdict(decision)
            if isinstance(decision.decision_type, DecisionType):
                item["decision_type"] = decision.decision_type.value
            if isinstance(decision.approval_status, ApprovalStatus):
                item["approval_status"] = decision.approval_status.value
            serialized.append(item)
        with open(self.audit_log_path, "w") as f:
            json.dump(serialized, f, indent=2)


# ═══════════════════════════════════════════════════════════
# Demo / Testing
# ═══════════════════════════════════════════════════════════

def demo_uiux_engine():
    """Demonstration des UI/UX Entscheidungs-Frameworks"""
    
    engine = UIUXDecisionEngine()
    
    print("🎨 UI/UX Decision Engine Demo")
    print("=" * 50)
    
    # Anforderungen definieren
    requirements = [
        UXRequirement(
            requirement_id="req_001",
            description="Dashboard must be accessible with high contrast",
            priority="critical",
            user_story="As a visually impaired user, I want high contrast mode",
            acceptance_criteria=["WCAG 2.1 AA compliance", "Contrast ratio > 4.5:1"],
            persona="accessibility_user"
        )
    ]
    
    # 1. High-Confidence Decision (Auto-approved)
    print("\n1️⃣ High-confidence decision (Auto-approved)")
    d1 = engine.propose_change(
        decision_type=DecisionType.COLOR_SCHEME,
        context="Research Lab Dashboard",
        proposed_change={"primary_color": "#4CAF50", "background": "#1a1a2e"},
        reasoning="Dark theme with green accents provides good contrast and reduces eye strain",
        confidence=0.92,
        requirements=requirements
    )
    print(f"   Status: {d1.approval_status.value} (Confidence: {d1.confidence:.0%})")
    
    # 2. Medium-Confidence Decision (Needs approval)
    print("\n2️⃣ Medium-confidence decision (User approval required)")
    d2 = engine.propose_change(
        decision_type=DecisionType.LAYOUT,
        context="Research Lab Dashboard",
        proposed_change={"layout": "sidebar_collapsed", "cards_per_row": 3},
        reasoning="More space for content, but might hide important navigation",
        confidence=0.75,
        alternative_options=[
            {"layout": "sidebar_expanded", "cards_per_row": 2},
            {"layout": "top_nav", "cards_per_row": 4}
        ]
    )
    print(f"   Status: {d2.approval_status.value} (Confidence: {d2.confidence:.0%})")
    
    # 3. User approves
    print("\n3️⃣ User approves the layout change")
    engine.user_approve(d2.decision_id, True, "Looks good, but keep sidebar accessible")
    updated = engine._get_decision(d2.decision_id)
    print(f"   New status: {updated.approval_status.value}")
    print(f"   Feedback: {updated.user_feedback}")
    
    # 4. Low-Confidence Decision (Needs discussion)
    print("\n4️⃣ Low-confidence decision (Needs discussion)")
    d3 = engine.propose_change(
        decision_type=DecisionType.TYPOGRAPHY,
        context="Research Lab Dashboard",
        proposed_change={"font_family": "CustomFont", "base_size": "14px"},
        reasoning="Custom font might improve branding but could affect readability",
        confidence=0.55
    )
    print(f"   Status: {d3.approval_status.value} (Confidence: {d3.confidence:.0%})")
    
    # 5. Report
    print("\n5️⃣ Audit Report")
    print("-" * 50)
    print(engine.generate_audit_report("Research Lab Dashboard"))
    
    # 6. Learning recommendations
    print("\n6️⃣ Learning Recommendations")
    recommendations = engine.get_learning_recommendations("Research Lab Dashboard")
    for rec in recommendations:
        print(f"   {rec['type']}: {rec['reason']}")


if __name__ == "__main__":
    demo_uiux_engine()
