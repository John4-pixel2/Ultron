"""
Integration test for Triage Agent with Code Mapper.

This script demonstrates how the triage agent can use the CodeQueryEngine
to analyze issues and find relevant code.
"""
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

project_root = Path(__file__).parent.parent
src_path = project_root / 'src'
for path in [str(project_root), str(src_path)]:
    if path not in sys.path:
        sys.path.insert(0, path)
from ai.code_query import CodeQueryEngine
from app_utils.vector_db import db_manager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler()])
logger = logging.getLogger(__name__)

class MockTriageAgent:
    """Mock implementation of a triage agent for testing."""

    def __init__(self, code_query: CodeQueryEngine):
        self.code_query = code_query

    def analyze_issue(self, issue_description: str) -> dict:
        """Analyze an issue and find relevant code."""
        logger.info(f'Analyzing issue: {issue_description}')
        keywords = self._extract_keywords(issue_description)
        results = {}
        for keyword in keywords:
            logger.info(f'Searching for code related to: {keyword}')
            name_matches = self.code_query.find_by_name(keyword, limit=3)
            ref_matches = self.code_query.find_references(keyword, limit=2)
            all_matches = {}
            for match in name_matches + ref_matches:
                file_path = match.get('file_path')
                if file_path and file_path not in all_matches:
                    all_matches[file_path] = match
            if all_matches:
                results[keyword] = list(all_matches.values())
        project_structure = self.code_query.get_project_structure()
        return {'issue': issue_description, 'relevant_code': results, 'project_stats': {'total_files': project_structure.get('total_files', 0), 'total_classes': project_structure.get('class_count', 0), 'total_functions': project_structure.get('function_count', 0)}}

    def _extract_keywords(self, text: str) -> list:
        """Extract potential code-related keywords from text."""
        stop_words = {'the', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'with', 'a', 'an', 'when', 'failure', 'error'}
        words = [w.lower().strip('.,!?()[]{}') for w in text.split()]
        return [w for w in words if w and w not in stop_words and (len(w) > 3)]

def add_sample_data():
    """Add sample data to Weaviate for testing."""
    logger.info('Adding sample data to Weaviate...')
    sample_data = [{'file_path': 'src/app_utils/vector_db.py', 'file_hash': 'abc123', 'imports': ['weaviate', 'logging', 'typing', 'json'], 'classes': json.dumps([{'name': 'VectorDBManager', 'docstring': 'Manages connection and operations with Weaviate vector database.', 'methods': [{'name': '__init__', 'signature': "__init__(self, url: str = 'http://localhost:8080')", 'docstring': 'Initialize the database manager.'}, {'name': 'connect', 'signature': 'connect(self) -> bool', 'docstring': 'Connect to Weaviate.'}, {'name': 'close', 'signature': 'close(self) -> None', 'docstring': 'Close the connection to Weaviate.'}], 'start_line': 30, 'end_line': 200}]), 'functions': json.dumps([{'name': 'get_weaviate_client', 'signature': 'get_weaviate_client(url: str = None) -> weaviate.Client', 'docstring': 'Get a Weaviate client instance.', 'start_line': 10, 'end_line': 25}]), 'last_updated': '2025-11-15T12:00:00Z', 'project_name': 'PythonProject10'}, {'file_path': 'src/ai/code_mapper.py', 'file_hash': 'def456', 'imports': ['ast', 'pathlib', 'typing', 'json', 'logging'], 'classes': json.dumps([{'name': 'CodeMapper', 'docstring': 'Maps code structure and relationships for a Python project.', 'methods': [{'name': '__init__', 'signature': '__init__(self, project_root: str)', 'docstring': 'Initialize the code mapper.'}, {'name': 'generate_code_map', 'signature': 'generate_code_map(self) -> Dict', 'docstring': 'Generate a code map for the project.'}, {'name': '_parse_file', 'signature': '_parse_file(self, file_path: Path) -> Optional[Dict]', 'docstring': 'Parse a Python file and extract its structure.'}], 'start_line': 50, 'end_line': 300}]), 'functions': json.dumps([{'name': 'parse_python_file', 'signature': 'parse_python_file(file_path: Union[str, Path]) -> Dict', 'docstring': 'Parse a Python file and return its structure.', 'start_line': 20, 'end_line': 45}]), 'last_updated': '2025-11-15T13:30:00Z', 'project_name': 'PythonProject10'}, {'file_path': 'src/ai/agents/triage_agent.py', 'file_hash': 'ghi789', 'imports': ['typing', 'logging', 'pathlib', 'ai.code_query'], 'classes': json.dumps([{'name': 'TriageAgent', 'docstring': 'Agent responsible for triaging and analyzing code issues.', 'methods': [{'name': '__init__', 'signature': '__init__(self, code_query: CodeQueryEngine)', 'docstring': 'Initialize the triage agent.'}, {'name': 'analyze_issue', 'signature': 'analyze_issue(self, issue: str) -> Dict', 'docstring': 'Analyze an issue and find relevant code.'}, {'name': 'suggest_fixes', 'signature': 'suggest_fixes(self, issue: str) -> List[str]', 'docstring': 'Suggest potential fixes for an issue.'}], 'start_line': 25, 'end_line': 150}]), 'functions': json.dumps([]), 'last_updated': '2025-11-16T09:15:00Z', 'project_name': 'PythonProject10'}]
    try:
        collection = db_manager.client.collections.get('CodeMap')
        objects = collection.query.fetch_objects(limit=1000, return_properties=['file_path'])
        if objects.objects:
            for obj in objects.objects:
                try:
                    collection.data.delete_by_id(obj.uuid)
                except Exception as e:
                    logger.warning(f'Failed to delete object {obj.uuid}: {e}')
        for item in sample_data:
            collection.data.insert(properties=item)
        logger.info(f'Added {len(sample_data)} sample code maps to Weaviate')
        return True
    except Exception as e:
        logger.error(f'Error adding sample data: {e}')
        return False

def test_code_query_engine():
    """Test the CodeQueryEngine directly."""
    logger.info('Testing CodeQueryEngine...')
    query_engine = CodeQueryEngine(project_root=str(project_root))
    print("\n=== Testing find_by_name('CodeMapper') ===")
    results = query_engine.find_by_name('CodeMapper')
    for i, result in enumerate(results, 1):
        print(f'{i}. {result.get('file_path')}')
        if result.get('classes'):
            print(f'   Classes: {', '.join((c.get('name', '?') for c in result['classes']))}')
    print("\n=== Testing find_references('CodeQueryEngine') ===")
    refs = query_engine.find_references('CodeQueryEngine')
    for i, ref in enumerate(refs, 1):
        print(f'{i}. {ref.get('file_path')}')
    print("\n=== Testing get_code_context('src/ai/code_mapper.py', 100) ===")
    context = query_engine.get_code_context('src/ai/code_mapper.py', 100)
    print(f'File: {context.get('file_path')}')
    print(f'Enclosing Class: {context.get('enclosing_class')}')
    print(f'Enclosing Function: {context.get('enclosing_function')}')
    print(f'Suggested Actions: {', '.join(context.get('suggested_actions', []))}')
    print('\n=== Testing get_project_structure() ===')
    structure = query_engine.get_project_structure()
    print(f'Total Files: {structure.get('total_files')}')
    print(f'Total Classes: {structure.get('class_count')}')
    print(f'Total Functions: {structure.get('function_count')}')
    print(f'Projects: {', '.join(structure.get('projects', []))}')

def test_triage_workflow():
    """Test the triage agent workflow with the code mapper."""
    query_engine = CodeQueryEngine(project_root=str(project_root))
    triage_agent = MockTriageAgent(code_query=query_engine)
    test_issues = ['Error in VectorDBManager connection', 'Issue with CodeMapper class initialization', 'TriageAgent not finding relevant code']
    for issue in test_issues:
        print('\n' + '=' * 100)
        print(f'ISSUE: {issue}')
        print('=' * 100)
        result = triage_agent.analyze_issue(issue)
        print('\nRELEVANT CODE FOUND:')
        for keyword, matches in result['relevant_code'].items():
            print(f'\nKeyword: {keyword}')
            for i, match in enumerate(matches, 1):
                print(f'  {i}. {match.get('file_path')}')
                if match.get('classes'):
                    classes = [c.get('name', '?') for c in match.get('classes', [])]
                    if classes:
                        print(f'     Classes: {', '.join(classes)}')
                if match.get('functions'):
                    funcs = [f.get('name', '?') for f in match.get('functions', [])]
                    if funcs:
                        print(f'     Functions: {', '.join(funcs)}')
        print('\nPROJECT STATS:')
        stats = result['project_stats']
        for k, v in stats.items():
            print(f'  {k.replace('_', ' ').title()}: {v}')
if __name__ == '__main__':
    if add_sample_data():
        test_code_query_engine()
        test_triage_workflow()
    else:
        print('Failed to add sample data. Cannot run tests.')
        sys.exit(1)
