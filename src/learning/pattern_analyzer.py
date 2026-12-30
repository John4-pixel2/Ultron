"""
Pattern Analyzer - Learning component for code healing swarm

Analyzes code patterns and learns from successful fixes to improve
future healing attempts.
"""

import ast
import hashlib
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class PatternAnalyzer:
    """
    Analyzes code patterns and extracts learning insights from fixes.
    """

    def __init__(self):
        self.pattern_cache = {}
        self.success_patterns = {}
        self.failure_patterns = {}

    async def analyze_file(self, filepath: Path) -> List[Dict]:
        """
        Analyze a file for potential issues and patterns.

        Returns:
            List of detected issues with metadata
        """
        issues = []
        content = None
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            syntax_issues = await self._analyze_syntax(content)
            issues.extend(syntax_issues)
            pattern_issues = await self._analyze_patterns(content)
            issues.extend(pattern_issues)
            structural_issues = await self._analyze_structure(content)
            issues.extend(structural_issues)
        except Exception as e:
            issues.append(
                {
                    "message": f"Unable to analyze file: {e}",
                    "severity": "critical",
                    "complexity": 0.9,
                }
            )
        if content:
            for i, issue in enumerate(issues):
                issue["line"] = self._find_line_number(content, issue["message"])
                issue["complexity"] = issue.get("complexity", 0.5)
        return issues

    async def _analyze_syntax(self, content: str) -> List[Dict]:
        """Analyze syntax issues"""
        issues = []
        try:
            ast.parse(content)
        except SyntaxError as e:
            issues.append({"message": str(e), "severity": "critical", "type": "syntax"})
        except Exception as e:
            issues.append({"message": str(e), "severity": "critical", "type": "syntax"})
        return issues

    async def _analyze_patterns(self, content: str) -> List[Dict]:
        """Analyze common problematic patterns"""
        issues = []
        if "\t" in content and "    " in content:
            issues.append(
                {
                    "message": "Mixed tabs and spaces indentation",
                    "severity": "warning",
                    "type": "indentation",
                    "complexity": 0.6,
                }
            )
        if any((q in content for q in ["', ", '"', '"', '"', '"'])):
            issues.append(
                {
                    "message": "Curly quotes detected",
                    "severity": "warning",
                    "type": "encoding",
                    "complexity": 0.3,
                }
            )
        if content.count('"""') % 2 != 0:
            issues.append(
                {
                    "message": "Unclosed triple-quoted string",
                    "severity": "critical",
                    "type": "docstring",
                    "complexity": 0.4,
                }
            )
        lines = content.splitlines()
        for i, line in enumerate(lines):
            if "try:" in line:
                found_handler = False
                for j in range(i + 1, min(i + 10, len(lines))):
                    if "except" in lines[j] or "finally" in lines[j]:
                        found_handler = True
                        break
                if not found_handler:
                    issues.append(
                        {
                            "message": f"Incomplete try block at line {i + 1}",
                            "severity": "critical",
                            "type": "structural",
                            "complexity": 0.5,
                        }
                    )
                    break
        return issues

    async def _analyze_structure(self, content: str) -> List[Dict]:
        """Analyze structural issues"""
        issues = []
        if "@pytest.fixture" in content:
            lines = content.splitlines()
            for i, line in enumerate(lines):
                if "@pytest.fixture" in line and i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if not next_line.strip().startswith("def "):
                        issues.append(
                            {
                                "message": f"Missing def after @pytest.fixture at line {i + 1}",
                                "severity": "critical",
                                "type": "structural",
                                "complexity": 0.3,
                            }
                        )
        return issues

    def _find_line_number(self, content: str, error_message: str) -> Optional[int]:
        """Try to extract line number from error message"""
        match = re.search("line (\\d+)", error_message)
        if match:
            return int(match.group(1))
        lines = content.splitlines()
        for i, line in enumerate(lines):
            if "unclosed" in error_message.lower() and '"""' in line:
                return i + 1
            elif "def" in error_message.lower() and "@pytest.fixture" in line:
                return i + 1
        return None

    async def extract_patterns(self, filepath: str, strategy: str) -> List[str]:
        """
        Extract successful patterns from a fix.

        Returns:
            List of learned patterns
        """
        patterns = []
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            content_hash = hashlib.md5(content.encode()).hexdigest()
            pattern = f"{strategy}:{content_hash[:8]}"
            patterns.append(pattern)
            if strategy not in self.success_patterns:
                self.success_patterns[strategy] = []
            self.success_patterns[strategy].append(pattern)
        except Exception as e:
            self.logger.error(f"Error extracting patterns from {filepath}: {e}")
        return patterns

    def get_best_strategy(self, error_type: str, error_message: str) -> str:
        """
        Get the best strategy for a given error based on learned patterns.

        Returns:
            Recommended strategy
        """
        strategy_map = {
            "indentation": "normalize_spaces",
            "encoding": "fix_curly_quotes",
            "structural": "fix_missing_keywords",
            "docstring": "fix_docstrings",
            "syntax": "comprehensive_rewrite",
        }
        return strategy_map.get(error_type, "comprehensive_rewrite")

    def get_learning_summary(self) -> Dict:
        """Get summary of learned patterns"""
        return {
            "success_patterns": self.success_patterns,
            "failure_patterns": self.failure_patterns,
            "total_patterns_learned": sum(
                (len(patterns) for patterns in self.success_patterns.values())
            ),
        }
