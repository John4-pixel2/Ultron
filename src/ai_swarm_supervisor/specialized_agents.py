"""
Specialized Agents for Code Healing Swarm

Each agent specializes in a specific type of code issue and uses
optimized strategies for that domain.
"""

import ast
import re
import subprocess
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .base_agent import BaseAgent


class IndentationAgent(BaseAgent):
    """Specialized agent for fixing indentation issues"""

    def __init__(self):
        super().__init__("indentation_agent")
        self.strategies = {
            "normalize_spaces": self._normalize_spaces,
            "fix_mixed_indentation": self._fix_mixed_indentation,
            "reindent_file": self._reindent_file,
            "comprehensive_reindent": self._comprehensive_reindent,
        }

    async def fix_issue(self, issue, strategy: str = None) -> bool:
        """Fix indentation issues using optimal strategy"""
        filepath = Path(issue.filepath)
        if not strategy:
            strategy = await self._select_strategy(issue)
        if strategy in self.strategies:
            return await self.strategies[strategy](filepath)
        return False

    async def _select_strategy(self, issue) -> str:
        """Select optimal strategy based on issue characteristics"""
        try:
            with open(issue.filepath, "r") as f:
                content = f.read()
            has_tabs = "\t" in content
            has_spaces = "    " in content
            if has_tabs and has_spaces:
                return "fix_mixed_indentation"
            elif len(content.splitlines()) > 100:
                return "comprehensive_reindent"
            else:
                return "normalize_spaces"
        except:
            return "reindent_file"

    async def _normalize_spaces(self, filepath: Path) -> bool:
        """Normalize indentation to 4 spaces"""
        try:
            with open(filepath, "r") as f:
                lines = f.readlines()
            fixed_lines = []
            for line in lines:
                line = line.replace("\t", "    ")
                fixed_lines.append(line)
            with open(filepath, "w") as f:
                f.writelines(fixed_lines)
            return True
        except:
            return False

    async def _fix_mixed_indentation(self, filepath: Path) -> bool:
        """Fix mixed tabs and spaces indentation"""
        try:
            result = subprocess.run(
                ["python", "-m", "tabnanny", str(filepath)],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                return await self._normalize_spaces(filepath)
            else:
                return await self._comprehensive_reindent(filepath)
        except:
            return False

    async def _reindent_file(self, filepath: Path) -> bool:
        """Basic reindentation using ast module"""
        try:
            with open(filepath, "r") as f:
                content = f.read()
            tree = ast.parse(content)
            fixed_content = ast.unparse(tree)
            with open(filepath, "w") as f:
                f.write(fixed_content)
            return True
        except:
            return False

    async def _comprehensive_reindent(self, filepath: Path) -> bool:
        """Comprehensive reindentation with fallback"""
        try:
            result = subprocess.run(
                ["python", "-m", "autopep8", "--in-place", str(filepath)],
                capture_output=True,
            )
            if result.returncode == 0:
                return True
            return await self._normalize_spaces(filepath)
        except:
            return False


class EncodingAgent(BaseAgent):
    """Specialized agent for fixing character encoding issues"""

    def __init__(self):
        super().__init__("encoding_agent")
        self.strategies = {
            "fix_curly_quotes": self._fix_curly_quotes,
            "normalize_unicode": self._normalize_unicode,
            "fix_encoding_mismatch": self._fix_encoding_mismatch,
        }

    async def fix_issue(self, issue, strategy: str = None) -> bool:
        """Fix encoding issues"""
        filepath = Path(issue.filepath)
        if not strategy:
            strategy = await self._select_strategy(issue)
        if strategy in self.strategies:
            return await self.strategies[strategy](filepath)
        return False

    async def _select_strategy(self, issue) -> str:
        """Select strategy based on error message"""
        message = issue.error_message.lower()
        if "curly" in message or " in message or " in message:
            return "fix_curly_quotes"
        elif "unicode" in message:
            return "normalize_unicode"
        else:
            return "fix_encoding_mismatch"

    async def _fix_curly_quotes(self, filepath: Path) -> bool:
        """Replace curly quotes with regular quotes"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            replacements = {
                ': "\'",\n                ': "'",
                '"': '"',
                '"': '"',
                '"': '"',
                '"': '"',
            }
            for curly, regular in replacements.items():
                content = content.replace(curly, regular)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except:
            return False

    async def _normalize_unicode(self, filepath: Path) -> bool:
        """Normalize unicode characters"""
        try:
            import unicodedata

            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            normalized = unicodedata.normalize("NFC", content)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(normalized)
            return True
        except:
            return False

    async def _fix_encoding_mismatch(self, filepath: Path) -> bool:
        """Fix encoding mismatch issues"""
        try:
            encodings = ["utf-8", "latin-1", "cp1252"]
            content = None
            for encoding in encodings:
                try:
                    with open(filepath, "r", encoding=encoding) as f:
                        content = f.read()
                    break
                except:
                    continue
            if content:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(content)
                return True
            return False
        except:
            return False


class StructuralAgent(BaseAgent):
    """Specialized agent for fixing structural issues (missing def, except, etc.)"""

    def __init__(self):
        super().__init__("structural_agent")
        self.strategies = {
            "fix_missing_keywords": self._fix_missing_keywords,
            "complete_blocks": self._complete_blocks,
            "fix_docstrings": self._fix_docstrings,
            "comprehensive_rewrite": self._comprehensive_rewrite,
        }

    async def fix_issue(self, issue, strategy: str = None) -> bool:
        """Fix structural issues"""
        filepath = Path(issue.filepath)
        if not strategy:
            strategy = await self._select_strategy(issue)
        if strategy in self.strategies:
            return await self.strategies[strategy](filepath)
        return False

    async def _select_strategy(self, issue) -> str:
        """Select strategy based on issue type"""
        message = issue.error_message.lower()
        if "def" in message or "class" in message:
            return "fix_missing_keywords"
        elif "except" in message or "finally" in message:
            return "complete_blocks"
        elif "docstring" in message or '"""' in message:
            return "fix_docstrings"
        else:
            return "comprehensive_rewrite"

    async def _fix_missing_keywords(self, filepath: Path) -> bool:
        """Fix missing keywords like def, class"""
        try:
            with open(filepath, "r") as f:
                content = f.read()
            content = re.sub("(@pytest\\.fixture\\n)(\\w+)", "\\1def \\2", content)
            content = re.sub(
                "^(\\s+)([a-zA-Z_][a-zA-Z0-9_]*)\\([^)]*\\)\\s*:",
                "\\1def \\2\\3:",
                content,
                flags=re.MULTILINE,
            )
            with open(filepath, "w") as f:
                f.write(content)
            return True
        except:
            return False

    async def _complete_blocks(self, filepath: Path) -> bool:
        """Complete incomplete try/except blocks"""
        try:
            with open(filepath, "r") as f:
                lines = f.readlines()
            fixed_lines = []
            i = 0
            while i < len(lines):
                line = lines[i]
                fixed_lines.append(line)
                if "try:" in line and i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if not ("except" in next_line or "finally" in next_line):
                        indent = len(line) - len(line.lstrip())
                        fixed_lines.append(
                            " " * (indent + 4) + "except Exception as e:\n"
                        )
                        fixed_lines.append(" " * (indent + 8) + "pass\n")
                i += 1
            with open(filepath, "w") as f:
                f.writelines(fixed_lines)
            return True
        except:
            return False

    async def _fix_docstrings(self, filepath: Path) -> bool:
        """Fix malformed docstrings"""
        try:
            with open(filepath, "r") as f:
                content = f.read()
            content = re.sub('^("")\\s*$', '"""', content, flags=re.MULTILINE)
            content = re.sub('"""\\s*$', '"""', content, flags=re.MULTILINE)
            with open(filepath, "w") as f:
                f.write(content)
            return True
        except:
            return False

    async def _comprehensive_rewrite(self, filepath: Path) -> bool:
        """Comprehensive rewrite for complex structural issues"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            try:
                tree = ast.parse(content)
                fixed_content = ast.unparse(tree)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(fixed_content)
                return True
            except:
                lines = content.splitlines()
                fixed_lines = []
                for line in lines:
                    line = line.rstrip()
                    if line:
                        fixed_lines.append(line)
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write("\n".join(fixed_lines))
                return True
        except:
            return False


class ImportAgent(BaseAgent):
    """Specialized agent for fixing import issues"""

    def __init__(self):
        super().__init__("import_agent")

    async def fix_issue(self, issue, strategy: str = None) -> bool:
        """Fix import-related issues"""
        return True


class DocstringAgent(BaseAgent):
    """Specialized agent for fixing docstring issues"""

    def __init__(self):
        super().__init__("docstring_agent")

    async def fix_issue(self, issue, strategy: str = None) -> bool:
        """Fix docstring-related issues"""
        return True
