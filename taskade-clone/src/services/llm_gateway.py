"""
LLM Gateway - reuses the parent project's UnifiedLLMClient.

Multi-provider fallback (Groq chain) instead of a single localhost dependency.
Import is file-based to avoid the src-package name clash between the parent
project and taskade-clone.
"""
import asyncio
import importlib.util
import logging
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)

_PARENT_ROOT = Path(__file__).resolve().parents[3]
_MODULE_NAME = "parent_unified_llm_client"
_client = None


def _load_module():
    if _MODULE_NAME in __import__("sys").modules:
        return __import__("sys").modules[_MODULE_NAME]
    path = _PARENT_ROOT / "src" / "ai" / "unified_llm_client.py"
    spec = importlib.util.spec_from_file_location(_MODULE_NAME, path)
    module = importlib.util.module_from_spec(spec)
    __import__("sys").modules[_MODULE_NAME] = module
    spec.loader.exec_module(module)
    return module


def get_unified_client():
    """Lazy singleton of the parent UnifiedLLMClient."""
    global _client
    if _client is None:
        try:
            from dotenv import load_dotenv
            load_dotenv(_PARENT_ROOT / ".env", override=False)
        except Exception as e:
            logger.debug("parent .env nicht ladbar: %s", e)
        module = _load_module()
        _client = module.UnifiedLLMClient()
    return _client


async def chat_completion(system_prompt: str, user_prompt: str) -> Dict[str, Any]:
    """Mirror of the old FreeLLMClient interface, backed by UnifiedLLMClient."""
    try:
        client = get_unified_client()
        result = await asyncio.wait_for(
            client.get_text_response(system_prompt=system_prompt, user_prompt=user_prompt),
            timeout=60,
        )
        usage = (result or {}).get("usage", {}) or {}
        tokens = usage.get("total_tokens", 0) or usage.get("completion_tokens", 0)
        provider = (result or {}).get("provider", "unified")
        model = getattr(client, "model", "auto")
        if (result or {}).get("success"):
            return {
                "success": True,
                "content": result.get("content", ""),
                "tokens_used": int(tokens or 0),
                "cost": 0.0,
                "provider": provider,
                "model": model,
            }
        return {
            "success": False,
            "error": (result or {}).get("error", "unified client failed"),
            "tokens_used": 0,
            "cost": 0.0,
            "provider": provider,
            "model": model,
        }
    except Exception as e:
        logger.warning("llm_gateway error: %s", e)
        return {"success": False, "error": str(e)[:200], "tokens_used": 0, "cost": 0.0,
                "provider": "unified", "model": "auto"}
