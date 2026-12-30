"""
Code Structure Analyzer - Evolution des CodeMapper

Während CodeMapper die Basis-Struktur abbildet, spezialisiert sich CodeAnalyzer auf:
- Agent-Erkennung (AST-basiert)
- Abhängigkeits-Mapping
- Pattern-Identifikation
- Tiefere Analyse
"""

import ast
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from src.ai.code_mapper import CodeMapper

logger = logging.getLogger(__name__)


class CodeAnalyzer:
    """Spezialisierte Evolution des CodeMapper für Agent-Analyse"""

    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent.parent
        self.mapper = CodeMapper(str(self.project_root))
        self.ai_dir = self.project_root / "src" / "ai"

    def analyze_agents(self) -> Dict[str, Any]:
        """
        Entdecke alle Agenten via AST-Parsing.
        Nutzt CodeMapper für Basis, erweitert mit Agent-Logik.
        """
        _ = self.mapper.analyze_directory()
        agents = {}
        for file_path in self.ai_dir.rglob("*.py"):
            if file_path.name.startswith("_") or "test" in file_path.name.lower():
                continue
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                tree = ast.parse(content)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        if self._is_agent(node):
                            agent_info = self._extract_agent_info(node)
                            agent_info["file_path"] = str(
                                file_path.relative_to(self.project_root)
                            )
                            agents[node.name] = agent_info
            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")
        return agents

    def _is_agent(self, class_node: ast.ClassDef) -> bool:
        """Prüfe ob Klasse ein Agent ist"""
        if class_node.name.endswith("Agent") or class_node.name.endswith("AI"):
            return True
        for base in class_node.bases:
            if isinstance(base, ast.Name) and "Agent" in base.id:
                return True
            if isinstance(base, ast.Attribute) and "Agent" in base.attr:
                return True
        methods = [
            m.name
            for m in class_node.body
            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        agent_methods = {"execute", "run", "process", "analyze", "plan"}
        if len(set(methods).intersection(agent_methods)) >= 2:
            return True
        return False

    def _extract_agent_info(self, class_node: ast.ClassDef) -> Dict[str, Any]:
        """Extrahiere Agent-Informationen"""
        methods = []
        for m in class_node.body:
            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(m.name)
        bases = []
        for b in class_node.bases:
            if isinstance(b, ast.Name):
                bases.append(b.id)
            elif isinstance(b, ast.Attribute):
                bases.append(b.attr)
            else:
                bases.append(str(b))
        return {
            "name": class_node.name,
            "methods": methods,
            "docstring": ast.get_docstring(class_node),
            "bases": bases,
            "start_line": class_node.lineno,
        }

    def analyze_dependencies(self) -> Dict[str, List[str]]:
        """Analysiere Abhängigkeiten zwischen Agenten"""
        agent_deps = {}
        known_agents = set(self.analyze_agents().keys())
        for file_path in self.ai_dir.rglob("*.py"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                tree = ast.parse(content)
                current_file_agents = []
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef) and node.name in known_agents:
                        current_file_agents.append(node.name)
                if not current_file_agents:
                    continue
                dependencies = set()
                for node in ast.walk(tree):
                    if isinstance(node, (ast.Import, ast.ImportFrom)):
                        for alias in node.names:
                            if alias.name in known_agents:
                                dependencies.add(alias.name)
                for agent in current_file_agents:
                    deps = list(dependencies - {agent})
                    if deps:
                        agent_deps[agent] = deps
            except Exception as e:
                logger.error(f"Error analyzing dependencies in {file_path}: {e}")
        return agent_deps

    def analyze_patterns(self) -> Dict[str, List[str]]:
        """Identifiziere Code-Patterns"""
        patterns = {
            "error_handling": [],
            "validation": [],
            "logging": [],
            "type_hints": [],
            "async_usage": [],
        }
        for file_path in self.ai_dir.rglob("*.py"):
            if file_path.name.startswith("_"):
                continue
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                rel_path = str(file_path.relative_to(self.project_root))
                if "try:" in content and "except" in content:
                    patterns["error_handling"].append(rel_path)
                if (
                    "ValidationError" in content
                    or "BaseModel" in content
                    or "assert" in content
                ):
                    patterns["validation"].append(rel_path)
                if "logging" in content or "log(" in content:
                    patterns["logging"].append(rel_path)
                if "->" in content:
                    patterns["type_hints"].append(rel_path)
                if "async def" in content or "await " in content:
                    patterns["async_usage"].append(rel_path)
            except Exception as e:
                logger.error(f"Error analyzing patterns in {file_path}: {e}")
        return patterns
