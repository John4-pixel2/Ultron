"""Code mapper for analyzing and mapping codebase structure with intelligent caching."""
import ast
import hashlib
import json
import logging
import os
from dataclasses import asdict, dataclass
from datetime import datetime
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
    parent: Optional['CodeElement'] = None
    children: List['CodeElement'] = None

    def __post_init__(self):
        self.children = self.children or []

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {'name': self.name, 'type': self.type, 'start_line': self.start_line, 'end_line': self.end_line, 'file_path': str(self.file_path), 'parent': self.parent.name if self.parent else None, 'children': [child.to_dict() for child in self.children]}

@dataclass
class CacheEntry:
    """Cache entry for a single file analysis."""
    file_path: str
    last_modified: float
    content_hash: str
    analysis_result: Dict
    timestamp: str

class CodeMapper:
    """Maps the structure of a codebase with intelligent caching."""

    def __init__(self, root_dir: str, enable_cache: bool=True):
        self.root_dir = Path(root_dir).resolve()
        self.elements: List[CodeElement] = []
        self._imports: Dict[str, Set[str]] = {}
        self.enable_cache = enable_cache
        self.cache_file = self.root_dir / '.codemap_cache.json'
        self.cache: Dict[str, CacheEntry] = {}
        self._load_cache()
        self.stats = {'files_analyzed': 0, 'cache_hits': 0, 'cache_misses': 0, 'analysis_time': 0.0}

    def _load_cache(self):
        """Lädt den Cache aus der Datei."""
        if not self.enable_cache or not self.cache_file.exists():
            return
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            for file_path, entry_data in cache_data.items():
                self.cache[file_path] = CacheEntry(**entry_data)
            logger.info(f'📦 Loaded cache with {len(self.cache)} entries')
        except Exception as e:
            logger.warning(f'Failed to load cache: {e}')
            self.cache = {}

    def _save_cache(self):
        """Speichert den Cache in die Datei."""
        if not self.enable_cache:
            return
        try:
            cache_data = {}
            for file_path, entry in self.cache.items():
                cache_data[file_path] = asdict(entry)
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2)
            logger.info(f'💾 Saved cache with {len(self.cache)} entries')
        except Exception as e:
            logger.error(f'Failed to save cache: {e}')

    def _get_file_hash(self, file_path: Path) -> str:
        """Berechnet Hash des Dateiinhalts."""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            return hashlib.md5(content).hexdigest()
        except Exception:
            return ''

    def _is_cache_valid(self, file_path: Path) -> bool:
        """Prüft ob Cache-Eintrag für Datei noch gültig ist."""
        if not self.enable_cache:
            return False
        file_str = str(file_path.relative_to(self.root_dir))
        if file_str not in self.cache:
            return False
        cache_entry = self.cache[file_str]
        try:
            current_mtime = file_path.stat().st_mtime
            if current_mtime != cache_entry.last_modified:
                return False
        except OSError:
            return False
        current_hash = self._get_file_hash(file_path)
        if current_hash != cache_entry.content_hash:
            return False
        return True

    def analyze_directory(self) -> Dict:
        """Analyze all Python files in the directory with intelligent caching."""
        import time
        start_time = time.time()

        # Improved file discovery with exclusion
        py_files = []
        for filepath in self.root_dir.rglob('*.py'):
            # Skip unwanted directories
            if any(skip in str(filepath) for skip in ['.venv', 'venv', '__pycache__', '.git', 'site-packages']):
                continue
            if filepath.is_file():
                py_files.append(filepath)

        logger.info(f'🔍 Found {len(py_files)} Python files in {self.root_dir}')
        for py_file in py_files:
            try:
                if self._is_cache_valid(py_file):
                    self._load_from_cache(py_file)
                    self.stats['cache_hits'] += 1
                else:
                    self.analyze_file(py_file)
                    self.stats['cache_misses'] += 1
                self.stats['files_analyzed'] += 1
            except Exception as e:
                logger.error(f'Error analyzing {py_file}: {e}', exc_info=True)
        self._save_cache()
        self.stats['analysis_time'] = time.time() - start_time
        cache_hit_rate = self.stats['cache_hits'] / max(self.stats['files_analyzed'], 1) * 100
        logger.info(f'📊 Analysis completed in {self.stats['analysis_time']:.2f}s')
        logger.info(f'📈 Cache hit rate: {cache_hit_rate:.1f}% ({self.stats['cache_hits']}/{self.stats['files_analyzed']})')
        return self.get_code_map()

    def _load_from_cache(self, file_path: Path):
        """Lädt Analyseergebnis aus dem Cache."""
        file_str = str(file_path.relative_to(self.root_dir))
        cache_entry = self.cache[file_str]
        analysis_result = cache_entry.analysis_result
        module_element = CodeElement(name=analysis_result['name'], type=analysis_result['type'], start_line=analysis_result['start_line'], end_line=analysis_result['end_line'], file_path=file_path)
        for child_data in analysis_result.get('children', []):
            child_element = CodeElement(name=child_data['name'], type=child_data['type'], start_line=child_data['start_line'], end_line=child_data['end_line'], file_path=file_path, parent=module_element)
            for grandchild_data in child_data.get('children', []):
                grandchild_element = CodeElement(name=grandchild_data['name'], type=grandchild_data['type'], start_line=grandchild_data['start_line'], end_line=grandchild_data['end_line'], file_path=file_path, parent=child_element)
                child_element.children.append(grandchild_element)
            module_element.children.append(child_element)
        self.elements.append(module_element)
        if 'imports' in analysis_result:
            self._imports[file_str] = set(analysis_result['imports'])
        logger.debug(f'📦 Loaded {file_str} from cache')

    def _read_and_parse_file(self, file_path: Path) -> Tuple[Optional[str], Optional[ast.AST]]:
        """Reads file content and parses it into an AST."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            tree = ast.parse(content, filename=str(file_path))
            return content, tree
        except SyntaxError as e:
            logger.debug(f'Syntax error in {file_path}: {e}')
            return None, None
        except Exception as e:
            logger.debug(f'Error reading {file_path}: {e}')
            return None, None

    def _extract_imports(self, tree: ast.AST, relative_path: str):
        """Extracts imports from the AST and updates self._imports."""
        self._imports[relative_path] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for name in node.names:
                    if isinstance(node, ast.ImportFrom):
                        module = node.module or ''
                        self._imports[relative_path].add(f'{module}.{name.name}')
                    else:
                        self._imports[relative_path].add(name.name)

    def _process_class_node(self, node: ast.ClassDef, file_path: Path, parent: CodeElement) -> CodeElement:
        """Processes a class node and its methods."""
        class_element = CodeElement(name=node.name, type='class', start_line=node.lineno, end_line=node.end_lineno or node.lineno, file_path=file_path, parent=parent)
        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method = CodeElement(name=child.name, type='method', start_line=child.lineno, end_line=child.end_lineno or child.lineno, file_path=file_path, parent=class_element)
                class_element.children.append(method)
        return class_element

    def _extract_code_elements(self, tree: ast.AST, file_path: Path, relative_path: str, content_len: int) -> CodeElement:
        """Extracts classes and functions from the AST."""
        module_element = CodeElement(name=relative_path, type='module', start_line=0, end_line=content_len, file_path=file_path)

        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if isinstance(node, ast.ClassDef):
                    element = self._process_class_node(node, file_path, module_element)
                else:
                    # Check if it's a method (inside a class) or a standalone function
                    # Note: ast.walk flattens the tree, so we might see methods here too.
                    # However, since we process class bodies in _process_class_node, we should be careful not to duplicate.
                    # A simple way is to only process top-level functions here, but ast.walk doesn't give depth easily.
                    # Better approach: Iterate over tree.body directly for top-level elements.
                    pass

        # Re-implementing iteration over top-level nodes to avoid duplication and complexity issues with ast.walk
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                element = self._process_class_node(node, file_path, module_element)
                module_element.children.append(element)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                element = CodeElement(name=node.name, type='function', start_line=node.lineno, end_line=node.end_lineno or node.lineno, file_path=file_path, parent=module_element)
                module_element.children.append(element)

        return module_element

    def analyze_file(self, file_path: Path) -> Optional[CodeElement]:
        """Analyze a single Python file and update cache."""
        file_path = Path(file_path).resolve()
        if not file_path.exists():
            logger.warning(f'File not found: {file_path}')
            return None
        if file_path.is_dir():
            logger.debug(f'Skipping directory: {file_path}')
            return None

        content, tree = self._read_and_parse_file(file_path)
        if not tree:
            return None

        try:
            relative_path = str(file_path.relative_to(self.root_dir.resolve()))
        except ValueError:
            relative_path = file_path.name

        self._extract_imports(tree, relative_path)
        module_element = self._extract_code_elements(tree, file_path, relative_path, len(content.splitlines()))

        self.elements.append(module_element)
        if self.enable_cache:
            self._update_cache(file_path, module_element)

        logger.debug(f'🔍 Analyzed {relative_path}')
        return module_element

    def _update_cache(self, file_path: Path, module_element: CodeElement):
        """Aktualisiert den Cache für eine Datei."""
        try:
            file_str = str(file_path.relative_to(self.root_dir))
            analysis_result = module_element.to_dict()
            analysis_result['imports'] = list(self._imports.get(file_str, []))
            cache_entry = CacheEntry(file_path=file_str, last_modified=file_path.stat().st_mtime, content_hash=self._get_file_hash(file_path), analysis_result=analysis_result, timestamp=datetime.now().isoformat())
            self.cache[file_str] = cache_entry
        except Exception as e:
            logger.warning(f'Failed to update cache for {file_path}: {e}')

    def get_cache_stats(self) -> Dict:
        """Liefert Cache-Statistiken."""
        return {'cache_enabled': self.enable_cache, 'cache_entries': len(self.cache), 'cache_file': str(self.cache_file), 'performance': self.stats}

    def clear_cache(self):
        """Löscht den gesamten Cache."""
        self.cache = {}
        if self.cache_file.exists():
            self.cache_file.unlink()
        logger.info('🗑️ Cache cleared')

    def get_code_map(self) -> Dict:
        """Get the complete code map as a dictionary."""
        return {'modules': [element.to_dict() for element in self.elements], 'imports': {k: list(v) for k, v in self._imports.items()}}

    def find_element(self, name: str, element_type: str=None) -> List[CodeElement]:
        """Find code elements by name and optionally type."""
        results = []
        for element in self.elements:
            if element.name == name and (element_type is None or element.type == element_type):
                results.append(element)
            results.extend(self._find_in_children(element, name, element_type))
        return results

    def _find_in_children(self, element: CodeElement, name: str, element_type: str=None) -> List[CodeElement]:
        """Recursively search for elements in children."""
        results = []
        for child in element.children:
            if child.name == name and (element_type is None or child.type == element_type):
                results.append(child)
            results.extend(self._find_in_children(child, name, element_type))
        return results
