"""
🔍 DiagnosisEngine v0.1

Analyzes issues, identifies root causes, and suggests fixes.
Strategy Pattern + Knowledge-Base integration for learning.
"""

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Union

logger = logging.getLogger(__name__)


# ═════════════════════════════════════════════════════════════════════════════
# Enums & Data Classes
# ═════════════════════════════════════════════════════════════════════════════

class RiskLevel(Enum):
    """Risk level for auto-healing decisions"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


# ═════════════════════════════════════════════════════════════════════════════
# CONFIGURATION: Confidence & Safety Thresholds
# ═════════════════════════════════════════════════════════════════════════════

class ConfidenceThresholds:
    """
    🎯 Confidence thresholds for auto-healing decisions
    
    Updated 2026-04-01: More conservative to prevent false positives
    """
    # Auto-Apply: Only HIGH confidence + LOW risk
    AUTO_APPLY_MIN_CONFIDENCE = 0.90  # Was: implicit 0.75-0.95
    AUTO_APPLY_MAX_RISK = RiskLevel.LOW
    
    # Pre-Flight Check: Show detailed info below this threshold
    PRE_FLIGHT_THRESHOLD = 0.85
    
    # Human Review: Always require approval below this
    HUMAN_REVIEW_REQUIRED = 0.70
    
    # Pattern match confidence levels (updated)
    PATTERN_CONFIDENCE = {
        "ModuleNotFoundError": 0.95,
        "ImportError": 0.80,  # Reduced from 0.85 - imports can be tricky
        "AssertionError": 0.85,  # Reduced from 0.80 - tests need context
        "KeyError": 0.90,
        "IndexError": 0.90,
        "TimeoutError": 0.70,  # Reduced from 0.75 - timeouts have many causes
        "ConnectionRefusedError": 0.80,
        "FileNotFoundError": 0.90,
        "AttributeError": 0.80,  # Reduced from 0.85
        "SyntaxError": 0.90,  # Increased - syntax is clear
        "IndentationError": 0.95,
        "TypeError": 0.65,  # Reduced from 0.70 - type errors need context
        "ValueError": 0.70,
        "ZeroDivisionError": 0.95,
        "PermissionError": 0.80,
    }


# ═════════════════════════════════════════════════════════════════════════════
# Data Classes
# ═════════════════════════════════════════════════════════════════════════════

@dataclass
class Issue:
    """Represents a detected problem that needs diagnosis"""
    id: str
    error_type: str
    error_message: str
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    severity: str = "medium"  # low, medium, high, critical
    
    def __hash__(self):
        return hash(f"{self.error_type}:{self.error_message[:100]}:{self.file_path}")


@dataclass
class Diagnosis:
    """Result of analyzing an Issue"""
    issue_id: str
    root_cause: str
    confidence: float  # 0.0 - 1.0
    suggested_fix: str
    risk_level: RiskLevel
    fix_complexity: str = "low"  # low, medium, high
    requires_approval: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def can_auto_apply(self, threshold: RiskLevel = RiskLevel.LOW) -> bool:
        """
        Check if this diagnosis can be auto-applied based on risk AND confidence
        
        Updated 2026-04-01: Both risk AND confidence must meet thresholds
        """
        # NEW: Confidence check - must be >= 90% for auto-apply
        meets_confidence = self.confidence >= ConfidenceThresholds.AUTO_APPLY_MIN_CONFIDENCE
        meets_risk = self.risk_level.value <= ConfidenceThresholds.AUTO_APPLY_MAX_RISK.value
        not_blocked = not self.requires_approval
        
        return meets_confidence and meets_risk and not_blocked
    
    def needs_pre_flight_check(self) -> bool:
        """
        Check if this diagnosis needs a pre-flight safety check
        
        Returns True if confidence is below PRE_FLIGHT_THRESHOLD (0.85)
        but above HUMAN_REVIEW_REQUIRED (0.70)
        """
        return (ConfidenceThresholds.HUMAN_REVIEW_REQUIRED <= self.confidence 
                < ConfidenceThresholds.PRE_FLIGHT_THRESHOLD)
    
    def get_safety_info(self) -> Dict[str, Any]:
        """
        Get detailed safety information for pre-flight check
        """
        return {
            "confidence": self.confidence,
            "confidence_tier": "HIGH" if self.confidence >= 0.90 else "MEDIUM" if self.confidence >= 0.70 else "LOW",
            "risk_level": self.risk_level.name,
            "auto_apply_eligible": self.can_auto_apply(),
            "pre_flight_required": self.needs_pre_flight_check(),
            "human_review_required": self.confidence < ConfidenceThresholds.HUMAN_REVIEW_REQUIRED,
            "recommended_action": self._get_recommended_action(),
            "safety_warnings": self._get_safety_warnings()
        }
    
    def _get_recommended_action(self) -> str:
        """Get recommended action based on confidence and risk"""
        if self.can_auto_apply():
            return "✅ Auto-Apply: High confidence, low risk"
        elif self.needs_pre_flight_check():
            return "⚠️  Pre-Flight Check: Review details before applying"
        elif self.confidence < ConfidenceThresholds.HUMAN_REVIEW_REQUIRED:
            return "🛑 Human Review Required: Confidence too low for automation"
        else:
            return "👤 Manual Approval: Click Apply to execute"
    
    def _get_safety_warnings(self) -> List[str]:
        """Get safety warnings for this diagnosis"""
        warnings = []
        
        if self.confidence < 0.80:
            warnings.append(f"Low confidence ({self.confidence:.0%}) - fix may not resolve issue")
        
        if self.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            warnings.append(f"{self.risk_level.name} risk - could cause system instability")
        
        if self.fix_complexity == "high":
            warnings.append("Complex fix - may have unintended side effects")
        
        if "timeout" in self.root_cause.lower():
            warnings.append("Timeout issues may have multiple causes - verify root cause")
        
        if "connection" in self.root_cause.lower():
            warnings.append("Connection issues may be environmental - check network status")
        
        return warnings


# ═════════════════════════════════════════════════════════════════════════════
# Strategy Protocol
# ═════════════════════════════════════════════════════════════════════════════

class DiagnosisStrategy(Protocol):
    """Protocol for pluggable diagnosis strategies"""
    def can_diagnose(self, issue: Issue) -> bool: ...
    def diagnose(self, issue: Issue, kb: Optional[Any]) -> Optional[Diagnosis]: ...
    def name(self) -> str: ...


# ═════════════════════════════════════════════════════════════════════════════
# Strategy Implementations
# ═════════════════════════════════════════════════════════════════════════════

class PatternMatchStrategy:
    """
    Fast diagnosis via regex pattern matching against known errors.
    ~1ms latency - use this first!
    """
    
    PATTERNS = {
        "ModuleNotFoundError": {
            "pattern": r"No module named ['\"]?(\w+)['\"]?",
            "root_cause": "Missing dependency: {module}",
            "fix": "Add '{module}' to requirements.txt and run 'pip install {module}'",
            "risk": RiskLevel.LOW,
            "confidence": 0.95
        },
        "ImportError": {
            "pattern": r"cannot import name ['\"]?(\w+)['\"]?",
            "root_cause": "Import error for: {name}",
            "fix": "Check import statements for circular dependencies or typos",
            "risk": RiskLevel.MEDIUM,
            "confidence": 0.85
        },
        "AssertionError": {
            "pattern": r"AssertionError",
            "root_cause": "Test assertion failed",
            "fix": "Review test logic; consider if assertion is too strict",
            "risk": RiskLevel.LOW,
            "confidence": 0.80
        },
        "KeyError": {
            "pattern": r"KeyError:\s*['\"]?(\w+)['\"]?",
            "root_cause": "Missing key in dictionary: {key}",
            "fix": "Use dict.get('{key}') or add key existence check",
            "risk": RiskLevel.LOW,
            "confidence": 0.90
        },
        "IndexError": {
            "pattern": r"IndexError",
            "root_cause": "List index out of range",
            "fix": "Check list bounds before accessing index; use len() check",
            "risk": RiskLevel.LOW,
            "confidence": 0.90
        },
        "TimeoutError": {
            "pattern": r"timeout|timed out|Timeout",
            "root_cause": "Operation exceeded time limit",
            "fix": "Increase timeout or optimize operation; consider async",
            "risk": RiskLevel.MEDIUM,
            "confidence": 0.75
        },
        "ConnectionRefusedError": {
            "pattern": r"Connection refused",
            "root_cause": "Service not listening on expected port",
            "fix": "Check if service is running; verify port configuration",
            "risk": RiskLevel.MEDIUM,
            "confidence": 0.85
        },
        "FileNotFoundError": {
            "pattern": r"No such file or directory: ['\"]?([^'\"]+)['\"]?",
            "root_cause": "Missing file: {path}",
            "fix": "Create file or check path; verify working directory",
            "risk": RiskLevel.LOW,
            "confidence": 0.90
        },
        "AttributeError": {
            "pattern": r"AttributeError: ['\"]?(\w+)['\"]?",
            "root_cause": "Attribute not found: {attribute}",
            "fix": "Check object type; verify attribute name spelling",
            "risk": RiskLevel.LOW,
            "confidence": 0.85
        },
        "SyntaxError": {
            "pattern": r"SyntaxError",
            "root_cause": "Python syntax error in code",
            "fix": "Check for missing colons, brackets, or quotes",
            "risk": RiskLevel.LOW,
            "confidence": 0.80
        },
        "IndentationError": {
            "pattern": r"IndentationError",
            "root_cause": "Inconsistent indentation",
            "fix": "Use spaces (not tabs) consistently; check indentation levels",
            "risk": RiskLevel.LOW,
            "confidence": 0.95
        },
        "TypeError": {
            "pattern": r"TypeError",
            "root_cause": "Type mismatch in operation",
            "fix": "Check argument types; consider type conversion",
            "risk": RiskLevel.MEDIUM,
            "confidence": 0.70
        },
        "ValueError": {
            "pattern": r"ValueError",
            "root_cause": "Invalid value for operation",
            "fix": "Validate input values before use",
            "risk": RiskLevel.MEDIUM,
            "confidence": 0.75
        },
        "ZeroDivisionError": {
            "pattern": r"ZeroDivisionError",
            "root_cause": "Division by zero",
            "fix": "Add check: if denominator != 0 before division",
            "risk": RiskLevel.LOW,
            "confidence": 0.95
        },
        "PermissionError": {
            "pattern": r"PermissionError",
            "root_cause": "Insufficient file/directory permissions",
            "fix": "Check file permissions; run with appropriate privileges",
            "risk": RiskLevel.MEDIUM,
            "confidence": 0.85
        },
    }
    
    def can_diagnose(self, issue: Issue) -> bool:
        return issue.error_type in self.PATTERNS
    
    def diagnose(self, issue: Issue, kb: Optional[Any]) -> Optional[Diagnosis]:
        pattern_config = self.PATTERNS[issue.error_type]
        match = re.search(pattern_config["pattern"], issue.error_message, re.I)
        
        # Extract variables from regex groups
        vars_dict = {}
        if match:
            if match.groups():
                # Map groups to named variables
                group_names = ['module', 'name', 'key', 'path', 'attribute']
                for i, val in enumerate(match.groups()):
                    name = group_names[i] if i < len(group_names) else f"group_{i}"
                    vars_dict[name] = val
        
        # Format root cause and fix
        try:
            root_cause = pattern_config["root_cause"].format(**vars_dict)
            suggested_fix = pattern_config["fix"].format(**vars_dict)
        except KeyError:
            # Fallback if template variables don't match
            root_cause = pattern_config["root_cause"]
            suggested_fix = pattern_config["fix"]
        
        return Diagnosis(
            issue_id=issue.id,
            root_cause=root_cause,
            confidence=pattern_config["confidence"],
            suggested_fix=suggested_fix,
            risk_level=pattern_config["risk"],
            fix_complexity="low",
            requires_approval=pattern_config["risk"] != RiskLevel.LOW,  # LOW risk = auto-apply
            metadata={
                "strategy": "pattern_match",
                "pattern": pattern_config["pattern"],
                "matched_vars": vars_dict
            }
        )
    
    def name(self) -> str:
        return "pattern_match"


class KnowledgeBaseStrategy:
    """
    Diagnosis via similarity search in historical knowledge.
    ~10-50ms latency - use when patterns fail.
    """
    
    def __init__(self, similarity_threshold: float = 0.7):
        self.similarity_threshold = similarity_threshold
    
    def can_diagnose(self, issue: Issue) -> bool:
        return True  # Always try, may not find matches
    
    def diagnose(self, issue: Issue, kb: Optional[Any]) -> Optional[Diagnosis]:
        if not kb:
            return None
        
        # Search for similar historical issues
        query = f"{issue.error_type}: {issue.error_message[:200]}"
        
        # Simplified KB search - in production use vector similarity
        if hasattr(kb, 'search'):
            results = kb.search(query, limit=1)
            if results and len(results) > 0:
                entry = results[0]
                confidence = entry.get('similarity', 0.8)
                
                if confidence >= self.similarity_threshold:
                    return Diagnosis(
                        issue_id=issue.id,
                        root_cause=entry.get('root_cause', 'Unknown root cause'),
                        confidence=confidence,
                        suggested_fix=entry.get('solution', 'No known solution'),
                        risk_level=RiskLevel[entry.get('risk_level', 'MEDIUM')],
                        fix_complexity=entry.get('complexity', 'medium'),
                        requires_approval=entry.get('requires_approval', True),
                        metadata={
                            "strategy": "knowledge_base",
                            "kb_entry_id": entry.get('id'),
                            "similarity": confidence
                        }
                    )
        
        return None
    
    def name(self) -> str:
        return "knowledge_base"


class LLMDiagnosisStrategy:
    """
    Fallback diagnosis via LLM analysis.
    ~500ms-2s latency - use for complex/unknown errors.
    """
    
    def __init__(self, ipc_bridge_path: Optional[str] = None):
        self.ipc_bridge_path = ipc_bridge_path
    
    def can_diagnose(self, issue: Issue) -> bool:
        # Use LLM for high-severity or unknown errors
        return issue.severity in ["high", "critical"] or issue.error_type not in PatternMatchStrategy.PATTERNS
    
    def diagnose(self, issue: Issue, kb: Optional[Any]) -> Optional[Diagnosis]:
        # For now: return structured placeholder
        # In production: call IPC bridge with LLM prompt
        return Diagnosis(
            issue_id=issue.id,
            root_cause=f"Complex error requiring analysis: {issue.error_type}",
            confidence=0.6,
            suggested_fix=f"1) Check logs 2) Review recent changes 3) Test in isolation. Error: {issue.error_message[:150]}...",
            risk_level=RiskLevel.MEDIUM,
            fix_complexity="high",
            requires_approval=True,  # Always require approval for LLM
            metadata={
                "strategy": "llm_fallback",
                "note": "IPC-LLM integration pending",
                "ipc_path": self.ipc_bridge_path
            }
        )
    
    def name(self) -> str:
        return "llm_fallback"


# ═════════════════════════════════════════════════════════════════════════════
# Main DiagnosisEngine
# ═════════════════════════════════════════════════════════════════════════════

class DiagnosisEngine:
    """
    Orchestrates multiple diagnosis strategies.
    Strategy Pattern + Learning from outcomes.
    """
    
    def __init__(
        self,
        knowledge_base: Optional[Any] = None,
        auto_apply_threshold: RiskLevel = RiskLevel.LOW,
        enable_llm: bool = False
    ):
        self.kb = knowledge_base
        self.auto_apply_threshold = auto_apply_threshold
        self.diagnosis_count = 0
        self.success_count = 0
        
        # Register strategies in priority order (fastest first)
        self._strategies: List[DiagnosisStrategy] = [
            PatternMatchStrategy(),
            KnowledgeBaseStrategy(),
        ]
        
        if enable_llm:
            self._strategies.append(LLMDiagnosisStrategy())
        
        # Track diagnosis history for learning
        self._diagnosis_history: List[Dict] = []
    
    def diagnose(self, issue: Issue) -> Optional[Diagnosis]:
        """
        Analyze an issue using registered strategies.
        Returns first successful diagnosis or None.
        """
        start_time = datetime.utcnow()
        
        for strategy in self._strategies:
            if not strategy.can_diagnose(issue):
                continue
            
            try:
                diagnosis = strategy.diagnose(issue, self.kb)
                if diagnosis:
                    latency_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
                    
                    self.diagnosis_count += 1
                    self._record_diagnosis(issue, diagnosis, strategy.name(), latency_ms)
                    
                    logger.info(f"✅ Diagnosed via {strategy.name()}: {diagnosis.root_cause[:80]}...")
                    return diagnosis
                    
            except Exception as e:
                logger.warning(f"Strategy {strategy.name()} failed: {e}")
                continue
        
        logger.warning(f"❌ No diagnosis found for issue {issue.id}")
        return None
    
    def _record_diagnosis(self, issue: Issue, diagnosis: Diagnosis, strategy: str, latency_ms: float):
        """Record diagnosis for learning and metrics"""
        entry = {
            "issue_id": issue.id,
            "error_type": issue.error_type,
            "strategy": strategy,
            "confidence": diagnosis.confidence,
            "risk_level": diagnosis.risk_level.name,
            "latency_ms": latency_ms,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self._diagnosis_history.append(entry)
        
        # Keep history bounded
        if len(self._diagnosis_history) > 1000:
            self._diagnosis_history = self._diagnosis_history[-1000:]
        
        # Add to knowledge base if high confidence
        if self.kb and diagnosis.confidence > 0.85:
            self._add_to_kb(issue, diagnosis, strategy)
    
    def _add_to_kb(self, issue: Issue, diagnosis: Diagnosis, strategy: str):
        """Add successful diagnosis to knowledge base for future matching"""
        if hasattr(self.kb, 'add'):
            self.kb.add({
                "error_type": issue.error_type,
                "error_pattern": issue.error_message[:200],
                "root_cause": diagnosis.root_cause,
                "solution": diagnosis.suggested_fix,
                "risk_level": diagnosis.risk_level.name,
                "strategy": strategy,
                "confidence": diagnosis.confidence,
            })
    
    def record_healing_result(self, issue_id: str, success: bool, applied_fix: str):
        """Record whether a diagnosis-led healing succeeded"""
        for entry in self._diagnosis_history:
            if entry["issue_id"] == issue_id:
                entry["healing_success"] = success
                entry["applied_fix"] = applied_fix
                if success:
                    self.success_count += 1
                break
    
    def get_stats(self, days: int = 7) -> Dict[str, Any]:
        """Generate statistics about diagnosis performance"""
        cutoff = datetime.utcnow().timestamp() - (days * 86400)
        recent = [d for d in self._diagnosis_history 
                 if datetime.fromisoformat(d["timestamp"]).timestamp() > cutoff]
        
        if not recent:
            return {"status": "no_data", "period_days": days}
        
        # Calculate metrics
        by_strategy = {}
        for d in recent:
            strat = d["strategy"]
            by_strategy.setdefault(strat, []).append(d)
        
        total_with_healing = sum(1 for d in recent if "healing_success" in d)
        successful_healings = sum(1 for d in recent if d.get("healing_success"))
        
        return {
            "period_days": days,
            "total_diagnoses": len(recent),
            "by_strategy": {
                name: {
                    "count": len(entries),
                    "avg_confidence": sum(e["confidence"] for e in entries) / len(entries),
                }
                for name, entries in by_strategy.items()
            },
            "avg_confidence_overall": sum(d["confidence"] for d in recent) / len(recent),
            "high_confidence_diagnoses": sum(1 for d in recent if d["confidence"] > 0.9),
            "healing_success_rate": successful_healings / total_with_healing if total_with_healing > 0 else 0,
            "auto_applicable": sum(1 for d in recent if d["risk_level"] == "LOW"),
        }
    
    def register_strategy(self, strategy: DiagnosisStrategy, priority: int = 1):
        """Add a custom diagnosis strategy"""
        if priority <= 0:
            self._strategies.insert(0, strategy)
        else:
            self._strategies.insert(min(priority, len(self._strategies)), strategy)
        
        logger.info(f"🔧 Registered strategy: {strategy.name()}")


# ═════════════════════════════════════════════════════════════════════════════
# Duplicate Detection (Standalone Functions)
# ═════════════════════════════════════════════════════════════════════════════

def group_pending_diagnoses(pending: List[Dict]) -> List[Dict]:
    """
    Group similar pending diagnoses by error_type + file_path.
    Returns grouped items with count and representative diagnosis.
    """
    groups = {}
    
    for item in pending:
        diagnosis = item["diagnosis"]
        issue = item["issue"]
        
        # Create grouping key
        key = f"{issue.error_type}:{issue.file_path or 'unknown'}"
        
        if key not in groups:
            groups[key] = {
                "key": key,
                "error_type": issue.error_type,
                "file_path": issue.file_path,
                "count": 0,
                "items": [],
                "representative": item,  # First occurrence is representative
                "first_seen": issue.timestamp if hasattr(issue, 'timestamp') else datetime.utcnow(),
                "risk_level": diagnosis.risk_level if hasattr(diagnosis, 'risk_level') else RiskLevel.MEDIUM
            }
        
        groups[key]["count"] += 1
        groups[key]["items"].append(item)
    
    # Convert to list and sort by count (descending) then risk (descending)
    grouped = sorted(
        groups.values(),
        key=lambda g: (g["count"], g["risk_level"].value if hasattr(g["risk_level"], 'value') else 0),
        reverse=True
    )
    
    return grouped


def get_duplicate_stats(pending: List[Dict]) -> Dict:
    """Get statistics about duplicates in pending diagnoses"""
    grouped = group_pending_diagnoses(pending)
    
    total = len(pending)
    unique = len(grouped)
    duplicates = total - unique
    
    return {
        "total_issues": total,
        "unique_groups": unique,
        "duplicates": duplicates,
        "duplicate_rate": duplicates / max(1, total),
        "groups": grouped
    }


# ═════════════════════════════════════════════════════════════════════════════
# Simple Knowledge Base (for testing)
# ═════════════════════════════════════════════════════════════════════════════

class SimpleKnowledgeBase:
    """In-memory knowledge base for testing"""
    
    def __init__(self):
        self._entries: List[Dict] = []
    
    def add(self, entry: Dict):
        self._entries.append(entry)
    
    def search(self, query: str, limit: int = 5) -> List[Dict]:
        """Simple keyword-based search"""
        query_lower = query.lower()
        matches = []
        
        for entry in self._entries:
            score = 0
            if query_lower in entry.get("error_type", "").lower():
                score += 0.5
            if query_lower in entry.get("error_pattern", "").lower():
                score += 0.3
            if query_lower in entry.get("root_cause", "").lower():
                score += 0.2
            
            if score > 0:
                matches.append({**entry, "similarity": min(score, 1.0)})
        
        matches.sort(key=lambda x: x["similarity"], reverse=True)
        return matches[:limit]


# ═════════════════════════════════════════════════════════════════════════════
# Convenience Functions
# ═════════════════════════════════════════════════════════════════════════════

def quick_diagnose(error_type: str, error_message: str, file_path: str = None) -> Optional[Diagnosis]:
    """Quick diagnosis without setting up full engine"""
    engine = DiagnosisEngine()
    issue = Issue(
        id=f"quick_{datetime.utcnow().timestamp()}",
        error_type=error_type,
        error_message=error_message,
        file_path=file_path
    )
    return engine.diagnose(issue)


# ═════════════════════════════════════════════════════════════════════════════
# Example Usage (when run directly)
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Demo test
    engine = DiagnosisEngine()
    
    test_issues = [
        Issue("1", "ModuleNotFoundError", "No module named 'yaml'", "app.py"),
        Issue("2", "KeyError", "KeyError: 'user_id'", "auth.py"),
        Issue("3", "TimeoutError", "Connection timed out after 30s", "api.py"),
        Issue("4", "UnknownError", "Something mysterious happened", "unknown.py"),
    ]
    
    print("🔍 DiagnosisEngine Test\n" + "="*50)
    
    for issue in test_issues:
        diagnosis = engine.diagnose(issue)
        if diagnosis:
            print(f"\n✅ {issue.error_type}:")
            print(f"   Cause: {diagnosis.root_cause}")
            print(f"   Fix: {diagnosis.suggested_fix}")
            print(f"   Confidence: {diagnosis.confidence:.0%}")
            print(f"   Auto-Apply: {diagnosis.can_auto_apply()}")
        else:
            print(f"\n❌ {issue.error_type}: No diagnosis")
    
    print(f"\n📊 Stats: {engine.diagnosis_count} diagnoses made")
