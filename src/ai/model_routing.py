"""
Provider-bewusste Modellauflösung für das LLM-Routing.

Stellt reine, netzwerkunabhängige Funktionen bereit, die entscheiden,
welche Modell-ID für welchen LLM-Provider verwendet werden soll. Damit
vermieden wird, dass FreeLLM/OpenRouter-Modellnamen an Groq gesendet
werden (HTTP 404) oder Groq-native Modelle an FreeLLM (HTTP 400
model_not_found).

Keine Secrets, keine API-Aufrufe, keine Seiteneffekte.
"""

from __future__ import annotations

from typing import Optional

# Explizite Präfixe -> Provider. Die Reihenfolge ist relevant (längster Match gewinnt).
_PREFIX_TO_PROVIDER = (
    ("openrouter/", "openrouter"),
    ("groq/", "groq"),
    ("mistral/", "mistral"),
    ("nvidia/", "nvidia"),
    ("deepseek/", "deepseek"),
    ("ollama/", "ollama"),
    ("google/", "google"),
    ("cerebras/", "cerebras"),
    ("github/", "github"),
    ("zhipu/", "zhipu"),
    ("huggingface/", "huggingface"),
    ("pollinations/", "pollinations"),
    ("aihorde/", "aihorde"),
    ("kilo/", "kilo"),
    # z-ai, liquid, moonshotai kommen in der Praxis über OpenRouter (Free-Tier).
    ("z-ai/", "openrouter"),
    ("liquid/", "openrouter"),
    ("moonshotai/", "openrouter"),
)

# Modelle ohne Präfix, die bekanntermaßen direkt auf Groq laufen.
_GROQ_DIRECT_NAMES = {
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "llama-4-scout-17b-16e-instruct",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3-32b",
}

# Modelle ohne Präfix, die bekanntermaßen direkt auf Mistral laufen.
_MISTRAL_DIRECT_NAMES = {
    "mistral-large-latest",
    "mistral-medium-latest",
    "codestral-latest",
    "magistral-medium-latest",
}

# Modelle ohne Präfix, die bekanntermaßen direkt auf NVIDIA NIM laufen.
_NVIDIA_DIRECT_NAMES = {
    "meta/llama-3.1-70b-instruct",
    "nvidia/nemotron-3-super-120b-a12b",
    "nvidia/nemotron-3-nano-30b-a3b",
    "llama-4-maverick-17b-128e-instruct",
    "gpt-oss-120b",
}


def infer_provider(model_id: Optional[str]) -> str:
    """
    Leitet den wahrscheinlichsten Provider für eine Modell-ID ab.

    Returns:
        Einer von: 'groq', 'openrouter', 'mistral', 'nvidia', 'deepseek',
        'ollama', 'google', 'cerebras', 'github', 'zhipu', 'huggingface',
        'pollinations', 'aihorde', 'kilo', 'auto', 'unknown'.

    Regeln:
      - None / 'auto' -> 'auto'
      - Suffix ':free' wird abgezogen; 'nvidia/*:free' landet bei OpenRouter
        (gemäss FreeLLM-Modellkatalog).
      - Explizite Präfixe ('groq/', 'openrouter/', ...) entscheiden direkt.
      - Bekannte präfixlose Namen werden zugeordnet.
      - Alles andere -> 'unknown'.
    """
    if not model_id or model_id == "auto":
        return "auto"

    m = model_id
    is_free = m.endswith(":free")
    if is_free:
        m = m[: -len(":free")]

    # qwen/*:free ist auf OpenRouter (Free-Tier), qwen/* ohne :free auf Groq.
    if m.startswith("qwen/"):
        return "openrouter" if is_free else "groq"

    for prefix, provider in _PREFIX_TO_PROVIDER:
        if m.startswith(prefix):
            # nvidia/*:free wird über OpenRouter proxiert (FreeLLM-Katalog).
            if prefix == "nvidia/" and is_free:
                return "openrouter"
            return provider

    if m in _GROQ_DIRECT_NAMES or m.startswith("openai/gpt-oss"):
        return "groq"
    if m in _MISTRAL_DIRECT_NAMES:
        return "mistral"
    if m in _NVIDIA_DIRECT_NAMES or m.startswith("meta/"):
        return "nvidia"

    return "unknown"


def is_provider_compatible(model_id: Optional[str], provider: str) -> bool:
    """Prüft, ob eine Modell-ID für den angegebenen Provider geeignet ist."""
    if not model_id or model_id == "auto":
        return True
    inferred = infer_provider(model_id)
    if inferred == "unknown":
        return True  # Unbekannte Modelle dürfen über den Proxy versucht werden
    if provider == "groq":
        return inferred in ("groq", "unknown")
    if provider == "free_llm_api":
        return inferred != "groq"  # Groq-native Modelle haben eigenen Client
    return inferred == provider or inferred == "unknown"


def filter_models_for_provider(models, provider: str):
    """Filtert eine Liste von Modell-IDs auf Provider-Kompatibilität, Reihenfolge erhalten."""
    return [m for m in models if is_provider_compatible(m, provider)]


def resolve_model_for_provider(
    agent_primary: Optional[str],
    agent_fallbacks: Optional[list[str]],
    provider: str,
    catalog_ids: Optional[set[str]] = None,
    explicit_model: Optional[str] = None,
) -> tuple[str, str]:
    """
    Löst die beste Modell-ID für den aktiven Provider auf.

    Args:
        agent_primary:  primary_model aus agent_model_mapping.json
        agent_fallbacks: fallback_models aus agent_model_mapping.json
        provider:       'groq' oder 'free_llm_api'
        catalog_ids:    Bei FreeLLM: Set der im Katalog vorhandenen modelId-Werte
        explicit_model: Explizit über Konstruktor übergebenes Modell (Vorrang vor Mapping)

    Returns:
        (model_id, source) wobei source in {
            'explicit', 'mapping-primary', 'mapping-fallback', 'provider-default'
        } ist.
    """
    # Kandidatenliste in Prioritätsreihenfolge aufbauen
    candidates: list[str] = []
    seen: set[str] = set()

    def _add(model: Optional[str], source: str) -> None:
        if model and model != "auto" and model not in seen:
            candidates.append(model)
            seen.add(model)

    if explicit_model:
        _add(explicit_model, "explicit")
    if agent_primary:
        _add(agent_primary, "mapping-primary")
    if agent_fallbacks:
        for fb in agent_fallbacks:
            _add(fb, "mapping-fallback")

    # Auf Provider-Kompatibilität filtern
    compatible = [m for m in candidates if is_provider_compatible(m, provider)]

    # Bei FreeLLM zusätzlich: nur Modelle, die im Katalog vorhanden sind.
    # Leere Katalog-Trefferliste bedeutet: kein passendes Modell → 'auto'.
    if provider == "free_llm_api" and catalog_ids is not None:
        compatible = [m for m in compatible if m in catalog_ids]

    if compatible:
        # Quelle des ersten Treffers bestimmen
        first = compatible[0]
        for m, s in [
            (explicit_model, "explicit"),
            (agent_primary, "mapping-primary"),
        ]:
            if m == first:
                return first, s
        return first, "mapping-fallback"

    # Provider-Default
    if provider == "groq":
        return "llama-3.3-70b-versatile", "provider-default"
    return "auto", "provider-default"
