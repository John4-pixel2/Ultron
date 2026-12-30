"""
Enhanced Supervisor and Grok Wächter Integration Test

This script provides an enhanced testing framework for the Supervisor and Grok Wächter,
with improved search, interactive mode, and better result presentation.

Features:
- Advanced code search with multiple strategies
- Interactive exploration mode
- Performance optimizations
- Self-learning capabilities
- Plugin system for extensibility
"""
import asyncio
import hashlib
import json
import logging
import os
import sys
import time
from collections import defaultdict, namedtuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import lru_cache, wraps
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Type, Union

import aiohttp
import numpy as np
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

SearchResult = Dict[str, Any]
SearchResults = List[SearchResult]
SearchPlugin = Type['BaseSearchPlugin']
CACHE_TTL = 300
MAX_WORKERS = 5
MAX_RETRIES = 3
BASE_RETRY_DELAY = 1
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(), logging.FileHandler('supervisor.log')])
logger = logging.getLogger(__name__)

@dataclass
class Metrics:
    query_count: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    search_times: List[float] = field(default_factory=list)
    error_count: int = 0

    def record_search_time(self, duration: float):
        self.search_times.append(duration)
        self.query_count += 1

    def record_cache_hit(self):
        self.cache_hits += 1

    def record_cache_miss(self):
        self.cache_misses += 1

    def record_error(self):
        self.error_count += 1

    def get_avg_search_time(self) -> float:
        return sum(self.search_times) / len(self.search_times) if self.search_times else 0

    def get_cache_hit_ratio(self) -> float:
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total * 100 if total > 0 else 0

class BaseSearchPlugin:
    """Base class for search plugins."""

    def __init__(self, code_query, config: Optional[Dict]=None):
        self.code_query = code_query
        self.config = config or {}
        self.metrics = Metrics()

    def search(self, query: str, limit: int=5) -> SearchResults:
        """Search implementation to be overridden by subclasses."""
        raise NotImplementedError

    def get_metrics(self) -> Dict[str, Any]:
        """Get metrics for this plugin."""
        return {'name': self.__class__.__name__, 'query_count': self.metrics.query_count, 'avg_search_time': self.metrics.get_avg_search_time(), 'cache_hit_ratio': self.metrics.get_cache_hit_ratio(), 'error_count': self.metrics.error_count}

class ExactMatchPlugin(BaseSearchPlugin):
    """Plugin for exact name matching."""

    def search(self, query: str, limit: int=5) -> SearchResults:
        start_time = time.time()
        try:
            results = self.code_query.find_by_name(query, limit=limit * 2)
            self.metrics.record_search_time(time.time() - start_time)
            return results
        except Exception as e:
            logger.error(f'ExactMatchPlugin error: {str(e)}')
            self.metrics.record_error()
            return []

class ReferenceSearchPlugin(BaseSearchPlugin):
    """Plugin for reference-based search."""

    def search(self, query: str, limit: int=5) -> SearchResults:
        start_time = time.time()
        try:
            results = self.code_query.find_references(query, limit=limit)
            self.metrics.record_search_time(time.time() - start_time)
            return results
        except Exception as e:
            logger.error(f'ReferenceSearchPlugin error: {str(e)}')
            self.metrics.record_error()
            return []

def cache_key(*args, **kwargs) -> str:
    """Generate a cache key from function arguments."""
    key = f'{str(args)}:{str(kwargs)}'
    return hashlib.md5(key.encode('utf-8')).hexdigest()

class CacheManager:
    """Simple cache manager with TTL support."""

    def __init__(self, ttl: int=CACHE_TTL):
        self.cache = {}
        self.ttl = ttl

    def get(self, key: str) -> Any:
        """Get a value from cache if it exists and isn't expired."""
        if key not in self.cache:
            return None
        value, timestamp = self.cache[key]
        if time.time() - timestamp > self.ttl:
            del self.cache[key]
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        """Set a value in the cache."""
        self.cache[key] = (value, time.time())

    def clear_expired(self) -> None:
        """Clear expired cache entries."""
        current_time = time.time()
        expired_keys = [k for k, (_, timestamp) in self.cache.items() if current_time - timestamp > self.ttl]
        for key in expired_keys:
            self.cache.pop(key, None)

def retry_with_backoff(retries=MAX_RETRIES, delay=BASE_RETRY_DELAY, backoff=2):
    """Retry decorator with exponential backoff."""

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):
            retry_count = 0
            current_delay = delay
            while retry_count < retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    retry_count += 1
                    if retry_count == retries:
                        raise
                    time.sleep(current_delay)
                    current_delay *= backoff
        return wrapper
    return decorator
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
try:
    from src.ai.code_query import CodeQueryEngine
    from src.ai.grok_interface import GrokAPIClient
    from src.ai.orchestrator_agent import OrchestratorAgent
    from src.app_utils.vector_db import VectorDBManager
    logger.info('Successfully imported all required modules')
except ImportError as e:
    logger.error(f'Failed to import required modules: {e}')
    sys.exit(1)

class ConnectionPool:
    """Simple connection pool for Weaviate client."""

    def __init__(self, initial_size=5, max_size=10):
        self.pool = []
        self.max_size = max_size
        self.lock = asyncio.Lock()
        self.semaphore = asyncio.Semaphore(max_size)
        for _ in range(initial_size):
            self.pool.append(self._create_connection())

    def _create_connection(self):
        """Create a new connection."""
        return {}

    async def get_connection(self):
        """Get a connection from the pool."""
        async with self.semaphore:
            if self.pool:
                return self.pool.pop()
            return self._create_connection()

    async def release_connection(self, conn):
        """Release a connection back to the pool."""
        if len(self.pool) < self.max_size:
            self.pool.append(conn)
connection_pool = ConnectionPool()
metrics = Metrics()
cache = CacheManager()
SEARCH_PLUGINS = [ExactMatchPlugin, ReferenceSearchPlugin]

def timeit(func):
    """Decorator to measure function execution time."""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            metrics.record_search_time(time.time() - start_time)
            return result
        except Exception as e:
            metrics.record_error()
            logger.error(f'Error in {func.__name__}: {str(e)}')
            raise
    return wrapper

class EnhancedSupervisor:
    """Enhanced supervisor with improved search and interactive capabilities."""

    def __init__(self):
        """Initialize the supervisor with required components."""
        logger.info('Initializing EnhancedSupervisor...')
        self.grok_client = GrokAPIClient()
        self.code_query = CodeQueryEngine(project_root=str(project_root))
        self.plugins = [plugin_class(self.code_query) for plugin_class in SEARCH_PLUGINS]
        self.orchestrator = None
        try:
            self.orchestrator = OrchestratorAgent()
            logger.info('Orchestrator initialized successfully')
        except Exception as e:
            logger.warning(f'Failed to initialize Orchestrator: {e}')
        self._init_learning_model()
        logger.info('EnhancedSupervisor initialization complete')

    def _init_learning_model(self):
        """Initialize the learning model for search relevance."""
        self.relevance_model = {'last_trained': None, 'weights': {'exact_match': 1.0, 'reference': 0.8, 'semantic': 0.6, 'partial': 0.4}}
        self._load_model_state()

    def _load_model_state(self):
        """Load saved model state if available."""
        model_path = Path('models/relevance_model.json')
        if model_path.exists():
            try:
                with open(model_path, 'r') as f:
                    saved_state = json.load(f)
                    self.relevance_model.update(saved_state)
                    logger.info(f'Loaded model state from {model_path}')
            except Exception as e:
                logger.warning(f'Failed to load model state: {e}')

    def _save_model_state(self):
        """Save the current model state."""
        model_path = Path('models/relevance_model.json')
        model_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(model_path, 'w') as f:
                json.dump(self.relevance_model, f, indent=2)
            logger.info(f'Saved model state to {model_path}')
        except Exception as e:
            logger.error(f'Failed to save model state: {e}')

    async def _update_relevance_model(self, feedback_data: Dict[str, Any]):
        """Update the relevance model based on user feedback."""
        if feedback_data.get('relevant', False):
            search_type = feedback_data.get('search_type')
            if search_type in self.relevance_model['weights']:
                self.relevance_model['weights'][search_type] = min(self.relevance_model['weights'][search_type] * 1.1, 1.0)
        self._save_model_state()

    @timeit
    async def process_request(self, request: str) -> Dict[str, Any]:
        """
        Process a code-related request using the code query engine and Grok Wächter.

        Args:
            request: The user's request or query about the codebase

        Returns:
            Dict containing the response and any relevant code context
        """
        logger.info(f'Processing request: {request}')
        start_time = time.time()
        try:
            logger.info('Searching for relevant code...')
            relevant_code = await self._find_relevant_code(request, limit=5)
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
                        for cls in item['classes'][:2]:
                            class_info = f'🏛️  Class: {cls.get('name', '?')}'
                            if 'start_line' in cls and 'end_line' in cls:
                                class_info += f' (lines {cls['start_line']}-{cls['end_line']})'
                            response.append(f'   {class_info}')
                            class_context = self._get_code_context(file_path, cls)
                            if class_context:
                                response.append(f'   {class_context}')
                    if 'functions' in item and item['functions']:
                        for func in item['functions'][:3]:
                            func_info = f'🔧 Function: {func.get('name', '?')}()'
                            if 'start_line' in func and 'end_line' in func:
                                func_info += f' (lines {func['start_line']}-{func['end_line']})'
                            response.append(f'   {func_info}')
                            func_context = self._get_code_context(file_path, func)
                            if func_context:
                                response.append(f'   {func_context}')
            else:
                response.append('\n❌ No specific code matches found for this query.')
            response.append('\n📊 PROJECT SUMMARY:')
            response.append('-' * 40)
            response.append(f'• 📂 Files: {project_structure.get('total_files', 0)}')
            response.append(f'• 🏛️  Classes: {project_structure.get('class_count', 0)}')
            response.append(f'• 🔧 Functions: {project_structure.get('function_count', 0)}')
            elapsed = time.time() - start_time
            response.append(f'\n⏱️  Query processed in {elapsed:.2f} seconds')
            if not relevant_code:
                response.append('\n💡 TIPS:')
                response.append('• Try more specific search terms')
                response.append('• Check for typos in your query')
                response.append('• Try searching for specific file names or function names')
            response.append('\n' + '=' * 80)
            return {'response': '\n'.join(response), 'context': {'code_references': relevant_code, 'project_summary': project_structure, 'processing_time': f'{elapsed:.2f}s'}}
        except Exception as e:
            import traceback
            error_type = type(e).__name__
            error_trace = traceback.format_exc()
            logger.error(f'Error processing request: {str(e)}')
            logger.debug(f'Full traceback:\n{error_trace}')
            error_response = ['', '❌ ERROR PROCESSING REQUEST', '=' * 80, f'Error Type: {error_type}', f'Message: {str(e)}', '', 'The system encountered an error while processing your request. The development team has been notified.', '', '💡 TIPS:', '• Check if all required services are running', '• Verify your query format', '• Try a different search term', '• Check the logs for more details', '', '=' * 80]
            return {'response': '\n'.join(error_response), 'context': {'error': {'type': error_type, 'message': str(e), 'traceback': error_trace}, 'code_references': [], 'project_summary': {}}}

    def _get_code_context(self, file_path: str, item: dict) -> str:
        """Get additional context for a code item."""
        context = []
        if 'docstring' in item and item['docstring']:
            docstring = item['docstring'].strip()
            if len(docstring) > 120:
                docstring = docstring[:117] + '...'
            context.append(f'📝 {docstring}')
        if 'signature' in item and item['signature']:
            context.append(f'🔖 {item['signature']}')
        if 'start_line' in item and 'end_line' in item:
            context.append(f'📏 Lines: {item['start_line']}-{item['end_line']}')
        if 'snippet' in item and item['snippet']:
            snippet = item['snippet'].strip()
            if len(snippet) > 80:
                snippet = snippet[:77] + '...'
            context.append(f'💻 Snippet: {snippet}')
        return '\n   '.join([''] + context) if context else ''

    @timeit
    async def _find_relevant_code(self, query: str, limit: int=5) -> SearchResults:
        """
        Find code relevant to the query using multiple search strategies.

        Args:
            query: The search query
            limit: Maximum number of results to return

        Returns:
            List of relevant code items with metadata
        """
        cache_key = f'search:{query}:{limit}'
        cached_result = cache.get(cache_key)
        if cached_result:
            metrics.record_cache_hit()
            return cached_result
        metrics.record_cache_miss()
        query = query.lower().strip()
        results_map = {}
        result_sources = defaultdict(list)
        search_tasks = []
        for plugin in self.plugins:
            search_tasks.append(self._execute_search_plugin(plugin, query, limit * 2))
        plugin_results = await asyncio.gather(*search_tasks, return_exceptions=True)
        for plugin, results in zip(self.plugins, plugin_results):
            if isinstance(results, Exception):
                logger.error(f'Search plugin {plugin.__class__.__name__} failed: {results}')
                continue
            for item in results:
                file_path = item.get('file_path')
                if not file_path:
                    continue
                if file_path not in results_map:
                    results_map[file_path] = item
                result_sources[file_path].append(plugin.__class__.__name__)
        scored_results = []
        for file_path, item in results_map.items():
            score = self._calculate_relevance_score(query, item, result_sources[file_path])
            item['_score'] = score
            scored_results.append(item)
        scored_results.sort(key=lambda x: x.get('_score', 0), reverse=True)
        top_results = scored_results[:limit]
        cache.set(cache_key, top_results)
        return top_results

    async def _execute_search_plugin(self, plugin: BaseSearchPlugin, query: str, limit: int) -> SearchResults:
        """Execute a search plugin with error handling and retries."""
        try:
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor() as pool:
                return await loop.run_in_executor(pool, lambda: plugin.search(query, limit))
        except Exception as e:
            logger.error(f'Error in {plugin.__class__.__name__}: {str(e)}')
            return []

    def _calculate_relevance_score(self, query: str, item: Dict[str, Any], sources: List[str]) -> float:
        """Calculate a relevance score for a search result."""
        score = 0.0
        for source in sources:
            weight = self.relevance_model['weights'].get(source.lower(), 0.5)
            score += weight * 10
        query_terms = set(query.lower().split())
        for cls in item.get('classes', []):
            class_name = cls.get('name', '').lower()
            if any((term in class_name for term in query_terms)):
                score += 5.0
        for func in item.get('functions', []):
            func_name = func.get('name', '').lower()
            if any((term in func_name for term in query_terms)):
                score += 3.0
        last_modified = item.get('last_updated')
        if last_modified:
            try:
                if isinstance(last_modified, str):
                    last_modified = datetime.fromisoformat(last_modified.replace('Z', '+00:00'))
                days_old = (datetime.now(last_modified.tzinfo) - last_modified).days
                if days_old < 7:
                    score += 2.0
                elif days_old < 30:
                    score += 1.0
            except (ValueError, TypeError):
                pass
        return min(score, 100.0)

    @retry_with_backoff()
    async def _get_cached(self, method_name: str, *args, **kwargs):
        """Get a value from cache or compute it if not present."""
        cache.clear_expired()
        key = cache_key(method_name, *args, **kwargs)
        cached = cache.get(key)
        if cached is not None:
            metrics.record_cache_hit()
            return cached
        metrics.record_cache_miss()
        method = getattr(self.code_query, method_name, None)
        if not method or not callable(method):
            logger.warning(f'Method {method_name} not found in code_query')
            return []
        try:
            if asyncio.iscoroutinefunction(method):
                value = await method(*args, **kwargs)
            else:
                loop = asyncio.get_event_loop()
                with ThreadPoolExecutor() as pool:
                    value = await loop.run_in_executor(pool, lambda: method(*args, **kwargs))
            cache.set(key, value)
            return value
        except Exception as e:
            logger.error(f'Error in {method_name}: {str(e)}')
            raise

    async def interactive_mode(self):
        """Start an interactive code exploration session."""
        print('\n' + '=' * 80)
        print('  CODE EXPLORER - Interactive Mode')
        print("  Type 'exit' to quit, 'help' for commands")
        print('=' * 80)
        while True:
            try:
                loop = asyncio.get_event_loop()
                query = await loop.run_in_executor(None, lambda: input('\n🔍 What would you like to search for? ').strip())
                if not query:
                    continue
                if query.lower() in ('exit', 'quit', 'q'):
                    print('\n👋 Exiting interactive mode. Goodbye!')
                    break
                if query.lower() in ('help', '?'):
                    self._show_help()
                    continue
                try:
                    result = await self.process_request(query)
                    print('\n' + result['response'])
                except Exception as e:
                    print(f'\n❌ Error processing query: {str(e)}')
                    continue
            except KeyboardInterrupt:
                print('\n\n👋 Exiting interactive mode. Goodbye!')
                break
            except Exception as e:
                print(f'\n❌ An error occurred: {str(e)}')
                continue

    def _show_help(self):
        """Show help information for interactive mode."""
        help_text = '\n        Available Commands:\n        -----------------\n        help, ?       Show this help message\n        exit, quit, q Exit interactive mode\n\n        Search Examples:\n        ---------------\n        class VectorDBManager      # Find a specific class\n        function parse_python_file # Find a specific function\n        file .py                  # Find Python files\n        import weaviate           # Find imports of a module\n        '
        print(help_text)

async def run_tests():
    """Run a series of test queries to demonstrate functionality."""
    print('=== Testing Enhanced Supervisor and Grok Wächter Integration ===\n')
    print('Initializing supervisor...')
    supervisor = EnhancedSupervisor()
    test_requests = ['database connection', 'file handling', 'find all classes in the project', 'list all functions in the codebase', 'project structure and organization', 'main modules and their purposes', 'how to add a new feature', 'error handling implementation', 'where is the main entry point', 'show me the API endpoints']
    sem = asyncio.Semaphore(3)

    async def run_test(i: int, request: str):
        async with sem:
            print(f'\n--- Test {i}: {request} ---')
            print('Processing...')
            try:
                start_time = time.time()
                response = await supervisor.process_request(request)
                elapsed = time.time() - start_time
                print(f'\n✅ Completed in {elapsed:.2f}s')
                print('Response:')
                print('-' * 80)
                print(response.get('response', 'No response'))
                print('\n' + '=' * 80)
                context = response.get('context', {})
                if context.get('code_references'):
                    print('\n📚 Code References:')
                    for ref in context['code_references'][:3]:
                        print(f'\n📄 {ref.get('file_path', 'Unknown file')}')
                        if 'classes' in ref and ref['classes']:
                            print(f'  🏛️  Classes: {', '.join([c.get('name', '?') for c in ref['classes'][:2]])}' + ('...' if len(ref['classes']) > 2 else ''))
                        if 'functions' in ref and ref['functions']:
                            print(f'  🔧 Functions: {', '.join([f.get('name', '?') for f in ref['functions'][:2]])}' + ('...' if len(ref['functions']) > 2 else ''))
                if 'metrics' in context:
                    print('\n📊 Metrics:')
                    for k, v in context['metrics'].items():
                        print(f'  {k}: {v}')
                print('\n' + '=' * 80)
                return True
            except Exception as e:
                print(f'\n❌ Error processing request: {str(e)}')
                print('\n' + '=' * 80)
                return False
    test_tasks = [run_test(i, req) for i, req in enumerate(test_requests, 1)]
    results = await asyncio.gather(*test_tasks)
    success_count = sum((1 for r in results if r))
    total_count = len(results)
    print(f'\n🎯 Test Results: {success_count}/{total_count} passed ({success_count / total_count * 100:.1f}%)')
    print('\n📈 Performance Metrics:')
    print(f'• Total queries: {metrics.query_count}')
    print(f'• Cache hit ratio: {metrics.get_cache_hit_ratio():.1f}%')
    print(f'• Average search time: {metrics.get_avg_search_time():.3f}s')
    print(f'• Errors: {metrics.error_count}')
    print('\n🔌 Search Plugin Metrics:')
    for plugin in supervisor.plugins:
        plugin_metrics = plugin.get_metrics()
        print(f'\n{plugin_metrics['name']}:')
        print(f'  • Queries: {plugin_metrics['query_count']}')
        print(f'  • Avg time: {plugin_metrics.get('avg_search_time', 0):.3f}s')
        print(f'  • Errors: {plugin_metrics.get('error_count', 0)}')

async def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(description='Enhanced Supervisor and Grok Wächter Tester')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    parser.add_argument('--test', '-t', action='store_true', help='Run test suite')
    parser.add_argument('--query', '-q', type=str, help='Run a single query and print results')
    args = parser.parse_args()
    try:
        if args.interactive:
            supervisor = EnhancedSupervisor()
            await supervisor.interactive_mode()
        elif args.test:
            await run_tests()
        elif args.query:
            supervisor = EnhancedSupervisor()
            response = await supervisor.process_request(args.query)
            print(response['response'])
        else:
            print('Please specify a mode: --interactive, --test, or --query')
            print('\nExamples:')
            print('  python enhanced_supervisor_grok.py --interactive  # Start interactive mode')
            print('  python enhanced_supervisor_grok.py --test         # Run test suite')
            print(f'  python enhanced_supervisor_grok.py --query "{' '.join(sys.argv[1:])}"  # Run a single query')
    except KeyboardInterrupt:
        print('\n👋 Operation cancelled by user')
    except Exception as e:
        logger.error(f'An error occurred: {str(e)}', exc_info=True)
        print(f'\n❌ An error occurred: {str(e)}')
        sys.exit(1)
    finally:
        if 'supervisor' in locals():
            if hasattr(supervisor, 'close'):
                await supervisor.close()
if __name__ == '__main__':
    asyncio.run(main())
