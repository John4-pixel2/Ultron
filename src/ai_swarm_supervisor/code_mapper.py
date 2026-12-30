"""Code mapper for analyzing and mapping codebase structure."""

import ast
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


@dataclass
class CodeElement:
    """Represents a code element (class, function, etc.)."""

    name: str
    type: str
    start_line: int
    end_line: int
    file_path: Path
    parent: Optional["CodeElement"] = None
    children: List["CodeElement"] = None

    def __post_init__(self):
        self.children = self.children or []

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "type": self.type,
            "start_line": self.start_line,
            "end_line": self.end_line,
            "file_path": str(self.file_path),
            "parent": self.parent.name if self.parent else None,
            "children": [child.to_dict() for child in self.children],
        }


class CodeMapper:
    """Maps the structure of a codebase."""

    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir).resolve()
        self.elements: List[CodeElement] = []
        self._imports: Dict[str, Set[str]] = {}

    def analyze_directory(self) -> Dict:
        """Analyze all Python files in the directory."""
        py_files = list(self.root_dir.rglob("*.py"))
        logger.info(f"Found {len(py_files)} Python files in {self.root_dir}")
        for py_file in py_files:
            try:
                self.analyze_file(py_file)
            except Exception as e:
                logger.error(f"Error analyzing {py_file}: {e}", exc_info=True)
        return self.get_code_map()

    def analyze_file(self, file_path: Path) -> Optional[CodeElement]:
        """Analyze a single Python file."""
        file_path = Path(file_path).resolve()
        if not file_path.exists():
            logger.warning(f"File not found: {file_path}")
            return None
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                content = f.read()
                tree = ast.parse(content, filename=str(file_path))
            except SyntaxError as e:
                logger.warning(f"Syntax error in {file_path}: {e}")
                return None
        try:
            relative_path = file_path.relative_to(self.root_dir.resolve())
        except ValueError:
            relative_path = file_path.name
        module_element = CodeElement(
            name=str(relative_path),
            type="module",
            start_line=0,
            end_line=len(content.splitlines()),
            file_path=file_path,
        )
        self._imports[str(relative_path)] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for name in node.names:
                    if isinstance(node, ast.ImportFrom):
                        module = node.module or ""
                        self._imports[str(relative_path)].add(f"{module}.{name.name}")
                    else:
                        self._imports[str(relative_path)].add(name.name)
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                element_type = "class" if isinstance(node, ast.ClassDef) else "function"
                if element_type == "function" and any(
                    (
                        isinstance(p, ast.arg)
                        for p in ast.walk(node)
                        if isinstance(p, ast.Name) and p.id == "self"
                    )
                ):
                    element_type = "method"
                element = CodeElement(
                    name=node.name,
                    type=element_type,
                    start_line=node.lineno,
                    end_line=node.end_lineno or node.lineno,
                    file_path=file_path,
                    parent=module_element,
                )
                if element_type == "class":
                    for child in node.body:
                        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            method = CodeElement(
                                name=child.name,
                                type="method",
                                start_line=child.lineno,
                                end_line=child.end_lineno or child.lineno,
                                file_path=file_path,
                                parent=element,
                            )
                            element.children.append(method)
                module_element.children.append(element)
        self.elements.append(module_element)
        return module_element

    def get_code_map(self) -> Dict:
        """Get the complete code map as a dictionary."""
        return {
            "modules": [element.to_dict() for element in self.elements],
            "imports": {k: list(v) for k, v in self._imports.items()},
        }

    def find_element(self, name: str, element_type: str = None) -> List[CodeElement]:
        """Find code elements by name and optionally type."""
        results = []
        for element in self.elements:
            if element.name == name and (
                element_type is None or element.type == element_type
            ):
                results.append(element)
            results.extend(self._find_in_children(element, name, element_type))
        return results

    def _find_in_children(
        self, element: CodeElement, name: str, element_type: str = None
    ) -> List[CodeElement]:
        """Recursively search for elements in children."""
        results = []
        for child in element.children:
            if child.name == name and (
                element_type is None or child.type == element_type
            ):
                results.append(child)
            results.extend(self._find_in_children(child, name, element_type))
        return results
