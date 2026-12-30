"""
Code Auditor Agent v2

Framework-integrierter Agent für Code-Quality-Audits mit:
• AgentRouter-Kompatibilität
• Strukturierte Violation-Reports
• Self-Awareness Integration
• Knowledge-Base Sync für Pattern-Learning
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import io
import re
import sys
from contextlib import redirect_stdout
from glob import glob

from pylint.lint import Run

# Imports mit Fallback
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@dataclass
class Violation:
    """Strukturierte Code-Verletzung"""
    line: int
    column: int
    type: str  # error, warning, convention, refactor
    code: str  # z.B. "E1101"
    message: str
    file: str


@dataclass
class AuditReport:
    """Strukturierter Audit-Report"""
    file_path: str
    score: float
    violations: List[Violation] = field(default_factory=list)
    risk_level: int = 1  # 1=LOW, 2=MEDIUM, 3=HIGH
    auto_fixable: List[Violation] = field(default_factory=list)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = field(default_factory=dict)


class CodeAuditorAgent:
    """Framework-integrierter Code Quality Auditor"""

    def __init__(
        self,
        metrics: Optional[Any] = None,
        self_awareness: Optional[Any] = None,
        knowledge_base: Optional[Any] = None,
    ):
        self.metrics = metrics
        self.self_awareness = self_awareness
        self.knowledge_base = knowledge_base
        self._violation_cache: Dict[str, AuditReport] = {}

    def audit_file(
        self,
        file_path: str,
        use_cache: bool = True,
        min_score_threshold: float = 7.0,
    ) -> AuditReport:
        """Audit a file with framework integration"""
        path = Path(file_path).resolve()

        # Cache-Check
        if use_cache and str(path) in self._violation_cache:
            return self._violation_cache[str(path)]

        try:
            # Pylint mit Text-Output parsen (robustere Methode)
            with io.StringIO() as buf, redirect_stdout(buf):
                Run([str(path), '--output-format=text'], exit=False)
                stdout_str = buf.getvalue()

            # Score extrahieren
            score_match = re.search(r'Your code has been rated at (-?\d+\.\d+)/10', stdout_str)
            score = float(score_match.group(1)) if score_match else 0.0

            # Violations parsen (aus Pylint Text-Output)
            violations = self._parse_violations_from_text(stdout_str, str(path))

            # Risk-Level bestimmen
            risk_level = self._assess_risk(violations, score)

            # Auto-fixable identifizieren
            auto_fixable = self._identify_auto_fixable(violations)

            report = AuditReport(
                file_path=str(path),
                score=score,
                violations=violations,
                risk_level=risk_level,
                auto_fixable=auto_fixable,
                metadata={'total_lines': self._count_lines(path), 'raw_output': stdout_str[:500]}
            )

            # Cache speichern
            self._violation_cache[str(path)] = report

            # Metrics tracken
            if self.metrics:
                try:
                    self.metrics.record_gauge("code.quality.score", score)
                    self.metrics.increment_counter("code.audits.completed")
                except:
                    pass

            # Self-Awareness Reflection triggeren bei schlechtem Score
            if score < min_score_threshold and self.self_awareness:
                self._trigger_reflection(report)

            # Knowledge-Base Sync für Pattern-Learning
            if self.knowledge_base and violations:
                self._sync_knowledge_base(report)

            return report

        except Exception as e:
            return AuditReport(
                file_path=str(path),
                score=0.0,
                risk_level=3,
                metadata={'error': str(e), 'status': 'AUDIT_FAILED'}
            )

    def _parse_violations_from_text(self, output: str, file_path: str) -> List[Violation]:
        """Parse Pylint Text output to structured Violations"""
        violations = []
        pattern = r'^(.*?):(\d+):(\d+):\s*(\w+):\s*(.*?)\s*\(([A-Z]\d{4})\)$'

        for line in output.split('\n'):
            match = re.match(pattern, line.strip())
            if match:
                file_part, line_num, col_num, vtype, message, code = match.groups()
                violations.append(Violation(
                    line=int(line_num),
                    column=int(col_num),
                    type=vtype.lower(),
                    code=code,
                    message=message,
                    file=file_part if file_part else file_path
                ))
        return violations

    def _count_lines(self, path: Path) -> int:
        """Count lines in file"""
        try:
            return len(path.read_text().splitlines())
        except:
            return 0

    def _assess_risk(self, violations: List[Violation], score: float) -> int:
        """Risk-Level für Approval-Flow bestimmen (1=LOW, 2=MEDIUM, 3=HIGH)"""
        error_count = sum(1 for v in violations if v.type == 'error')
        if score < 5.0 or error_count > 5:
            return 3
        elif score < 7.0 or error_count > 2:
            return 2
        return 1

    def _identify_auto_fixable(self, violations: List[Violation]) -> List[Violation]:
        """Identifiziere automatisch fixbare Violations"""
        auto_fix_codes = ['C0301', 'C0303', 'C0304', 'C0305',
                         'W0611', 'W0612', 'W0613',
                         'W291', 'W292', 'W293']
        return [v for v in violations if v.code in auto_fix_codes]

    def _trigger_reflection(self, report: AuditReport) -> None:
        """Self-Awareness Reflection bei schlechtem Score"""
        if self.self_awareness:
            try:
                self.self_awareness.record_event(
                    "code.quality.low_score",
                    {"file": report.file_path, "score": report.score}
                )
            except:
                pass

    def _sync_knowledge_base(self, report: AuditReport) -> None:
        """Häufige Violations als Pattern speichern"""
        if self.knowledge_base:
            try:
                violation_patterns = {}
                for v in report.violations:
                    violation_patterns[v.code] = violation_patterns.get(v.code, 0) + 1

                self.knowledge_base.add_entry(
                    id=f"audit_pattern_{Path(report.file_path).stem}_{report.timestamp.strftime('%Y%m%d')}",
                    data={"violations": violation_patterns, "score": report.score},
                    tags=["code_quality", "audit"]
                )
            except:
                pass

    def audit_directory(
        self,
        dir_path: str,
        pattern: str = "*.py",
        min_score_threshold: float = 7.0,
    ) -> Dict[str, AuditReport]:
        """Audit entire directory with filtering"""
        results = {}
        for file_path in glob(str(Path(dir_path) / pattern), recursive=True):
            results[file_path] = self.audit_file(file_path, min_score_threshold=min_score_threshold)
        return results

    def get_quality_dashboard(self, days: int = 7) -> Dict[str, Any]:
        """Generate quality dashboard from cached audits"""
        if not self._violation_cache:
            return {"status": "no_audits_yet"}

        scores = [r.score for r in self._violation_cache.values()]
        return {
            "total_files_audited": len(self._violation_cache),
            "avg_score": sum(scores) / len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
            "files_below_threshold": sum(1 for s in scores if s < 7.0),
            "total_violations": sum(len(r.violations) for r in self._violation_cache.values()),
        }


if __name__ == '__main__':
    print('--- 🧐 CodeAuditorAgent v2 Standalone Health Check ---')
    try:
        auditor = CodeAuditorAgent()
        FILE_TO_AUDIT = __file__
        audit_report = auditor.audit_file(FILE_TO_AUDIT)
        if audit_report.score > 5:
            print(f"✅ SUCCESS: Audited '{FILE_TO_AUDIT}' - Score: {audit_report.score}/10")
            print(f"   Violations: {len(audit_report.violations)}")
            print(f"   Auto-fixable: {len(audit_report.auto_fixable)}")
        else:
            print(f"⚠️ Low score: {audit_report.score}/10")
    except Exception as e:
        print(f'🔴 FAILED: {e}')
        import traceback
        traceback.print_exc()
