import asyncio
import logging
from datetime import datetime
from typing import Any, Awaitable, Callable, Dict, Optional

from .base_agent import BaseAgent


class SelfHealingAgent(BaseAgent):

    def __init__(self):
        super().__init__('self_healing_agent')
        self.recovery_actions = {'restart_service': self._restart_service, 'clear_cache': self._clear_cache, 'retry_request': self._retry_request, 'fallback_response': self._fallback_response}
        self.retry_attempts = 3
        self.retry_delay = 1
        self.logger = logging.getLogger(__name__)

    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming data and attempt to handle any issues"""
        try:
            if await self.detect_issues(data):
                action = data.get('suggested_action', 'fallback_response')
                result = await self.apply_fix(action, **data.get('parameters', {}))
                return {'status': 'processed', 'action_taken': action, 'success': result is not None, 'result': result}
            return {'status': 'no_issues_detected'}
        except Exception as e:
            self.logger.error(f'Error in process: {str(e)}')
            return {'status': 'error', 'message': str(e)}

    async def detect_issues(self, log_entry: Dict[str, Any]) -> bool:
        """Detect potential issues from logs"""
        if log_entry.get('status_code') == 500:
            return True
        if 'error' in log_entry:
            return True
        return False

    async def apply_fix(self, action: str, **kwargs) -> bool:
        """Apply a fix based on the action"""
        handler = self.recovery_actions.get(action)
        if not handler:
            self.logger.warning(f'No handler for action: {action}')
            return False
        try:
            result = await handler(**kwargs)
            self.logger.info(f"Applied fix '{action}' successfully")
            return result
        except Exception as e:
            self.logger.error(f"Failed to apply fix '{action}': {str(e)}")
            return False

    async def _restart_service(self, service_name: str) -> bool:
        """Restart a service"""
        self.logger.info(f'Restarting service: {service_name}')
        await asyncio.sleep(1)
        return True

    async def _clear_cache(self, cache_key: str=None) -> bool:
        """Clear cache"""
        self.logger.info(f'Clearing cache: {cache_key or 'all'}')
        return True

    async def _retry_request(self, request_func: Callable[..., Awaitable[Any]], *args, **kwargs) -> Any:
        """Retry a failed request with exponential backoff"""
        last_error = None
        for attempt in range(self.retry_attempts):
            try:
                return await request_func(*args, **kwargs)
            except Exception as e:
                last_error = e
                self.logger.warning(f'Attempt {attempt + 1} failed: {str(e)}')
                if attempt < self.retry_attempts - 1:
                    await asyncio.sleep(self.retry_delay * 2 ** attempt)
        raise last_error or Exception('Retry attempts exhausted')

    async def _fallback_response(self, response_data: Dict) -> Dict:
        """Return a fallback response"""
        return {**response_data, 'from_cache': True, 'timestamp': datetime.utcnow().isoformat()}
