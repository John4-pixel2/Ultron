"""
Analysiert und behebt kritische Pylint-Fehler
"""

import re
from dataclasses import dataclass
from enum import Enum


class CriticalityLevel(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class PylintIssue:
    file_path: str
    line_number: int
    message_id: str
    message: str
    criticality: CriticalityLevel
    auto_fixable: bool


class CriticalErrorAnalyzer:
    """Analysiert kritische Pylint-Fehler nach Priorität."""

    def __init__(self):
        self.critical_patterns = {
            "E1101": CriticalityLevel.CRITICAL,
            "E0602": CriticalityLevel.CRITICAL,
            "E1120": CriticalityLevel.CRITICAL,
            "E1121": CriticalityLevel.CRITICAL,
            "E0401": CriticalityLevel.CRITICAL,
            "F0401": CriticalityLevel.CRITICAL,
            "W0622": CriticalityLevel.HIGH,
            "W0603": CriticalityLevel.HIGH,
            "W0601": CriticalityLevel.HIGH,
            "W1201": CriticalityLevel.HIGH,
            "W0613": CriticalityLevel.MEDIUM,
            "W0612": CriticalityLevel.MEDIUM,
            "W0611": CriticalityLevel.MEDIUM,
            "C0411": CriticalityLevel.MEDIUM,
        }

    def analyze_pylint_output(self, pylint_output: str) -> List[PylintIssue]:
        """Analysiert Pylint-Output und kategorisiert Probleme."""
        issues = []
        for line in pylint_output.split("\n"):
            if ":" in line and "(" in line:
                issue = self._parse_pylint_line(line)
                if issue:
                    issues.append(issue)
        return sorted(issues, key=lambda x: (x.criticality.value, x.file_path))

    def _parse_pylint_line(self, line: str) -> PylintIssue:
        """Parst einzelne Pylint-Zeile."""
        pattern = "([^:]+):(\\d+):\\d+:\\s*([A-Z]\\d+):\\s*(.+)"
        match = re.match(pattern, line)
        if match:
            file_path, line_num, msg_id, message = match.groups()
            criticality = self.critical_patterns.get(msg_id, CriticalityLevel.LOW)
            auto_fixable = self._is_auto_fixable(msg_id)
            return PylintIssue(
                file_path=file_path,
                line_number=int(line_num),
                message_id=msg_id,
                message=message,
                criticality=criticality,
                auto_fixable=auto_fixable,
            )
        return None

    def _is_auto_fixable(self, message_id: str) -> bool:
        """Bestimmt ob Problem automatisch behebbar ist."""
        auto_fixable_ids = {"W0611", "W0612", "C0411", "C0303", "C0304", "W0622"}
        return message_id in auto_fixable_ids

    def generate_fix_plan(
        self, issues: List[PylintIssue]
    ) -> Dict[str, List[PylintIssue]]:
        """Generiert Behebungsplan nach Priorität."""
        plan = {"immediate": [], "day_1": [], "week_1": [], "later": []}
        for issue in issues:
            if issue.criticality == CriticalityLevel.CRITICAL:
                plan["immediate"].append(issue)
            elif issue.criticality == CriticalityLevel.HIGH:
                plan["day_1"].append(issue)
            elif issue.criticality == CriticalityLevel.MEDIUM:
                plan["week_1"].append(issue)
            else:
                plan["later"].append(issue)
        return plan
