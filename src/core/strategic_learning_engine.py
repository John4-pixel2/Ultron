"""
🧠 STRATEGIC LEARNING ENGINE - Background Supervisor

Learns silently from user activities, builds trust through validation,
and maintains 100% user control with intelligent confidence scoring.

Runs in background while user focuses on "right things at right spaces".
"""

import json
import hashlib
import logging
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import asyncio


logger = logging.getLogger(__name__)


class FixOutcome(Enum):
    """Outcome of an auto-fix attempt"""
    ACCEPTED = "accepted"      # User kept the fix
    REJECTED = "rejected"      # User reverted the fix
    MODIFIED = "modified"      # User changed the fix
    PENDING = "pending"        # Still waiting for feedback


@dataclass
class StylePattern:
    """A learned coding style pattern"""
    pattern_type: str          # e.g., "indentation", "naming", "spacing"
    context: str               # e.g., "function_def", "class_method"
    user_preference: str       # What the user actually does
    frequency: int = 1         # How often seen
    confidence: float = 0.5    # 0.0-1.0 confidence in this pattern
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)


@dataclass
class FixAttempt:
    """Record of an auto-fix attempt"""
    fix_id: str
    file_path: str
    issue_type: str            # e.g., "E501", "syntax_error"
    original_content: str
    proposed_fix: str
    applied_at: datetime = field(default_factory=datetime.now)
    outcome: FixOutcome = FixOutcome.PENDING
    user_feedback: Optional[str] = None
    validated_at: Optional[datetime] = None


@dataclass
class LearningSession:
    """A learning session tracking multiple fixes"""
    session_id: str
    start_time: datetime = field(default_factory=datetime.now)
    fixes: List[FixAttempt] = field(default_factory=list)
    files_modified: List[str] = field(default_factory=list)
    success_rate: float = 0.0


class StrategicLearningEngine:
    """
    Background learning engine that:
    1. Tracks auto-fix acceptance/rejection
    2. Builds user style profile
    3. Calculates confidence scores
    4. Only interrupts when confidence < threshold
    """

    def __init__(self, learning_dir: str = ".learning_data"):
        self.learning_dir = Path(learning_dir)
        self.learning_dir.mkdir(exist_ok=True)

        # Data stores
        self.style_patterns: Dict[str, StylePattern] = {}
        self.fix_history: List[FixAttempt] = []
        self.sessions: List[LearningSession] = []

        # Confidence thresholds
        self.AUTO_FIX_THRESHOLD = 0.85      # Auto-apply if confidence >= this
        self.ASK_THRESHOLD = 0.60           # Ask user if confidence >= this
        # Below ASK_THRESHOLD: silently skip

        # Load existing learning data
        self._load_learning_data()

        logger.info("🧠 Strategic Learning Engine initialized")

    def _load_learning_data(self):
        """Load previous learning from disk"""
        style_file = self.learning_dir / "style_patterns.json"
        fixes_file = self.learning_dir / "fix_history.json"
        metrics_file = self.learning_dir / "learning_metrics.json"

        if style_file.exists():
            with open(style_file) as f:
                data = json.load(f)
                self.style_patterns = {
                    k: StylePattern(**v) for k, v in data.items()
                }

        if fixes_file.exists():
            with open(fixes_file) as f:
                data = json.load(f)
                self.fix_history = [FixAttempt(**f) for f in data]

        logger.info(f"📚 Loaded {len(self.style_patterns)} style patterns")
        logger.info(f"📚 Loaded {len(self.fix_history)} fix attempts")

    def _save_learning_data(self):
        """Persist learning to disk"""
        style_file = self.learning_dir / "style_patterns.json"
        fixes_file = self.learning_dir / "fix_history.json"

        with open(style_file, 'w') as f:
            json.dump(
                {k: asdict(v) for k, v in self.style_patterns.items()},
                f, indent=2, default=str
            )

        with open(fixes_file, 'w') as f:
            json.dump(
                [asdict(f) for f in self.fix_history],
                f, indent=2, default=str
            )

    def record_fix_attempt(self, file_path: str, issue_type: str,
                          original: str, proposed: str) -> str:
        """Record a fix attempt and return fix_id for tracking"""
        fix_id = hashlib.md5(
            f"{file_path}:{issue_type}:{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]

        attempt = FixAttempt(
            fix_id=fix_id,
            file_path=file_path,
            issue_type=issue_type,
            original_content=original,
            proposed_fix=proposed,
        )

        self.fix_history.append(attempt)
        self._save_learning_data()

        logger.debug(f"📝 Recorded fix attempt {fix_id} for {issue_type}")
        return fix_id

    def record_fix_outcome(self, fix_id: str, outcome: FixOutcome,
                          feedback: Optional[str] = None):
        """Record user feedback on a fix"""
        for fix in self.fix_history:
            if fix.fix_id == fix_id:
                fix.outcome = outcome
                fix.user_feedback = feedback
                fix.validated_at = datetime.now()

                # Update confidence for this issue type
                self._update_confidence(fix.issue_type, outcome)

                logger.info(f"✅ Fix {fix_id} marked as {outcome.value}")
                self._save_learning_data()
                return True

        return False

    def _update_confidence(self, issue_type: str, outcome: FixOutcome):
        """Update confidence scores based on outcome"""
        # Get all attempts for this issue type
        attempts = [f for f in self.fix_history if f.issue_type == issue_type]
        outcomes = [f.outcome for f in attempts if f.outcome != FixOutcome.PENDING]

        if not outcomes:
            return

        # Calculate success rate
        successes = sum(1 for o in outcomes if o == FixOutcome.ACCEPTED)
        total = len(outcomes)
        success_rate = successes / total

        # Update confidence (with smoothing)
        confidence_key = f"fix_confidence:{issue_type}"
        if confidence_key not in self.style_patterns:
            self.style_patterns[confidence_key] = StylePattern(
                pattern_type="fix_confidence",
                context=issue_type,
                user_preference=str(success_rate),
                confidence=success_rate,
            )
        else:
            pattern = self.style_patterns[confidence_key]
            # Exponential moving average
            pattern.confidence = 0.7 * pattern.confidence + 0.3 * success_rate
            pattern.user_preference = str(success_rate)
            pattern.last_seen = datetime.now()
            pattern.frequency = total

        logger.info(f"📊 {issue_type} confidence: {success_rate:.2%} "
                   f"(smoothed: {self.style_patterns[confidence_key].confidence:.2%})")

    def get_fix_confidence(self, issue_type: str) -> float:
        """Get current confidence for fixing a specific issue type"""
        confidence_key = f"fix_confidence:{issue_type}"
        if confidence_key in self.style_patterns:
            return self.style_patterns[confidence_key].confidence

        # No data yet - check similar issue types
        similar = [p for p in self.style_patterns.values()
                  if p.pattern_type == "fix_confidence"
                  and issue_type.split("_")[0] in p.context]

        if similar:
            return sum(p.confidence for p in similar) / len(similar)

        return 0.5  # Default: uncertain

    def should_auto_fix(self, issue_type: str) -> Tuple[bool, float]:
        """
        Determine if we should auto-fix or ask user.
        Returns: (should_auto_fix, confidence_score)
        """
        confidence = self.get_fix_confidence(issue_type)

        if confidence >= self.AUTO_FIX_THRESHOLD:
            return True, confidence
        elif confidence >= self.ASK_THRESHOLD:
            return False, confidence  # Ask user
        else:
            return False, confidence  # Skip silently

    def extract_style_from_edit(self, file_path: str, before: str, after: str,
                                context: str = "general"):
        """
        Learn user style from a manual edit (before/after comparison)
        """
        # Simple diff analysis
        if before == after:
            return

        # Look for patterns
        patterns_found = self._analyze_diff(before, after, context)

        for pattern_type, preference in patterns_found:
            key = f"{pattern_type}:{context}"

            if key in self.style_patterns:
                existing = self.style_patterns[key]
                if existing.user_preference == preference:
                    existing.frequency += 1
                    existing.confidence = min(0.95, existing.confidence + 0.05)
                else:
                    # Preference changed - decrease confidence
                    existing.confidence *= 0.8
                    existing.user_preference = preference
                existing.last_seen = datetime.now()
            else:
                self.style_patterns[key] = StylePattern(
                    pattern_type=pattern_type,
                    context=context,
                    user_preference=preference,
                    confidence=0.6,  # Start with moderate confidence
                )

        self._save_learning_data()

    def _analyze_diff(self, before: str, after: str,
                     context: str) -> List[Tuple[str, str]]:
        """Analyze differences to extract style patterns"""
        patterns = []

        # Check indentation style
        before_lines = before.split('\n')
        after_lines = after.split('\n')

        if len(before_lines) == len(after_lines):
            for b_line, a_line in zip(before_lines, after_lines):
                if b_line != a_line:
                    # Check for quote style changes
                    if '"' in b_line and "'" in a_line and b_line.count('"') == a_line.count("'"):
                        patterns.append(("quote_style", "single"))
                    elif "'" in b_line and '"' in a_line and b_line.count("'") == a_line.count('"'):
                        patterns.append(("quote_style", "double"))

                    # Check for spacing around operators
                    if ' = ' in b_line and '=' in a_line.replace(' ', ''):
                        patterns.append(("operator_spacing", "compact"))
                    elif '=' in b_line.replace(' ', '') and ' = ' in a_line:
                        patterns.append(("operator_spacing", "spaced"))

        return patterns

    def get_user_style_profile(self) -> Dict[str, Any]:
        """Get current learned style profile"""
        return {
            "total_patterns_learned": len(self.style_patterns),
            "high_confidence_patterns": len([p for p in self.style_patterns.values()
                                             if p.confidence >= self.AUTO_FIX_THRESHOLD]),
            "fix_success_rate": self._calculate_overall_success_rate(),
            "issue_type_confidences": {
                p.context: p.confidence
                for p in self.style_patterns.values()
                if p.pattern_type == "fix_confidence"
            },
            "style_preferences": {
                p.pattern_type: p.user_preference
                for p in self.style_patterns.values()
                if p.pattern_type != "fix_confidence"
            },
        }

    def _calculate_overall_success_rate(self) -> float:
        """Calculate overall auto-fix acceptance rate"""
        validated = [f for f in self.fix_history
                    if f.outcome != FixOutcome.PENDING]
        if not validated:
            return 0.0

        accepted = sum(1 for f in validated if f.outcome == FixOutcome.ACCEPTED)
        return accepted / len(validated)

    def generate_learning_report(self) -> str:
        """Generate a human-readable learning report"""
        profile = self.get_user_style_profile()

        report = f"""
🧠 STRATEGIC LEARNING REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

📊 LEARNING STATISTICS:
   Patterns Learned: {profile['total_patterns_learned']}
   High Confidence: {profile['high_confidence_patterns']}
   Fix Success Rate: {profile['fix_success_rate']:.1%}

✅ AUTO-FIX CONFIDENCE BY ISSUE TYPE:
"""
        for issue, conf in profile['issue_type_confidences'].items():
            status = "✅ AUTO" if conf >= self.AUTO_FIX_THRESHOLD else \
                    "❓ ASK" if conf >= self.ASK_THRESHOLD else "⏭️ SKIP"
            report += f"   {issue}: {conf:.1%} {status}\n"

        report += f"\n🎨 LEARNED STYLE PREFERENCES:\n"
        for pattern_type, preference in profile['style_preferences'].items():
            report += f"   {pattern_type}: {preference}\n"

        return report


# Background Supervisor that runs silently
class BackgroundSupervisor:
    """
    Runs in background, observes activities, learns patterns,
    only interrupts when necessary with high-value suggestions.
    """

    def __init__(self, learning_engine: StrategicLearningEngine):
        self.learning = learning_engine
        self.running = False
        self.observed_edits: List[Dict] = []

    async def start(self):
        """Start background supervision"""
        self.running = True
        logger.info("🎯 Background Supervisor started")

        while self.running:
            await self._process_observed_edits()
            await asyncio.sleep(5)  # Check every 5 seconds

    def stop(self):
        """Stop background supervision"""
        self.running = False
        logger.info("🛑 Background Supervisor stopped")

    def record_observed_edit(self, file_path: str, before_hash: str,
                            after_hash: str, edit_context: str):
        """Record an edit for later analysis"""
        self.observed_edits.append({
            "file_path": file_path,
            "before_hash": before_hash,
            "after_hash": after_hash,
            "context": edit_context,
            "timestamp": datetime.now(),
        })

    async def _process_observed_edits(self):
        """Process observed edits to learn patterns"""
        # TODO: Implement async learning from edits
        pass


# Convenience function for integration
def create_learning_engine() -> StrategicLearningEngine:
    """Factory function to create a learning engine"""
    return StrategicLearningEngine()
