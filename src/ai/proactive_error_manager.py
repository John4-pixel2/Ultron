"""
🚨 Proactive Error Manager - Autonomous Error Detection & Resolution
"""

import json
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class ProactiveErrorManager:
    """Autonomous Error Detection and Resolution System"""

    def __init__(self):
        self.error_history: List[Dict[str, Any]] = []
        self.resolution_patterns: Dict[str, Dict] = self._load_resolution_patterns()
        self.active_issues: List[Dict[str, Any]] = []

    def _load_resolution_patterns(self) -> Dict[str, Dict]:
        """Lade bekannte Fehler-Pattern und Lösungen"""
        return {
            "ImportError": {
                "detection_keywords": ["No module named", "ImportError"],
                "auto_fix": True,
                "resolution_steps": [
                    "Check if module exists",
                    "Add missing import",
                    "Fix path issues",
                ],
                "user_questions": [
                    "Should I create the missing module?",
                    "Do you want to install the dependency?",
                    "Should I fix the import path?",
                ],
            },
            "NameError": {
                "detection_keywords": ["NameError", "not defined"],
                "auto_fix": True,
                "resolution_steps": [
                    "Check variable definition",
                    "Add missing variable",
                    "Fix scope issues",
                ],
                "user_questions": [
                    "Should I define the missing variable?",
                    "Do you want to initialize it with a default value?",
                    "Should I check the scope?",
                ],
            },
            "SyntaxError": {
                "detection_keywords": ["SyntaxError", "invalid syntax"],
                "auto_fix": True,
                "resolution_steps": [
                    "Check syntax",
                    "Fix missing quotes/brackets",
                    "Correct indentation",
                ],
                "user_questions": [
                    "Should I fix the syntax automatically?",
                    "Do you want to see the specific line?",
                    "Should I check for missing characters?",
                ],
            },
            "AttributeError": {
                "detection_keywords": ["AttributeError", "has no attribute"],
                "auto_fix": True,
                "resolution_steps": [
                    "Check class definition",
                    "Add missing method",
                    "Fix attribute access",
                ],
                "user_questions": [
                    "Should I add the missing method?",
                    "Do you want to check the class structure?",
                    "Should I use getattr() as fallback?",
                ],
            },
        }

    def detect_error(
        self, error: Exception, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Detecte und analysiere Fehler automatisch"""
        error_type = type(error).__name__
        error_msg = str(error)
        tb = traceback.format_exc()

        # Pattern-Matching
        pattern = self._match_error_pattern(error_type, error_msg)

        issue = {
            "timestamp": datetime.now().isoformat(),
            "error_type": error_type,
            "error_message": error_msg,
            "traceback": tb,
            "context": context or {},
            "pattern": pattern,
            "status": "detected",
            "auto_fix_available": pattern.get("auto_fix", False) if pattern else False,
            "resolution_steps": pattern.get("resolution_steps", []) if pattern else [],
            "user_questions": pattern.get("user_questions", []) if pattern else [],
        }

        self.active_issues.append(issue)
        self.error_history.append(issue)

        return issue

    def _match_error_pattern(self, error_type: str, error_msg: str) -> Optional[Dict]:
        """Matche Fehler gegen bekannte Patterns"""
        for pattern_name, pattern in self.resolution_patterns.items():
            if pattern_name in error_type:
                # Check keywords
                for keyword in pattern["detection_keywords"]:
                    if keyword in error_msg:
                        return pattern
        return None

    def get_resolution_suggestion(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """Generiere Lösungsvorschlag mit User-Interaktion"""
        return {
            "issue_id": len(self.active_issues),
            "error_summary": f"{issue['error_type']}: {issue['error_message']}",
            "auto_fix_available": issue["auto_fix_available"],
            "resolution_steps": issue["resolution_steps"],
            "user_questions": issue["user_questions"],
            "recommended_action": self._get_recommended_action(issue),
            "confidence": self._calculate_confidence(issue),
        }

    def _get_recommended_action(self, issue: Dict[str, Any]) -> str:
        """Empfohlene Aktion basierend auf Fehler-Typ"""
        if issue["auto_fix_available"]:
            return "auto_fix_with_confirmation"
        elif issue["user_questions"]:
            return "ask_user_questions"
        else:
            return "manual_intervention_required"

    def _calculate_confidence(self, issue: Dict[str, Any]) -> float:
        """Berechne Confidence für Lösungsvorschlag"""
        base_confidence = 0.5

        if issue["pattern"]:
            base_confidence += 0.3

        if issue["auto_fix_available"]:
            base_confidence += 0.2

        # Context-based confidence
        if issue["context"].get("file_path"):
            base_confidence += 0.1

        return min(base_confidence, 1.0)

    def get_active_issues_summary(self) -> Dict[str, Any]:
        """Zusammenfassung aktiver Issues"""
        return {
            "total_active": len(self.active_issues),
            "auto_fixable": sum(
                1 for issue in self.active_issues if issue["auto_fix_available"]
            ),
            "requires_user_input": sum(
                1 for issue in self.active_issues if issue["user_questions"]
            ),
            "critical_errors": sum(
                1 for issue in self.active_issues if "Error" in issue["error_type"]
            ),
            "recent_issues": self.active_issues[-5:],  # Last 5 issues
        }

    def resolve_issue(self, issue_id: int, resolution: Dict[str, Any]) -> bool:
        """Löse ein Issue mit User-Feedback"""
        if 0 <= issue_id < len(self.active_issues):
            issue = self.active_issues[issue_id]
            issue["resolution"] = resolution
            issue["status"] = "resolved"
            issue["resolved_at"] = datetime.now().isoformat()
            return True
        return False

    def get_developer_chat_interface(self) -> Dict[str, Any]:
        """Entwickler Chat Interface für Error Management"""
        return {
            "title": "🚨 Proactive Error Management",
            "description": "Autonomous Error Detection & Resolution System",
            "features": [
                "Real-time Error Detection",
                "Pattern-based Resolution Suggestions",
                "Interactive Problem Solving",
                "Auto-fix with User Confirmation",
                "Learning from Resolutions",
            ],
            "active_issues": self.get_active_issues_summary(),
            "recent_errors": self.error_history[-3:] if self.error_history else [],
        }


# Global Instance
proactive_error_manager = ProactiveErrorManager()
