"""Ehrliche Verbindungszustaende fuer lokale Dienste und API-Integrationen.

Nie werden Secret-Werte zurueckgegeben – nur der Name der erwarteten
Umgebungsvariable und ob sie gesetzt ist. Ein Dienst gilt nur dann als
``live``, wenn eine echte Probe erfolgreich war.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence


@dataclass(frozen=True)
class ConnectionSpec:
    id: str
    label: str
    kind: str  # "local_service" | "api"
    env_keys: Sequence[str] = ()
    probe_url: Optional[str] = None
    setup_hint: str = ""


CONNECTIONS: List[ConnectionSpec] = [
    ConnectionSpec(
        id="freellm",
        label="FreeLLM-Proxy",
        kind="local_service",
        env_keys=("FREE_LLM_API_KEY",),
        probe_url="http://127.0.0.1:3001/api/ping",
        setup_hint="FreeLLMAPI auf Port 3001 starten und FREE_LLM_API_KEY in .env setzen.",
    ),
    ConnectionSpec(
        id="master_sommelier",
        label="Master Sommelier API",
        kind="local_service",
        probe_url="http://127.0.0.1:8000/health",
        setup_hint="FastAPI auf Port 8000 starten (src/api/master_sommelier_api.py).",
    ),
    ConnectionSpec(
        id="ultron_gateway",
        label="Ultron Gateway / Mentor-Portal",
        kind="local_service",
        probe_url="http://127.0.0.1:8010/health",
        setup_hint="cd operator_ultron && .venv/bin/python gateway.py",
    ),
    ConnectionSpec(
        id="supabase",
        label="Supabase (Backup-Spiegel)",
        kind="api",
        env_keys=("SUPABASE_URL", "SUPABASE_KEY"),
        setup_hint="SUPABASE_URL und SUPABASE_KEY in .env setzen; Sync bleibt explizit.",
    ),
    ConnectionSpec(
        id="telegram",
        label="Telegram-Bot",
        kind="api",
        env_keys=("TELEGRAM_BOT_TOKEN",),
        setup_hint="TELEGRAM_BOT_TOKEN in .env setzen.",
    ),
    ConnectionSpec(
        id="openrouter",
        label="OpenRouter",
        kind="api",
        env_keys=("OPENROUTER_API_KEY",),
        setup_hint="OPENROUTER_API_KEY in .env setzen.",
    ),
]


def _default_probe(url: str, timeout: float = 0.6) -> bool:
    try:
        import requests

        response = requests.get(url, timeout=timeout)
        return response.status_code == 200
    except Exception:
        return False


def check_connection(
    spec: ConnectionSpec,
    *,
    env: Optional[Dict[str, str]] = None,
    probe: Optional[Callable[[str], bool]] = None,
    timeout: float = 0.6,
) -> Dict[str, Any]:
    env_map = os.environ if env is None else env
    probe_fn = probe or (lambda url: _default_probe(url, timeout=timeout))
    keys = list(spec.env_keys)
    credentials_present = bool(keys) and all(bool(env_map.get(key)) for key in keys)

    reachable: Optional[bool] = None
    if spec.probe_url:
        try:
            reachable = bool(probe_fn(spec.probe_url))
        except Exception:
            reachable = False

    if spec.probe_url:
        if reachable:
            status = "live"
        elif credentials_present:
            status = "error"
        else:
            status = "offline"
    else:
        status = "key_saved" if credentials_present else "not_set_up"

    return {
        "id": spec.id,
        "label": spec.label,
        "kind": spec.kind,
        "status": status,
        "credential_present": credentials_present,
        "env_keys": keys,
        "probe_url": spec.probe_url,
        "setup_hint": spec.setup_hint,
    }


def check_all_connections(
    *,
    env: Optional[Dict[str, str]] = None,
    probe: Optional[Callable[[str], bool]] = None,
    specs: Optional[Iterable[ConnectionSpec]] = None,
    timeout: float = 0.6,
) -> List[Dict[str, Any]]:
    return [
        check_connection(spec, env=env, probe=probe, timeout=timeout)
        for spec in (specs if specs is not None else CONNECTIONS)
    ]


def connection_counts(connections: Iterable[Dict[str, Any]]) -> Dict[str, int]:
    counts = {"live": 0, "key_saved": 0, "error": 0, "not_set_up": 0, "offline": 0}
    for item in connections:
        status = str(item.get("status") or "not_set_up")
        counts[status] = counts.get(status, 0) + 1
    return counts
