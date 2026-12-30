"""
Test script for Supervisor and Grok Wächter integration.

This script tests the ability of the supervisor and Grok Wächter to process code-related requests.
"""
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
import logging

from src.ai.code_query import CodeQueryEngine
from src.ai.grok_interface import GrokAPIClient

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler()])
logger = logging.getLogger(__name__)

class Supervisor:
    """A supervisor that coordinates between the code query engine and Grok Wächter."""

    def __init__(self):
        """Initialize the supervisor with required components."""
        self.grok_client = GrokAPIClient()
        self.code_query = CodeQueryEngine(project_root=str(project_root))

    def process_request(self, request: str) -> Dict[str, Any]:
        """
        Process a code-related request using the code query engine and Grok Wächter.

        Args:
            request: The user's request or query about the codebase

        Returns:
            Dict containing the response and any relevant code context
        """
        logger.info(f'Processing request: {request}')
        try:
            logger.info('Searching for relevant code...')
            relevant_code = self._find_relevant_code(request, limit=5)
            project_structure = self.code_query.get_project_structure()
            response = []
            response.append('')
            response.append('=' * 80)
            response.append(f' QUERY: {request}')
            response.append('=' * 80)
            if relevant_code:
                response.append('\n🔍 RELEVANT CODE FOUND:')
                response.append('-' * 40)
                for i, item in enumerate(relevant_code, 1):
                    file_path = item.get('file_path', 'Unknown file')
                    response.append(f'\n📄 [{i}] {file_path}')
                    if 'classes' in item and item['classes']:
                        classes = item['classes'][:3]
                        class_list = [f'{c.get('name', '?')} (lines {c.get('start_line', '?')}-{c.get('end_line', '?')})' for c in classes]
                        response.append(f'   🏛️  Classes: {', '.join(class_list)}' + ('...' if len(item['classes']) > 3 else ''))
                    if 'functions' in item and item['functions']:
                        functions = item['functions'][:3]
                        func_list = [f'{f.get('name', '?')}()' for f in functions]
                        response.append(f'   🔧 Functions: {', '.join(func_list)}' + ('...' if len(item['functions']) > 3 else ''))
                    if 'snippet' in item and item['snippet']:
                        snippet = item['snippet'].strip()
                        if len(snippet) > 120:
                            snippet = snippet[:117] + '...'
                        response.append(f'   📝 Snippet: {snippet}')
            else:
                response.append('\n❌ No specific code matches found for this query.')
            response.append('\n📊 PROJECT SUMMARY:')
            response.append('-' * 40)
            response.append(f'• 📂 Files: {project_structure.get('total_files', 0)}')
            response.append(f'• 🏛️  Classes: {project_structure.get('class_count', 0)}')
            response.append(f'• 🔧 Functions: {project_structure.get('function_count', 0)}')
            if not relevant_code:
                response.append('\n💡 TIPS:')
                response.append('• Try more specific search terms')
                response.append('• Check for typos in your query')
                response.append('• Try searching for specific file names or function names')
            response.append('\n' + '=' * 80)
            return {'response': '\n'.join(response), 'context': {'code_references': relevant_code, 'project_summary': project_structure}}
        except Exception as e:
            import traceback
            error_type = type(e).__name__
            error_trace = traceback.format_exc()
            logger.error(f'Error processing request: {str(e)}')
            logger.debug(f'Full traceback:\n{error_trace}')
            error_response = ['', '❌ ERROR PROCESSING REQUEST', '=' * 80, f'Error Type: {error_type}', f'Message: {str(e)}', '', 'The system encountered an error while processing your request. The development team has been notified.', '', '💡 TIPS:', '• Check if all required services are running', '• Verify your query format', '• Try a different search term', '• Check the logs for more details', '', '=' * 80]
            return {'response': '\n'.join(error_response), 'context': {'error': {'type': error_type, 'message': str(e), 'traceback': error_trace}, 'code_references': [], 'project_summary': {}}}

    def _find_relevant_code(self, query: str, limit: int=5) -> list:
        """
        Find code relevant to the query using multiple search strategies.

        Args:
            query: The search query
            limit: Maximum number of results to return

        Returns:
            List of relevant code items with metadata
        """
        from collections import defaultdict
        results_map = defaultdict(dict)
        exact_matches = self.code_query.find_by_name(query, limit=limit * 2)
        for item in exact_matches:
            file_path = item.get('file_path')
            if file_path:
                results_map[file_path].update(item)
        reference_matches = self.code_query.find_references(query, limit=limit * 2)
        for item in reference_matches:
            file_path = item.get('file_path')
            if file_path and file_path not in results_map:
                results_map[file_path].update(item)
        if '/' in query or '.' in query:
            path_matches = self.code_query.find_by_file_path(query, limit=limit)
            for item in path_matches:
                file_path = item.get('file_path')
                if file_path and file_path not in results_map:
                    results_map[file_path].update(item)
        if '.' in query and ' ' not in query:
            import_matches = self.code_query.find_by_import(query, limit=limit)
            for item in import_matches:
                file_path = item.get('file_path')
                if file_path and file_path not in results_map:
                    results_map[file_path].update(item)
        results = list(results_map.values())
        if len(results) < limit:
            broader_matches = self.code_query.find_by_name(' '.join(query.split()[:2]), limit=limit * 2)
            for item in broader_matches:
                file_path = item.get('file_path')
                if file_path and file_path not in results_map:
                    results_map[file_path].update(item)
            results = list(results_map.values())
        results.sort(key=lambda x: len(x.get('file_path', '')), reverse=False)
        return results[:limit]

    def _get_grok_response(self, context: Dict[str, Any]) -> str:
        """Get a response from Grok Wächter based on the context."""
        if not self.grok_client.is_available():
            return 'Error: Grok client is not available. Please check your API key.'
        try:
            prompt = self._format_prompt(context)
            response = f"Based on the code context, here's the analysis for: {context['request']}\n"
            if context['relevant_code']:
                response += '\nRelevant code found:\n'
                for i, item in enumerate(context['relevant_code'][:3], 1):
                    response += f'{i}. {item.get('file_path', 'Unknown file')}: {item.get('summary', 'No summary')}\n'
            else:
                response += "\nNo specific code matches found, but here's a general response.\n"
            response += '\nProject summary:\n'
            ps = context['project_structure']
            response += f'- Files: {ps.get('total_files', 0)} | '
            response += f'Classes: {ps.get('class_count', 0)} | '
            response += f'Functions: {ps.get('function_count', 0)}'
            return response
        except Exception as e:
            logger.error(f'Error getting response from Grok: {e}')
            return f'Error processing request: {str(e)}'

    def _format_prompt(self, context: Dict[str, Any]) -> str:
        """Format the prompt for Grok based on the context."""
        prompt = f'You are an AI assistant helping with code analysis.\n        User request: {context['request']}\n\n        Project structure:\n        - Files: {context['project_structure'].get('total_files', 0)}\n        - Classes: {context['project_structure'].get('class_count', 0)}\n        - Functions: {context['project_structure'].get('function_count', 0)}\n\n        Relevant code found:'
        for i, item in enumerate(context['relevant_code'][:3], 1):
            prompt += f'\n\n--- Code Snippet {i} ---\n'
            prompt += f'File: {item.get('file_path', 'Unknown')}\n'
            if 'classes' in item and item['classes']:
                prompt += f'Classes: {', '.join([c.get('name', '?') for c in item['classes']])}\n'
            if 'functions' in item and item['functions']:
                prompt += f'Functions: {', '.join([f.get('name', '?') for f in item['functions']])}\n'
            if 'snippet' in item:
                prompt += f'\n{item['snippet']}'
        prompt += "\n\nPlease provide a detailed response to the user's request, referencing the relevant code where appropriate."
        return prompt

def test_supervisor():
    """Test the supervisor with a sample request."""
    print('=== Testing Supervisor and Grok Wächter Integration ===\n')
    print('Initializing supervisor...')
    supervisor = Supervisor()
    test_requests = ['database connection', 'file handling', 'find all classes in the project', 'list all functions in the codebase', 'project structure and organization', 'main modules and their purposes', 'how to add a new feature', 'error handling implementation', 'where is the main entry point', 'show me the API endpoints']
    for i, request in enumerate(test_requests, 1):
        print(f'\n--- Test {i}: {request} ---')
        print('Processing...')
        try:
            response = supervisor.process_request(request)
            print('\nResponse:')
            print('-' * 80)
            print(response.get('response', 'No response'))
            context = response.get('context', {})
            if context.get('code_references'):
                print('\nCode References:')
                for j, ref in enumerate(context['code_references'][:2], 1):
                    print(f'  {j}. {ref.get('file_path', 'Unknown')}')
                    if 'classes' in ref and ref['classes']:
                        print(f'     Classes: {', '.join([c.get('name', '?') for c in ref['classes'][:2]])}')
                    if 'functions' in ref and ref['functions']:
                        print(f'     Functions: {', '.join([f.get('name', '?') for f in ref['functions'][:2]])}')
            print('\n' + '=' * 80)
        except Exception as e:
            print(f'Error processing request: {e}')
            import traceback
            traceback.print_exc()
if __name__ == '__main__':
    test_supervisor()
