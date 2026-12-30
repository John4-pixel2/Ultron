import ast
from pathlib import Path


class ProjectContext:

    def __init__(self, root_dir="."):
        self.root_dir = Path(root_dir).resolve()
        self.files = {}
        self.imports = set()

    def scan_project(self):
        """Scan the project directory for Python files."""
        self.files = {}
        for py_file in self.root_dir.rglob("*.py"):
            if "venv" not in str(py_file) and ".pytest_cache" not in str(py_file):
                self._analyze_file(py_file)
        return self

    def _analyze_file(self, file_path):
        """Analyze a Python file for imports and content."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            tree = ast.parse(content, filename=str(file_path))
            imports = set()
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        for name in node.names:
                            imports.add(name.name)
                    else:
                        imports.add(node.module)
            self.files[str(file_path)] = {
                "path": str(file_path),
                "imports": list(imports),
                "size": len(content.splitlines()),
                "modified": file_path.stat().st_mtime,
            }
        except Exception as e:
            print(f"⚠️  Error analyzing {file_path}: {str(e)}")

    def get_file_dependencies(self, file_path):
        """Get files that import the given file."""
        file_path = str(Path(file_path).resolve())
        return [
            f
            for f, data in self.files.items()
            if any((file_path in imp for imp in data["imports"]))
        ]
