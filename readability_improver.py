"""
Verbessert Code-Lesbarkeit und Wartbarkeit
"""
import ast
import re
from pathlib import Path


class ReadabilityImprover:
    """Verbessert Code-Lesbarkeit und Wartbarkeit."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.naming_conventions = {'functions': '^[a-z_][a-z0-9_]*$', 'variables': '^[a-z_][a-z0-9_]*$', 'constants': '^[A-Z_][A-Z0-9_]*$', 'classes': '^[A-Z][a-zA-Z0-9]*$', 'modules': '^[a-z_][a-z0-9_]*$'}

    def analyze_naming_violations(self) -> Dict[str, List[Dict[str, str]]]:
        """Analysiert Namenskonventions-Verletzungen."""
        violations = {'functions': [], 'variables': [], 'constants': [], 'classes': [], 'modules': []}
        for py_file in self.project_path.rglob('*.py'):
            module_name = py_file.stem
            if not re.match(self.naming_conventions['modules'], module_name):
                violations['modules'].append({'file': str(py_file), 'name': module_name, 'suggestion': self._suggest_module_name(module_name)})
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                tree = ast.parse(content)
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        if not re.match(self.naming_conventions['functions'], node.name):
                            violations['functions'].append({'file': str(py_file), 'line': node.lineno, 'name': node.name, 'suggestion': self._suggest_function_name(node.name)})
                    elif isinstance(node, ast.ClassDef):
                        if not re.match(self.naming_conventions['classes'], node.name):
                            violations['classes'].append({'file': str(py_file), 'line': node.lineno, 'name': node.name, 'suggestion': self._suggest_class_name(node.name)})
                    elif isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                name = target.id
                                if name.isupper():
                                    if not re.match(self.naming_conventions['constants'], name):
                                        violations['constants'].append({'file': str(py_file), 'line': node.lineno, 'name': name, 'suggestion': self._suggest_constant_name(name)})
                                elif not re.match(self.naming_conventions['variables'], name):
                                    violations['variables'].append({'file': str(py_file), 'line': node.lineno, 'name': name, 'suggestion': self._suggest_variable_name(name)})
            except Exception as e:
                print(f'Fehler beim Analysieren von {py_file}: {e}')
        return violations

    def add_missing_docstrings(self) -> Dict[str, List[Dict[str, str]]]:
        """Fügt fehlende Docstrings hinzu."""
        missing_docstrings = {'modules': [], 'classes': [], 'functions': []}
        for py_file in self.project_path.rglob('*.py'):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                tree = ast.parse(content)
                if not ast.get_docstring(tree):
                    missing_docstrings['modules'].append({'file': str(py_file), 'suggestion': self._generate_module_docstring(py_file)})
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        if not ast.get_docstring(node):
                            missing_docstrings['functions'].append({'file': str(py_file), 'line': node.lineno, 'name': node.name, 'suggestion': self._generate_function_docstring(node)})
                    elif isinstance(node, ast.ClassDef):
                        if not ast.get_docstring(node):
                            missing_docstrings['classes'].append({'file': str(py_file), 'line': node.lineno, 'name': node.name, 'suggestion': self._generate_class_docstring(node)})
            except Exception as e:
                print(f'Fehler beim Analysieren von {py_file}: {e}')
        return missing_docstrings

    def _suggest_function_name(self, name: str) -> str:
        """Schlägt korrekten Funktionsnamen vor."""
        s1 = re.sub('(.)([A-Z][a-z]+)', '\\1_\\2', name)
        return re.sub('([a-z0-9])([A-Z])', '\\1_\\2', s1).lower()

    def _suggest_class_name(self, name: str) -> str:
        """Schlägt korrekten Klassennamen vor."""
        return ''.join((word.capitalize() for word in name.split('_')))

    def _generate_function_docstring(self, node: ast.FunctionDef) -> str:
        """Generiert Docstring für Funktion."""
        args = [arg.arg for arg in node.args.args if arg.arg != 'self']
        docstring = f'"""\n    {node.name.replace('_', ' ').title()}.\n'
        if args:
            docstring += '\n    Args:\n'
            for arg in args:
                docstring += f'        {arg}: Description of {arg}.\n'
        docstring += '\n    Returns:\n        Description of return value.\n    """'
        return docstring
