"""
Code Query Engine for agent interactions with the code mapper.

Provides a high-level interface for agents to query code structure and relationships.
"""
import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

parent_dir = str(Path(__file__).parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
from weaviate import Client
from weaviate.classes.data import DataObject
from weaviate.classes.query import Filter, MetadataQuery, QueryReference

from app_utils.vector_db import db_manager

logger = logging.getLogger(__name__)

def log_weaviate_error(operation: str, error: Exception) -> None:
    """Log Weaviate operation errors with consistent formatting."""
    error_msg = str(error)
    if hasattr(error, 'response') and hasattr(error.response, 'text'):
        error_msg += f'\nResponse: {error.response.text}'
    logger.error(f'Weaviate {operation} failed: {error_msg}')

class CodeQueryEngine:
    """
    Provides query capabilities for agents to interact with the code mapper.
    """

    def __init__(self, project_root: str=None):
        """
        Initialize the query engine.

        Args:
            project_root: Optional root directory of the project
        """
        self.project_root = Path(project_root).resolve() if project_root else None
        self._ensure_connection()

    def _ensure_connection(self) -> None:
        """Ensure connection to Weaviate is active."""
        try:
            if not hasattr(db_manager, 'client') or not db_manager.client:
                if not db_manager.connect():
                    raise RuntimeError('Failed to connect to Weaviate')
            self.client = db_manager.client
            if not self.client.is_ready():
                raise RuntimeError('Weaviate is not ready')
        except Exception as e:
            log_weaviate_error('connection', e)
            raise RuntimeError('Failed to initialize Weaviate connection') from e

    def find_by_name(self, name: str, limit: int=5) -> List[Dict[str, Any]]:
        """
        Find code elements by name using BM25 search.

        Args:
            name: Name or partial name to search for
            limit: Maximum number of results to return

        Returns:
            List of matching code elements with metadata
        """
        try:
            collection = self.client.collections.get('CodeMap')
            response = collection.query.bm25(query=name, limit=limit, return_metadata=MetadataQuery(score=True), return_properties=['file_path', 'classes', 'functions', 'imports', 'last_updated'])
            results = []
            for obj in response.objects:
                try:
                    results.append(self._format_result(obj))
                except Exception as e:
                    logger.error(f'Error processing result: {e}')
            return results
        except Exception as e:
            log_weaviate_error(f"search for '{name}'", e)
            return []

    def find_by_file_path(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Find code elements by file path.

        Args:
            file_path: Path to the file (can be relative to project root)

        Returns:
            Code map for the specified file or None if not found
        """
        try:
            if self.project_root and (not Path(file_path).is_absolute()):
                file_path = str(self.project_root / file_path)
            collection = self.client.collections.get('CodeMap')
            path_filter = Filter.by_property('file_path').equal(file_path)
            results = collection.query.fetch_objects(filters=path_filter, limit=1, return_properties=['file_path', 'classes', 'functions', 'imports', 'last_updated', 'project_name'])
            if results.objects:
                return self._format_result(results.objects[0])
            return None
        except Exception as e:
            log_weaviate_error(f"find file '{file_path}'", e)
            return None

    def find_references(self, symbol_name: str, limit: int=10) -> List[Dict[str, Any]]:
        """
        Find references to a symbol across the codebase.

        Args:
            symbol_name: Name of the symbol to find references for
            limit: Maximum number of results to return

        Returns:
            List of code elements that reference the symbol
        """
        try:
            collection = self.client.collections.get('CodeMap')
            class_results = collection.query.bm25(query=symbol_name, limit=limit, query_properties=['classes'], return_metadata=MetadataQuery(score=True), return_properties=['file_path', 'classes', 'functions', 'imports', 'last_updated'])
            func_results = collection.query.bm25(query=symbol_name, limit=limit, query_properties=['functions'], return_metadata=MetadataQuery(score=True), return_properties=['file_path', 'classes', 'functions', 'imports', 'last_updated'])
            seen_paths = set()
            results = []
            for obj in class_results.objects:
                try:
                    file_path = obj.properties.get('file_path')
                    if file_path and file_path not in seen_paths:
                        seen_paths.add(file_path)
                        results.append(self._format_result(obj))
                        if len(results) >= limit:
                            break
                except Exception as e:
                    logger.error(f'Error processing class result: {e}')
            if len(results) < limit:
                for obj in func_results.objects:
                    try:
                        file_path = obj.properties.get('file_path')
                        if file_path and file_path not in seen_paths:
                            seen_paths.add(file_path)
                            results.append(self._format_result(obj))
                            if len(results) >= limit:
                                break
                    except Exception as e:
                        logger.error(f'Error processing function result: {e}')
            return results
        except Exception as e:
            log_weaviate_error(f"find references to '{symbol_name}'", e)
            return []

    def _format_result(self, result: Any) -> Dict[str, Any]:
        """
        Format a single query result.

        Args:
            result: A Weaviate data object

        Returns:
            Formatted dictionary with code element data
        """
        try:
            props = result.properties
            meta = result.metadata
            classes = []
            functions = []
            try:
                if 'classes' in props and props['classes']:
                    classes = json.loads(props['classes']) if isinstance(props['classes'], str) else props['classes']
                if 'functions' in props and props['functions']:
                    functions = json.loads(props['functions']) if isinstance(props['functions'], str) else props['functions']
            except json.JSONDecodeError as e:
                logger.warning(f'Failed to parse JSON data: {e}')
            return {'file_path': props.get('file_path'), 'last_updated': props.get('last_updated'), 'classes': classes if isinstance(classes, list) else [], 'functions': functions if isinstance(functions, list) else [], 'imports': props.get('imports', []), 'metadata': {'score': getattr(meta, 'score', None), 'id': str(result.uuid) if hasattr(result, 'uuid') else None}}
        except Exception as e:
            log_weaviate_error('formatting result', e)
            return {'error': str(e)}

    def get_project_structure(self, max_files: int=1000) -> Dict[str, Any]:
        """
        Get an overview of the project structure.

        Args:
            max_files: Maximum number of files to process (for performance)

        Returns:
            Dictionary containing project structure information
        """
        try:
            collection = self.client.collections.get('CodeMap')
            total_files = collection.aggregate.over_all(total_count=True).total_count
            projects = set()
            sample_results = collection.query.fetch_objects(limit=min(50, max_files), return_properties=['project_name'])
            for result in sample_results.objects:
                if hasattr(result, 'properties') and 'project_name' in result.properties:
                    projects.add(result.properties['project_name'])
            project_names = list(projects)
            class_count = 0
            function_count = 0
            sample_files = collection.query.fetch_objects(limit=min(100, max_files), return_properties=['classes', 'functions'])
            for result in sample_files.objects:
                props = result.properties
                if 'classes' in props and props['classes']:
                    try:
                        classes = json.loads(props['classes']) if isinstance(props['classes'], str) else props['classes']
                        if isinstance(classes, list):
                            class_count += len(classes)
                    except (json.JSONDecodeError, TypeError) as e:
                        logger.warning(f'Error parsing classes: {e}')
                if 'functions' in props and props['functions']:
                    try:
                        functions = json.loads(props['functions']) if isinstance(props['functions'], str) else props['functions']
                        if isinstance(functions, list):
                            function_count += len(functions)
                    except (json.JSONDecodeError, TypeError) as e:
                        logger.warning(f'Error parsing functions: {e}')
            if total_files > 0 and sample_files.objects:
                sample_size = len(sample_files.objects)
                if sample_size > 0:
                    class_count = int(class_count / sample_size * min(total_files, max_files))
                    function_count = int(function_count / sample_size * min(total_files, max_files))
            return {'total_files': total_files, 'class_count': class_count, 'function_count': function_count, 'projects': project_names, 'last_updated': datetime.utcnow().isoformat(), 'status': 'success'}
        except Exception as e:
            log_weaviate_error('get project structure', e)
            return {'total_files': 0, 'class_count': 0, 'function_count': 0, 'projects': [], 'error': str(e), 'status': 'error'}

    def find_by_import(self, module_name: str, limit: int=50) -> List[Dict[str, Any]]:
        """
        Find all files that import a specific module.

        Args:
            module_name: Name of the module to search for
            limit: Maximum number of results to return

        Returns:
            List of files that import the module with their details
        """
        try:
            collection = self.client.collections.get('CodeMap')
            response = collection.query.fetch_objects(filters=Filter.by_property('imports').contains_any([module_name]), limit=min(limit, 100), return_properties=['file_path', 'imports', 'project_name', 'classes', 'functions', 'last_updated'])
            results = []
            for obj in response.objects:
                try:
                    props = obj.properties
                    matching_imports = [imp for imp in props.get('imports', []) if module_name.lower() in imp.lower()]
                    if matching_imports:
                        classes = []
                        functions = []
                        try:
                            if 'classes' in props and props['classes']:
                                classes = json.loads(props['classes']) if isinstance(props['classes'], str) else props['classes']
                            if 'functions' in props and props['functions']:
                                functions = json.loads(props['functions']) if isinstance(props['functions'], str) else props['functions']
                        except (json.JSONDecodeError, TypeError) as e:
                            logger.warning(f'Error parsing data for {props.get('file_path')}: {e}')
                        results.append({'file_path': props.get('file_path'), 'project_name': props.get('project_name'), 'last_updated': props.get('last_updated'), 'imports': matching_imports, 'classes': classes if isinstance(classes, list) else [], 'functions': functions if isinstance(functions, list) else [], 'metadata': {'id': str(obj.uuid) if hasattr(obj, 'uuid') else None}})
                        if len(results) >= limit:
                            break
                except Exception as e:
                    file_path = obj.properties.get('file_path', 'unknown')
                    logger.error(f'Error processing imports for {file_path}: {e}')
            return results
        except Exception as e:
            log_weaviate_error(f"find imports of '{module_name}'", e)
            return []

    def get_code_context(self, file_path: str, line_number: int) -> Dict[str, Any]:
        """
        Get context around a specific line in a file.

        Args:
            file_path: Path to the file (can be relative to project root)
            line_number: Line number to get context for (1-based)

        Returns:
            Dictionary with code context information
        """
        if not self._ensure_connection():
            return {'file_path': file_path, 'line_number': line_number, 'error': 'Not connected to Weaviate'}
        try:
            file_data = self.find_by_file_path(file_path)
            if not file_data:
                return {'file_path': file_path, 'line_number': line_number, 'error': 'File not found in code map'}
            context = {'file_path': file_path, 'line_number': line_number, 'project_name': file_data.get('project_name'), 'enclosing_function': None, 'enclosing_class': None, 'imports': file_data.get('imports', []), 'suggested_actions': []}

            def is_line_in_range(start: Optional[int], end: Optional[int]) -> bool:
                if start is None or end is None:
                    return False
                return start <= line_number <= end
            for cls in file_data.get('classes', []):
                if is_line_in_range(cls.get('start_line'), cls.get('end_line')):
                    context['enclosing_class'] = cls.get('name')
                    for method in cls.get('methods', []):
                        if is_line_in_range(method.get('start_line'), method.get('end_line')):
                            context['enclosing_function'] = f'{cls['name']}.{method['name']}'
                            context['method_signature'] = method.get('signature', '')
                            context['method_docstring'] = method.get('docstring', '')
                            break
                    break
            if not context['enclosing_function']:
                for func in file_data.get('functions', []):
                    if is_line_in_range(func.get('start_line'), func.get('end_line')):
                        context['enclosing_function'] = func.get('name')
                        context['function_signature'] = func.get('signature', '')
                        context['function_docstring'] = func.get('docstring', '')
                        break
            if context['enclosing_function']:
                context['suggested_actions'].extend([f'View usages of {context['enclosing_function']}', f'Find similar functions to {context['enclosing_function']}'])
            if context['enclosing_class']:
                context['suggested_actions'].extend([f'View class {context['enclosing_class']} definition', f'Find subclasses of {context['enclosing_class']}'])
            return context
        except Exception as e:
            log_weaviate_error(f'get context for {file_path}:{line_number}', e)
            return {'file_path': file_path, 'line_number': line_number, 'error': f'Error getting context: {str(e)}'}
