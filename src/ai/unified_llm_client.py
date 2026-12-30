"""
Unified LLM Client with Multi-Provider Fallback System
Supports multiple LLM providers with automatic failover
"""

import json
import logging
import os
import asyncio
import random
import time
from pathlib import Path
from typing import Any, Dict, Optional, List, Set
from enum import Enum
import aiohttp # Use aiohttp for async requests

from src.ai.model_routing import (
    filter_models_for_provider,
    infer_provider,
    is_provider_compatible,
    resolve_model_for_provider,
)

# Import Groq client, but handle ImportError if not installed
try:
    from groq import AsyncGroq
except ImportError:
    AsyncGroq = None

logger = logging.getLogger(__name__)


class LLMProvider(Enum):
    """Available LLM providers"""
    GROQ = "groq"
    FREE_LLM_API = "free_llm_api"
    SIMULATION = "simulation"


class UnifiedLLMClient:
    """
    Unified LLM client that tries multiple providers in order
    Falls back to simulation mode if all providers fail
    """

    def __init__(self, model: str = None, api_key: Optional[str] = None, 
                 env: str = None, simulation_mode: bool = False, agent_type: Optional[str] = None,
                 enable_cost_tracking: bool = True, free_llm_url: Optional[str] = None, force_provider: Optional[LLMProvider] = None):
        """Initialize the unified LLM client with fallback chain"""        
        self.model = model
        self.simulation_mode = simulation_mode
        self.active_provider = None
        self.client = None
        self.agent_type = agent_type
        self.enable_cost_tracking = enable_cost_tracking
        self.cost_tracking_service = None
        self.retry_attempts = 2
        self.retry_delay_seconds = 1.0
        self.last_retry_count = 0
        self.last_error_type = None
        # Agent-Mapping (wird vom _apply_agent_model_mapping befüllt,
        # überschreibt selbst NICHT self.model).
        self.agent_primary_model: Optional[str] = None
        self.agent_fallback_models: List[str] = []
        self.agent_task_types: List[str] = []
        self.agent_provider_preference: str = "auto"
        # FreeLLM-Katalog-Cache (modellId -> vorhanden), TTL 10 Min.
        self._free_llm_catalog: Optional[List[Dict[str, Any]]] = None
        self._free_llm_catalog_ts: float = 0.0
        
        if enable_cost_tracking:
            try:
                from src.ai.cost_tracking_service import get_cost_tracking_service
                self.cost_tracking_service = get_cost_tracking_service()
                logger.info("✅ Cost tracking enabled")
            except Exception as e:
                logger.warning(f"⚠️  Could not initialize cost tracking: {e}")
                self.enable_cost_tracking = False
        
        if agent_type:
            self._apply_agent_model_mapping(agent_type)
        
        self._initialize_providers(api_key, free_llm_url, force_provider)
    
    def _initialize_providers(self, api_key: Optional[str], free_llm_url: Optional[str] = None, force_provider: Optional[LLMProvider] = None):
        """Try to initialize LLM providers in fallback order"""
        
        providers_to_try = [
            (LLMProvider.GROQ, self._init_groq),
            (LLMProvider.FREE_LLM_API, self._init_freellmapi),
            # Add other providers here in order of preference
        ]

        if force_provider:
            logger.info(f"Forcing provider: {force_provider.value}")
            provider_map = {p[0]: p[1] for p in providers_to_try}
            if force_provider in provider_map:
                if provider_map[force_provider](api_key, free_llm_url):
                    return # Successfully initialized forced provider
            else:
                logger.error(f"Forced provider {force_provider.value} is not supported.")
        
        for provider, init_func in providers_to_try:
            if init_func(api_key, free_llm_url):
                return # Stop at the first successfully initialized provider

        self._enable_simulation('All providers unavailable')

    def _init_groq(self, api_key: Optional[str], free_llm_url: Optional[str]) -> bool:
        if not AsyncGroq:
            logger.debug('GROQ package not found, skipping Groq initialization.')
            return False
        try:
            key = api_key or os.getenv('GROQ_API_KEY')
            if key:
                self.client = AsyncGroq(api_key=key, timeout=120.0, max_retries=2)
                self.active_provider = LLMProvider.GROQ
                if self.model is None or self.model == 'auto':
                    self.model = self._resolve_active_model(LLMProvider.GROQ)
                elif not is_provider_compatible(self.model, 'groq'):
                    logger.warning(
                        f'⚠️ Modell {self.model} ist nicht Groq-kompatibel, '
                        f'werde für Groq aufgelöst.'
                    )
                    self.model = self._resolve_active_model(LLMProvider.GROQ)
                if not self.model:
                    logger.warning('⚠️ No Groq models available, falling back to simulation')
                    return False
                logger.info(f'✅ Unified LLM client using GROQ provider with model: {self.model}')
                return True
        except Exception as e:
            logger.debug(f'GROQ initialization failed: {e}')
        return False

    def _select_groq_model(self, key: str) -> str:
        """Select first available model from the fallback chain.
        Uses httpx directly to avoid sync Groq client compatibility issues."""
        _MODEL_CHAIN = [
            "qwen/qwen3.8-27b",
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
        ]
        try:
            import httpx
            resp = httpx.get(
                "https://api.groq.com/openai/v1/models",
                headers={"Authorization": f"Bearer {key}"},
                timeout=10,
            )
            resp.raise_for_status()
            available = [m["id"] for m in resp.json().get("data", [])]
            for model in _MODEL_CHAIN:
                if model in available:
                    logger.info(f'🎯 Selected Groq model from chain: {model}')
                    return model
            if available:
                logger.info(f'🎯 No chain model available, using first: {available[0]}')
                return available[0]
            logger.warning('⚠️ No Groq models returned by API')
            return ""
        except Exception as e:
            logger.warning(f'⚠️ Could not list Groq models ({e}), using chain default')
            return _MODEL_CHAIN[0]

    def _init_freellmapi(self, api_key: Optional[str], free_llm_url: Optional[str]) -> bool:
        try:
            url = free_llm_url or os.getenv('FREE_LLM_API_URL', 'http://localhost:11434/v1')
            key = api_key or os.getenv('FREE_LLM_API_KEY')
            if key:
                self.free_llm_url = url
                self.free_llm_key = key
                self.client = 'freellmapi_aiohttp'  # Marker for aiohttp-based client
                self.active_provider = LLMProvider.FREE_LLM_API
                if self.model is None:
                    self.model = 'auto'  # FREE_LLM_API default
                elif is_provider_compatible(self.model, 'groq') and not is_provider_compatible(self.model, 'free_llm_api'):
                    logger.warning(
                        f'⚠️ Modell {self.model} ist Groq-nativ, '
                        f'werde für FreeLLM aufgelöst.'
                    )
                    self.model = self._resolve_active_model(LLMProvider.FREE_LLM_API)
                elif self.model != 'auto':
                    # Modell gegen FreeLLM-Katalog prüfen (falls erreichbar)
                    catalog = self._load_free_llm_catalog()
                    if catalog is not None:
                        catalog_ids = {
                            m.get('modelId') or m.get('id') for m in catalog
                        }
                        if self.model not in catalog_ids:
                            logger.warning(
                                f'⚠️ Modell {self.model} nicht im FreeLLM-Katalog, '
                                f'falle auf "auto" zurück.'
                            )
                            self.model = 'auto'
                logger.info(f'✅ Unified LLM client using FREE_LLM_API provider on URL: {url}')
                return True
        except Exception as e:
            logger.debug(f'FreeLLMAPI initialization failed: {e}')
        return False

    def _enable_simulation(self, reason: str):
        """Enable simulation mode"""
        self.simulation_mode = True
        self.active_provider = LLMProvider.SIMULATION
        self.client = None
        logger.warning(f'⚠️ Unified LLM client falling back to SIMULATION mode. Reason: {reason}')

    def _load_free_llm_catalog(self) -> Optional[List[Dict[str, Any]]]:
        """
        Lädt die FreeLLM-/OpenRouter-Modellliste einmalig (TTL 10 Min) und
        gecachet. Liefert None bei Fehler oder wenn kein API-Key konfiguriert
        ist. Wird nur zur Katalog-Prüfung verwendet, keine Geheimnisse im Log.
        """
        now = time.time()
        if (
            self._free_llm_catalog is not None
            and self._free_llm_catalog_ts > 0
            and now - self._free_llm_catalog_ts < 600
        ):
            return self._free_llm_catalog

        try:
            import httpx

            url = os.getenv('FREE_LLM_API_URL', 'http://localhost:11434/v1').rstrip('/')
            key = os.getenv('FREE_LLM_API_KEY')
            if not key:
                self._free_llm_catalog = None
                self._free_llm_catalog_ts = now
                return None

            resp = httpx.get(
                f'{url}/models',
                headers={'Authorization': f'Bearer {key}'},
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                self._free_llm_catalog = data.get('data', [])
                self._free_llm_catalog_ts = now
                return self._free_llm_catalog
        except Exception as e:
            logger.debug(f'Could not load FreeLLM catalog: {e}')

        self._free_llm_catalog = None
        self._free_llm_catalog_ts = now
        return None

    def _resolve_active_model(self, provider: LLMProvider) -> str:
        """
        Löst die beste Modell-ID für den angegebenen Provider auf.

        Berücksichtigt agent_primary_model, agent_fallback_models und ein
        explizit übergebenes self.model. Bei FreeLLM werden nur Modelle
        berücksichtigt, die im Katalog vorhanden sind.
        """
        catalog_ids: Optional[Set[str]] = None
        if provider == LLMProvider.FREE_LLM_API:
            catalog = self._load_free_llm_catalog()
            if catalog is not None:
                catalog_ids = {
                    m.get('modelId') or m.get('id') for m in catalog
                }

        model_id, _source = resolve_model_for_provider(
            agent_primary=self.agent_primary_model,
            agent_fallbacks=self.agent_fallback_models,
            provider=provider.value,
            catalog_ids=catalog_ids,
            explicit_model=self.model if self.model and self.model != 'auto' else None,
        )
        return model_id

    def _load_agent_model_mapping(self) -> Dict:
        """Load agent model mapping from config file"""
        try:
            config_path = Path(__file__).parent.parent.parent / "config" / "agent_model_mapping.json"
            if config_path.exists():
                with open(config_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.debug(f'Could not load agent model mapping: {e}')
        return {}
    
    def _apply_agent_model_mapping(self, agent_type: str):
        """Apply agent-specific model configuration.

        Speichert primary_model / fallback_models / task_types in separaten
        Attributen, überschreibt aber NICHT self.model. Die endgültige
        Modellwahl erfolgt erst nach der Provider-Entscheidung über
        _resolve_active_model(), sodass niemals ein FreeLLM/OpenRouter-Name
        an Groq oder ein nicht-katalogiertes Modell an FreeLLM gesendet wird.
        """
        mapping = self._load_agent_model_mapping()
        agent_config = mapping.get('agent_model_mapping', {}).get(agent_type)
        
        if agent_config:
            self.agent_primary_model = agent_config.get('primary_model', self.model)
            self.agent_fallback_models = agent_config.get('fallback_models', [])
            self.agent_task_types = agent_config.get('task_types', [])
            self.agent_provider_preference = agent_config.get('provider', 'auto')
            logger.info(
                f'🎯 Applied agent mapping for {agent_type}: '
                f'primary={self.agent_primary_model}, fallbacks={self.agent_fallback_models}'
            )
        else:
            self.agent_primary_model = None
            self.agent_fallback_models = []
            self.agent_task_types = []
            self.agent_provider_preference = 'auto'
            logger.debug(f'No specific model mapping found for agent: {agent_type}')

    def is_available(self) -> bool:
        """
        Checks if the LLM client is configured and ready to make requests.
        Returns True if an active provider is set (or in simulation mode), False otherwise.
        """
        if self.simulation_mode:
            return True # Always available in simulation mode
        return self.active_provider is not None and self.client is not None
    
    async def get_text_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """Get text response from LLM. Now fully async."""
        if self.simulation_mode:
            return self._simulation_json_response(system_prompt, user_prompt)
        
        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt}
        ]

        try:
            if self.active_provider == LLMProvider.GROQ:
                result = await self._get_groq_response(messages)
                if result["success"]:
                    return result
                if self._has_configured_fallback():
                    fallback_result = await self._get_free_llm_response(messages)
                    if not fallback_result["success"]:
                        fallback_result["retry_count"] = self.last_retry_count
                        fallback_result["error_type"] = self.last_error_type
                    return fallback_result
                return result

            if self.active_provider == LLMProvider.FREE_LLM_API:
                return await self._get_free_llm_response(messages)

        except Exception as e:
            logger.error(f'{self.active_provider.value} error: {e}')
            self._enable_simulation(f'{self.active_provider.value} failed: {e}')
            result = self._simulation_json_response(system_prompt, user_prompt)
            result.update(
                error=str(e),
                error_type=self.last_error_type,
                retry_count=self.last_retry_count,
            )
            return result
        
        # This line should only be reached if no provider was active from the start
        return self._simulation_json_response(system_prompt, user_prompt)

    def _has_configured_fallback(self) -> bool:
        """Check whether a real FreeLLMAPI fallback is configured."""
        return bool(os.getenv("FREE_LLM_API_KEY"))

    async def _get_groq_response(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Call Groq with bounded retry for rate-limit responses."""
        last_error = None
        self.last_retry_count = 0
        self.last_error_type = None

        for attempt in range(self.retry_attempts + 1):
            try:
                chat_completion = await self.client.chat.completions.create(
                    messages=messages,
                    model=self.model,
                )
                return {
                    "success": True,
                    "content": chat_completion.choices[0].message.content,
                    "provider": self.active_provider.value,
                    "model_used": self.model,
                    "model_source": (
                        "mapping-primary"
                        if self.model == getattr(self, 'agent_primary_model', None)
                        else "resolved"
                    ),
                    "retry_count": self.last_retry_count,
                }
            except Exception as error:
                last_error = error
                error_text = str(error).lower()
                if "429" in error_text or "rate limit" in error_text:
                    self.last_error_type = "rate_limit"
                    if attempt < self.retry_attempts:
                        self.last_retry_count += 1
                        delay = self.retry_delay_seconds * (2 ** attempt)
                        jitter = random.uniform(0.0, self.retry_delay_seconds)
                        await asyncio.sleep(delay + jitter)
                        continue
                else:
                    self.last_error_type = "network"
                    break

        # Bei Fehler: erst Groq-taugliche agent_fallback_models versuchen,
        # dann FreeLLM (wird in get_text_response behandelt).
        groq_fallbacks = [
            m
            for m in (getattr(self, 'agent_fallback_models', []) or [])
            if infer_provider(m) == 'groq' and m != self.model
        ]
        for fallback_model in groq_fallbacks:
            try:
                chat_completion = await self.client.chat.completions.create(
                    messages=messages,
                    model=fallback_model,
                )
                self.model = fallback_model
                return {
                    "success": True,
                    "content": chat_completion.choices[0].message.content,
                    "provider": self.active_provider.value,
                    "model_used": fallback_model,
                    "model_source": "mapping-fallback",
                    "retry_count": self.last_retry_count,
                }
            except Exception:
                continue

        logger.error(
            "Groq request failed after %s retries: %s",
            self.last_retry_count,
            last_error,
        )
        return {
            "success": False,
            "content": None,
            "provider": "simulation",
            "error": str(last_error),
            "error_type": self.last_error_type,
            "retry_count": self.last_retry_count,
        }

    async def _get_free_llm_response(
        self,
        messages: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """Call a configured FreeLLMAPI fallback."""
        key = os.getenv("FREE_LLM_API_KEY")
        url = os.getenv("FREE_LLM_API_URL", "http://localhost:11434/v1")
        if not key:
            return {
                "success": False,
                "content": None,
                "provider": "simulation",
                "error": "No FreeLLMAPI fallback configured",
            }

        # Richtiges Modell für FreeLLM auflösen (kataloggeprüft oder 'auto').
        model_to_use = self._resolve_active_model(LLMProvider.FREE_LLM_API)
        self.model = model_to_use

        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }

        async def _post(model_value: str) -> Dict[str, Any]:
            payload = {
                "model": model_value,
                "messages": messages,
                "max_tokens": 2000,
                "temperature": 0.7,
            }
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=30,
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        return {
                            "success": False,
                            "content": None,
                            "provider": "simulation",
                            "error": f"FreeLLMAPI failed: {response.status} - {error_text}",
                            "status": response.status,
                        }
                    result = await response.json()
                    content = result["choices"][0]["message"]["content"]
                    try:
                        content = json.loads(content)
                    except (json.JSONDecodeError, TypeError):
                        pass
                    return {
                        "success": True,
                        "content": content,
                        "provider": "free_llm_api",
                        "usage": result.get("usage", {}),
                        "model_used": model_value,
                        "model_source": (
                            "mapping-primary"
                            if model_value == getattr(self, 'agent_primary_model', None)
                            and model_value != 'auto'
                            else ("mapping-fallback"
                                  if model_value in (getattr(self, 'agent_fallback_models', []) or [])
                                  else "provider-default-auto")
                        ),
                    }

        result = await _post(model_to_use)

        # Bei 400 model_not_found einmalig mit 'auto' wiederholen (defensiv).
        if (
            not result["success"]
            and result.get("status") == 400
            and "model_not_found" in result.get("error", "")
            and model_to_use != "auto"
        ):
            result = await _post("auto")

        return result
    
    def _simulation_response(self, user_prompt: str) -> Dict[str, Any]:
        """Generate simulation mode response"""
        logger.debug(f'🎭 [SIMULATION] Generating response for: {user_prompt[:50]}...')
        return {
            'success': True,
            'content': f'[SIMULATION] Response to: {user_prompt}',
            'provider': 'simulation',
            'simulated': True
        }
    
    def _simulation_json_response(self, system_prompt: str = None, user_prompt: str = None) -> Dict[str, Any]:
        """Generate simulation mode JSON response"""
        logger.debug('🎭 [SIMULATION] Generating JSON response')
        mock_json = {
            "architecture_decisions": ["Simulated Decision 1", "Simulated Decision 2"],
            "technical_specifications": {"simulated_key": "simulated_value"},
            "plan": [{"file_path": "simulated.py", "instruction": "Simulated instruction"}],
        }
        return {
            'success': True,
            'content': mock_json,
            'provider': 'simulation',
            'simulated': True
        }
    
    def get_json_response(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        Synchronous wrapper for get_text_response.
        This method exists for compatibility with code that expects synchronous calls.
        Added to fix AttributeError: 'UnifiedLLMClient' object has no attribute 'get_json_response'
        """
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If loop is already running, we need to run in a separate thread
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(
                        asyncio.run, 
                        self.get_text_response(system_prompt, user_prompt)
                    )
                    return future.result()
            else:
                # If no loop is running, just run the async function
                return asyncio.run(self.get_text_response(system_prompt, user_prompt))
        except Exception as e:
            logger.error(f'Error in get_json_response: {e}')
            return {
                'success': False,
                'content': None,
                'error': str(e),
                'provider': self.active_provider.value if self.active_provider else 'none'
            }

# Convenience function for easy usage
def get_llm_client(model: str = None, api_key: str = None, 
                   simulation_mode: bool = False, agent_type: str = None,
                   enable_cost_tracking: bool = True, free_llm_url: Optional[str] = None) -> UnifiedLLMClient:
    """Get a unified LLM client with automatic provider selection"""
    return UnifiedLLMClient(model=model, api_key=api_key, simulation_mode=simulation_mode, 
                          agent_type=agent_type, enable_cost_tracking=enable_cost_tracking, free_llm_url=free_llm_url)