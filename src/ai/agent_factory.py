"""
Intelligente AgentFactory mit robusten Fallback-Mechanismen, die echte Agenten
instanziiert und detaillierte Gesundheitsberichte sammelt.
"""
import asyncio
import functools
import inspect
import json
import os
import sys
import threading
import time
import traceback
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache, wraps
from pathlib import Path
from queue import Empty, Queue
from typing import Any, Callable, Dict, List, Optional, Set, Type, Union

from dotenv import load_dotenv


class CircuitOpenError(Exception):
    """Exception raised when the circuit breaker is open."""
    pass

class ResourceManager:
    """Manages rate limiting and resource allocation for API clients."""

    def __init__(self):
        self.resource_limits = {'tokens_per_minute': 10000, 'requests_per_minute': 100, 'concurrent_requests': 10}
        self.usage = {'tokens_this_minute': 0, 'requests_this_minute': 0, 'active_requests': 0, 'last_reset': time.time()}
        self.lock = threading.Lock()

    def can_make_request(self, estimated_tokens=0):
        with self.lock:
            self._reset_if_needed()
            return self.usage['active_requests'] < self.resource_limits['concurrent_requests'] and self.usage['tokens_this_minute'] + estimated_tokens < self.resource_limits['tokens_per_minute'] and (self.usage['requests_this_minute'] < self.resource_limits['requests_per_minute'])

    def _reset_if_needed(self):
        current_time = time.time()
        if current_time - self.usage['last_reset'] > 60:
            self.usage.update({'tokens_this_minute': 0, 'requests_this_minute': 0, 'last_reset': current_time})

class CircuitBreaker:
    """Implements the circuit breaker pattern for fault tolerance."""

    def __init__(self, max_failures=5, reset_timeout=60):
        self.max_failures = max_failures
        self.reset_timeout = reset_timeout
        self.failures = 0
        self.last_failure = None
        self.state = 'closed'
        self.lock = threading.Lock()

    def execute(self, func, *args, **kwargs):
        with self.lock:
            if self.state == 'open':
                if time.time() - self.last_failure > self.reset_timeout:
                    self.state = 'half-open'
                else:
                    raise CircuitOpenError('Circuit breaker is open')
        try:
            result = func(*args, **kwargs)
            with self.lock:
                if self.state == 'half-open':
                    self._reset()
            return result
        except Exception as e:
            with self.lock:
                self._record_failure()
            raise

    def _record_failure(self):
        self.failures += 1
        self.last_failure = time.time()
        if self.failures >= self.max_failures:
            self.state = 'open'

    def _reset(self):
        self.state = 'closed'
        self.failures = 0
        self.last_failure = None

def ttl_cache(ttl_seconds=300):
    """Time-to-live cache decorator with thread safety."""

    def decorator(func):
        cache = {}
        cache_lock = threading.Lock()

        @wraps(func)
        def wrapper(*args, **kwargs):
            key = (args, frozenset(kwargs.items()))
            current_time = time.time()
            with cache_lock:
                if key in cache:
                    result, timestamp = cache[key]
                    if current_time - timestamp < ttl_seconds:
                        return result
                result = func(*args, **kwargs)
                cache[key] = (result, current_time)
                expired_keys = [k for k, (_, t) in cache.items() if current_time - t >= ttl_seconds]
                for k in expired_keys:
                    cache.pop(k, None)
                return result
        return wrapper
    return decorator

class RequestQueue:
    """Manages a queue of requests with rate limiting and circuit breaking."""

    def __init__(self, max_workers=5):
        """Initialize the request queue.

        Args:
            max_workers: Maximum number of concurrent worker threads
        """
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.resource_manager = ResourceManager()
        self.circuit_breaker = CircuitBreaker()
        self.queue = Queue()
        self.active = True
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()

    def submit(self, func, *args, **kwargs):
        """Submit a request to the queue for processing.

        Args:
            func: The function to execute
            *args: Positional arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            A Future object representing the result of the function call
        """
        if not self.active:
            raise RuntimeError('RequestQueue has been shut down')
        future = self.executor.submit(self._process_request, func, *args, **kwargs)
        return future

    def _process_request(self, func, *args, **kwargs):
        """Process a single request with rate limiting and circuit breaking."""
        estimated_tokens = kwargs.pop('estimated_tokens', 0)
        while not self.resource_manager.can_make_request(estimated_tokens):
            time.sleep(0.1)
        with self.resource_manager.lock:
            self.resource_manager.usage['active_requests'] += 1
            self.resource_manager.usage['requests_this_minute'] += 1
        try:
            result = self.circuit_breaker.execute(func, *args, **kwargs)
            if hasattr(result, 'usage') and hasattr(result.usage, 'total_tokens'):
                with self.resource_manager.lock:
                    self.resource_manager.usage['tokens_this_minute'] += result.usage.total_tokens
            return result
        finally:
            with self.resource_manager.lock:
                self.resource_manager.usage['active_requests'] -= 1

    def _worker_loop(self):
        """Worker thread that processes items from the queue."""
        while self.active:
            try:
                try:
                    item = self.queue.get(timeout=0.1)
                except Empty:
                    continue
                try:
                    func, args, kwargs, future = item
                    if not future.done():
                        try:
                            result = self._process_request(func, *args, **kwargs)
                            future.set_result(result)
                        except Exception as e:
                            future.set_exception(e)
                finally:
                    self.queue.task_done()
            except Exception as e:
                log('RequestQueue', f'Error in worker thread: {str(e)}', level='error')

    def shutdown(self, wait=True):
        """Shut down the request queue.

        Args:
            wait: If True, wait for all pending requests to complete
        """
        self.active = False
        if wait:
            self.queue.join()
        self.executor.shutdown(wait=wait)
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from typing import Protocol


class IsAClient(Protocol):
    """Defines the contract that all client objects must follow."""
    client_name: str
    model: str

    def is_available(self) -> bool:
        ...

    def check_model_availability(self) -> dict:
        ...

    def get_text_response(self, *args, **kwargs) -> dict:
        ...

    def get_json_response(self, *args, **kwargs) -> dict:
        ...
from src.ai.agent_types import AgentType
from src.ai.architect_agent import ArchitectAgent
from src.ai.code_auditor_agent import CodeAuditorAgent
from src.ai.code_mapper import CodeMapper
from src.ai.contextual_retriever_agent import ContextualRetrieverAgent
from src.ai.design_reviewer_agent import DesignReviewerAgent
from src.ai.developer_ai import DeveloperAI
from src.ai.grok_interface_clean import GrokAPIClient
from src.ai.prompt_generator_agent import PromptGeneratorAgent
from src.ai.qwen_interface import QwenAPIClient
from src.ai.supabase_agent import SupabaseAgent
from src.ai.system_auditor_agent import SystemAuditorAgent
from src.ai.triage_agent import TriageAgent
from src.ai.xai_interface import XAIClient
from src.utils.agent_log import log


class FallbackClient:
    """A simple, dependency-free client for when no real LLM APIs are available."""

    def __init__(self):
        self.model = 'fallback-model'
        self.client_name = 'FallbackClient'
        self.simulation_mode = True

    def is_available(self) -> bool:
        return True

    def check_model_availability(self) -> dict:
        return {'status': 'ok'}

    def get_text_response(self, *_args, **_kwargs) -> dict:
        return {'success': True, 'content': 'Fallback response'}

    def get_json_response(self, *_args, **_kwargs) -> dict:
        return {'success': True, 'content': {'plan': 'fallback plan'}}

class AgentFactory:
    """Intelligente AgentFactory mit robusten Fallback-Mechanismen"""

    def __init__(self, env: str=None):
        """
        Initializes the AgentFactory with environment-specific configuration.

        Args:
            env: The environment to use (e.g., 'development', 'production').
                 If None, uses ENV environment variable or defaults to 'development'.
        """
        self.environment = env or os.getenv('ENV', 'development')
        self.clients: List[Dict[str, Any]] = []
        self.available_clients: List[Dict[str, Any]] = []
        self.primary_client: Optional[IsAClient] = None
        self.client_health_reports: Dict[str, Dict[str, Any]] = {}
        self.request_queue = self._init_request_queue()
        self.circuit_breaker = CircuitBreaker()
        self.health_check_thread = None
        self._load_environment()
        self._discover_clients()
        self._start_health_monitoring()

    def _load_environment(self):
        """Load environment variables with proper precedence."""
        load_dotenv(os.path.join(PROJECT_ROOT, '.env'), override=False)
        if self.environment == 'development':
            load_dotenv(os.path.join(PROJECT_ROOT, '.env.local'), override=True)
        elif self.environment == 'production':
            load_dotenv(os.path.join(PROJECT_ROOT, '.env.production'), override=False)

    def _init_request_queue(self):
        """Initialize the request queue with appropriate settings."""
        max_workers = min(32, (os.cpu_count() or 1) * 5)
        return RequestQueue(max_workers=max_workers)

    def _initialize_with_retry(self, client_class, max_retries=3, **kwargs):
        """Initialize a client with retry logic and exponential backoff."""
        last_exception = None
        for attempt in range(max_retries):
            try:
                return client_class(**kwargs)
            except Exception as e:
                last_exception = e
                if attempt == max_retries - 1:
                    break
                wait_time = 2 ** attempt * 0.5
                log('AgentFactory', f'Retry {attempt + 1}/{max_retries} for {client_class.__name__} in {wait_time:.1f}s: {str(e)}', level='warning')
                time.sleep(wait_time)
        raise last_exception

    def _start_health_monitoring(self):
        """Start background health monitoring for all clients."""
        if self.health_check_thread and self.health_check_thread.is_alive():
            return

        def health_check():
            while True:
                try:
                    for client_info in self.available_clients:
                        try:
                            if not client_info['instance'].is_available():
                                log('AgentFactory', f'Client {client_info['name']} became unavailable, attempting to recover...', level='error')
                                self._recover_client(client_info)
                        except Exception as e:
                            log('AgentFactory', f'Health check failed for {client_info['name']}: {str(e)}', level='error')
                    time.sleep(60)
                except Exception as e:
                    log('AgentFactory', f'Health monitoring error: {str(e)}', level='error')
                    time.sleep(60)
        self.health_check_thread = threading.Thread(target=health_check, daemon=True)
        self.health_check_thread.start()

    def _recover_client(self, client_info):
        """Attempt to recover a failed client."""
        try:
            client_info['instance'] = self._initialize_with_retry(client_info['class'], **client_info.get('init_kwargs', {}))
            log('AgentFactory', f'Successfully recovered client {client_info['name']}', level='info')
            return True
        except Exception as e:
            log('AgentFactory', f'Failed to recover client {client_info['name']}: {str(e)}', level='error')
            return False

    def _discover_clients(self):
        """Discover available clients with enhanced error handling and health monitoring."""
        log('AgentFactory', 'Discovering available clients...')
        self.clients = []
        self.available_clients = []
        client_configs = [{'name': 'Groq', 'class': GrokAPIClient, 'env_vars': ['GROQ_API_KEY'], 'fallback_to_simulation': True, 'priority': 1, 'supports_code_generation': True, 'default_model': 'llama-3.3-70b-versatile', 'kwargs': {'env': self.environment, 'model': 'llama-3.3-70b-versatile'}, 'health_check_interval': 300}, {'name': 'Qwen', 'class': QwenAPIClient, 'env_vars': ['QWEN_API_KEY'], 'fallback_to_simulation': True, 'priority': 2, 'supports_code_generation': True, 'default_model': 'qwen-max', 'kwargs': {'env': self.environment}}]
        real_clients = []
        simulated_clients = []
        for config in client_configs:
            client_name = config['name']
            client_class = config['class']
            required_vars = config['env_vars']
            fallback_to_simulation = config.get('fallback_to_simulation', False)
            missing_vars = [var for var in required_vars if not os.getenv(var)]
            if missing_vars and (not fallback_to_simulation):
                log('AgentFactory', f'Skipping {client_name} - Missing required env vars: {', '.join(missing_vars)}', level='warning')
                continue
            try:
                init_kwargs = config.get('kwargs', {}).copy()
                if hasattr(client_class, 'SUPPORTS_SIMULATION') and client_class.SUPPORTS_SIMULATION:
                    init_kwargs['simulation_mode'] = bool(missing_vars) and fallback_to_simulation
                client_instance = self._initialize_with_retry(client_class, **init_kwargs)
                if client_instance.is_available():
                    is_simulated = getattr(client_instance, 'simulation_mode', False) or getattr(client_instance, 'is_simulation', False) or init_kwargs.get('simulation_mode', False)
                    client_info = {'name': client_name if not is_simulated else f'{client_name} (Simulation)', 'class': client_class, 'instance': client_instance, 'priority': config.get('priority', 0), 'supports_code_generation': config.get('supports_code_generation', False), 'init_kwargs': init_kwargs, 'simulation_mode': is_simulated, 'last_health_check': time.time(), 'health_status': 'healthy' if not is_simulated else 'healthy_simulation'}
                    if is_simulated:
                        simulated_clients.append(client_info)
                        log('AgentFactory', f'Initialized {client_name} in SIMULATION mode.')
                    else:
                        real_clients.append(client_info)
                        log('AgentFactory', f'Initialized {client_name} in REAL mode.')
            except Exception as e:
                log('AgentFactory', f'Failed to initialize {client_name} client: {str(e)}', level='error')
                if fallback_to_simulation:
                    pass
        real_clients.sort(key=lambda x: x.get('priority', 0), reverse=True)
        simulated_clients.sort(key=lambda x: x.get('priority', 0), reverse=True)
        if real_clients:
            self.available_clients = real_clients + simulated_clients
            log('AgentFactory', f'Selected {len(real_clients)} REAL clients and {len(simulated_clients)} simulated clients.')
        else:
            self.available_clients = simulated_clients
            if simulated_clients:
                log('AgentFactory', '⚠️ No real clients available. Using SIMULATED clients as fallback.', level='warning')
        if self.available_clients:
            self.primary_client = self.available_clients[0]['instance']
            log('AgentFactory', f'Primary client set to: {self.available_clients[0]['name']} (simulation_mode={self.available_clients[0]['simulation_mode']})')
        else:
            self.primary_client = FallbackClient()
            log('AgentFactory', 'No clients available, using fallback client', level='warning')
        self.clients = [client_info['instance'] for client_info in self.available_clients]
        if not self.available_clients:
            log('AgentFactory', '🛡️  No real clients available. Creating fallback mock client.', level='warning')
            fallback = FallbackClient()
            self.clients.append(fallback)
            self.primary_client = fallback
            self.available_clients.append({'name': 'FallbackClient', 'class': FallbackClient, 'instance': fallback, 'priority': -100, 'supports_code_generation': False, 'init_kwargs': {}, 'simulation_mode': True, 'last_health_check': time.time(), 'health_status': 'fallback'})
        log('AgentFactory', f'Client discovery complete. Found {len(self.clients)} available clients.', level='info')

    def get_health_summary(self) -> Dict[str, Any]:
        """
        AQUAL-FIXED: Implementiert Selbstauskunft-Prinzip.
        Analysiert den eigenen Zustand und gibt strukturierten Bericht zurück.
        """
        available_clients = []
        real_clients_available = 0
        for client_info in self.available_clients:
            client = client_info['instance']
            try:
                is_available = client.is_available() if hasattr(client, 'is_available') else True
                is_fallback = client_info['name'] == 'FallbackClient' or 'fallback' in client_info['name'].lower()
                if is_available and (not is_fallback):
                    real_clients_available += 1
                client_data = {'provider': client_info['name'], 'model': getattr(client, 'model', 'unknown'), 'is_available': is_available, 'simulation_mode': client_info.get('simulation_mode', False), 'is_fallback': is_fallback}
                available_clients.append(client_data)
            except Exception as e:
                available_clients.append({'provider': client_info['name'], 'model': getattr(client, 'model', 'unknown'), 'is_available': False, 'error': str(e), 'is_fallback': False})
        if real_clients_available > 0:
            status = '✅ PASSED'
        elif any((c.get('is_fallback', False) for c in available_clients)):
            status = '🟡 DEGRADED'
        else:
            status = '🔴 FAILED'
        return {'status': status, 'available_clients': available_clients, 'real_clients_count': real_clients_available, 'total_clients_count': len(available_clients)}

    def _measure_latency(self, client) -> float:
        """Measure the latency of a client's response."""
        try:
            start_time = time.time()
            if hasattr(client, 'ping'):
                client.ping()
            else:
                client.is_available()
            return time.time() - start_time
        except Exception:
            return float('inf')

    def get_client(self, purpose=None, priority='balanced', agent_type=None):
        """Get the best client for a specific purpose or priority.

        Args:
            purpose: The intended use case ('code_generation', 'reasoning', etc.)
            priority: 'speed', 'accuracy', or 'balanced'
            agent_type: Optionaler Agent-Typ (z. B. 'developer_ai'). Wenn gesetzt,
                werden die Kandidaten nach config/agent_model_mapping.json priorisiert:
                task_types-Übereinstimmung mit purpose, dann primary_model-/fallback-
                Modell-Kompatibilität mit dem Client-Modell.

        Returns:
            The best available client instance
        """
        if not self.available_clients:
            raise RuntimeError('No clients available')
        candidates = list(self.available_clients)

        # --- Agent-type-aware Priorisierung via agent_model_mapping.json ---
        if agent_type:
            try:
                mapping_path = (
                    Path(__file__).parent.parent.parent / "config" / "agent_model_mapping.json"
                )
                if mapping_path.exists():
                    with open(mapping_path, 'r') as f:
                        mapping = json.load(f)
                agent_config = mapping.get('agent_model_mapping', {}).get(agent_type)
                if agent_config:
                    task_types: Set[str] = set(agent_config.get('task_types', []))
                    primary = agent_config.get('primary_model', '') or ''
                    fallbacks = agent_config.get('fallback_models', []) or []

                    def _score(c: Dict[str, Any]) -> int:
                        instance = c['instance']
                        model = getattr(instance, 'model', '').lower()
                        score_val = 0
                        # Task-Typ passt zum purpose?
                        if purpose and task_types and purpose in task_types:
                            score_val += 100
                        # Primary-Modell passt zum Client-Modell?
                        if primary and primary.lower() in model:
                            score_val += 50
                        # Mindestens ein Fallback-Modell passt?
                        for fb in fallbacks:
                            if fb and fb.lower() in model:
                                score_val += 25
                                break
                        # Code-Gen-Unterstützung bei code_generation?
                        if purpose == 'code_generation' and c.get('supports_code_generation', False):
                            score_val += 10
                        return score_val

                    candidates.sort(key=_score, reverse=True)
                    # Nur Kandidaten mit Treffer behalten, falls welche matched haben
                    matched = [c for c in candidates if _score(c) > 0]
                    if matched:
                        candidates = matched
            except Exception as e:
                log('AgentFactory', f'Could not apply agent model mapping: {e}', level='debug')

        if purpose == 'code_generation':
            candidates = [c for c in candidates if c.get('supports_code_generation', False)]
            if not candidates:
                candidates = list(self.available_clients)
        if priority == 'speed':
            candidates.sort(key=lambda c: self._measure_latency(c['instance']))
        elif priority == 'accuracy':
            model_ranks = {'gpt-4': 100, 'gpt-3.5-turbo': 80, 'llama-3.3-70b': 90, 'qwen-max': 85, 'default': 50}

            def _accuracy_rank(c: Dict[str, Any]) -> int:
                model = getattr(c['instance'], 'model', '').lower()
                for key, rank in model_ranks.items():
                    if key != 'default' and model.startswith(key):
                        return rank
                return model_ranks['default']

            candidates.sort(key=_accuracy_rank, reverse=True)
        else:
            candidates.sort(key=lambda c: c.get('priority', 0), reverse=True)
        return candidates[0]['instance']

    @ttl_cache(ttl_seconds=300)
    def get_cached_response(self, client_name: str, prompt: str, **kwargs):
        """Get a cached response if available, otherwise fetch and cache it."""
        client = next((c['instance'] for c in self.available_clients if c['name'].lower() == client_name.lower()), None)
        if not client:
            raise ValueError(f'Client {client_name} not found')
        return client.get_response(prompt, **kwargs)

    def submit_request(self, func: Callable, *args, **kwargs):
        """Submit a request to be processed with rate limiting and circuit breaking."""
        return self.request_queue.submit(func, *args, **kwargs)

    async def process_batch(self, inputs: List[Any], callback: Callable=None):
        """Process a batch of inputs asynchronously."""
        return await self.batch_processor.add_request(inputs, callback)

    def get_primary_client(self) -> Optional[IsAClient]:
        """Wählt den besten verfügbaren Client basierend auf der Prioritätenliste."""
        if not self.available_clients:
            return None
        return self.available_clients[0]['instance']

    def create_agents(self) -> Dict[AgentType, object]:
        """
        Creates the agent swarm with the best available tools.

        Returns:
            Dictionary mapping AgentType to agent instances.
        """
        primary_client = self.get_primary_client()
        if not primary_client:
            log('AgentFactory', '🔴 No clients available, cannot create real agents.', level='error')
            return {}
        log('AgentFactory', f'🧠 Using primary client: {primary_client.__class__.__name__} with model {primary_client.model} in {self.environment} environment')
        try:
            retriever = ContextualRetrieverAgent(clients=self.clients, project_root=PROJECT_ROOT)
            mapper = CodeMapper(root_dir=str(PROJECT_ROOT))
            triage_analyzer_agent = TriageAgent(clients=self.clients, retriever=retriever, mapper=mapper)
            supabase_agent = SupabaseAgent(project_root=PROJECT_ROOT)
            if supabase_agent.is_available():
                log('AgentFactory', '✅ Supabase agent initialized successfully', level='success')
            else:
                log('AgentFactory', '⚠️ Supabase agent initialization failed - running in limited mode', level='warning')
            agents = {AgentType.DEVELOPER: DeveloperAI(clients=self.clients), AgentType.ARCHITECT: ArchitectAgent(client=primary_client), AgentType.DESIGN_REVIEWER: DesignReviewerAgent(client=primary_client), AgentType.PROMPT_GENERATOR: PromptGeneratorAgent(client=primary_client), AgentType.CODE_AUDITOR: CodeAuditorAgent(), AgentType.SYSTEM_AUDITOR: SystemAuditorAgent(), AgentType.TRIAGE: triage_analyzer_agent, AgentType.ANALYZER: triage_analyzer_agent, AgentType.CODE_MAPPER: mapper, AgentType.SUPABASE: supabase_agent}
            if supabase_agent.is_available():
                supabase_agent.log_agent_activity(agent_type='AgentFactory', activity='agent_initialization', metadata={'agents_initialized': len(agents), 'primary_client': primary_client.__class__.__name__, 'environment': self.environment})
            return agents
        except Exception as e:
            log('AgentFactory', f'🔴 Failed to create real agents: {e}', level='error')
            traceback.print_exc()
            return {}
if __name__ == '__main__':
    "\n    Provides a simple standalone 'health check' for the AgentFactory.\n    This block only runs when the script is executed directly.\n    "
    print('\n--- 🏭 AgentFactory Standalone Health Check ---')
    try:
        from dotenv import load_dotenv
        load_dotenv(dotenv_path=os.path.join(PROJECT_ROOT, '.env'))
        factory = AgentFactory()
        print('\n--- Client Health Summary ---')
        health_summary = factory.get_health_summary()
        if not health_summary:
            log('AgentFactory', 'No clients were discovered.', level='info')
        else:
            for client_name, report in health_summary.items():
                status = '✅ OK' if report.get('status') == 'ok' else f'🔴 {report.get('reason', 'Unknown Error')}'
                log('AgentFactory', f'- {client_name}: {status}')
        primary_client = factory.get_primary_client()
        if primary_client:
            log('AgentFactory', f'Primary client selected: {primary_client.client_name} (Model: {primary_client.model})', level='info')
        else:
            log('AgentFactory', '⚠️ No primary client could be selected.', level='info')
    except Exception as e:
        log('AgentFactory', f'An unexpected error occurred during the health check: {e}', level='error')
        traceback.print_exc()
