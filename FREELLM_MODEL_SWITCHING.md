# Modell-Wechsel Guide für Mastersommelier

## Übersicht

FreeLLM ermöglicht es, zwischen verschiedenen LLM-Modellen zu wechseln, je nach Anwendungsfall und Anforderungen. Jedes Modell hat unterschiedliche Stärken und Schwächen.

## Schnell-Wechsel Methoden

### Methode 1: Auto-Modus (Empfohlen)

Der einfachste Weg - FreeLLM wählt automatisch das beste Modell basierend auf der Routing-Strategy.

```python
# In hotel/services/llm_client.py oder Agent-Code
response = llm_client.chat(messages, model="auto")
```

### Methode 2: Spezifisches Modell wählen

Wenn du ein bestimmtes Modell verwenden möchtest:

```python
# Schnellste Antwort
response = llm_client.chat(messages, model="groq/llama-3.3-70b-versatile")

# Beste Qualität
response = llm_client.chat(messages, model="openrouter/qwen/qwen3-next-80b-a3b-instruct:free")

# Großer Kontext
response = llm_client.chat(messages, model="openrouter/nvidia/nemotron-3-super-120b-a12b:free")
```

### Methode 3: Routing-Strategy ändern

Ändere die globale Strategie für alle Anfragen:

```bash
# Schnelligkeit priorisieren
sqlite3 freellmapi/server/data/freeapi.db "UPDATE settings SET value = 'fastest' WHERE key = 'routing_strategy'"

# Qualität priorisieren
sqlite3 freellmapi/server/data/freeapi.db "UPDATE settings SET value = 'smartest' WHERE key = 'routing_strategy'"

# Ausgewogen (Standard)
sqlite3 freellmapi/server/data/freeapi.db "UPDATE settings SET value = 'balanced' WHERE key = 'routing_strategy'"
```

## Modell-Kategorien und Empfehlungen

### 1. Geschwindigkeit (für schnelle Antworten)

**Beste Wahl:** Groq Modelle

```python
# Llama 3.3 70B - sehr schnell, gute Qualität
model = "groq/llama-3.3-70b-versatile"

# Llama 4 Scout - schnell, mit Vision
model = "groq/meta-llama/llama-4-scout-17b-16e-instruct"

# GPT-OSS 120B - sehr schnell, große Kapazität
model = "groq/openai/gpt-oss-120b"
```

**Verwendungszweck:**
- Echtzeit-Chat
- Schnelle Agent-Antworten
- Interaktive Anwendungen
- Wenn Latenz kritisch ist

### 2. Qualität (für komplexe Aufgaben)

**Beste Wahl:** Qwen3-Next 80B oder GPT-OSS 120B

```python
# Qwen3-Next 80B - hohe Intelligenz
model = "openrouter/qwen/qwen3-next-80b-a3b-instruct:free"

# GPT-OSS 120B - sehr gute Qualität
model = "openrouter/openai/gpt-oss-120b:free"

# DeepSeek V4 Flash - gute Qualität, schnell
model = "openrouter/deepseek-ai/deepseek-v4-flash"  # mit DeepSeek Key
```

**Verwendungszweck:**
- Komplexe Reasoning-Aufgaben
- Code-Generierung
- Analyse und Zusammenfassung
- Wenn Qualität wichtiger als Geschwindigkeit

### 3. Großer Kontext (für lange Dokumente)

**Beste Wahl:** Nemotron 3 Super 120B oder Qwen3 Coder

```python
# Nemotron 3 Super 120B - 1M Kontext
model = "openrouter/nvidia/nemotron-3-super-120b-a12b:free"

# Qwen3 Coder - 1M Kontext
model = "openrouter/qwen/qwen3-coder:free"

# Gemini 3.5 Flash - 1M Kontext (benötigt Gemini Key)
model = "google/gemini-3.5-flash"
```

**Verwendungszweck:**
- Lange Dokumente analysieren
- Code-Bases verstehen
- Große Prompt-Kontexte
- Wenn viel Text verarbeitet werden muss

### 4. Vision/Multimodal (für Bilder)

**Beste Wahl:** Llama 4 Scout oder GPT-4o

```python
# Llama 4 Scout - Vision, schnell
model = "groq/meta-llama/llama-4-scout-17b-16e-instruct"

# GPT-4o - Vision, hohe Qualität (benötigt GitHub Key)
model = "github/gpt-4o"

# Nemotron Nano 12B VL - Vision, kostenlos
model = "openrouter/nvidia/nemotron-nano-12b-v2-vl:free"
```

**Verwendungszweck:**
- Bild-Analyse
- Screenshots interpretieren
- Multimodale Aufgaben
- Wenn Bilder verarbeitet werden müssen

### 5. Code-Spezialisiert

**Beste Wahl:** Qwen3 Coder oder Codestral

```python
# Qwen3 Coder - Code-Spezialist
model = "openrouter/qwen/qwen3-coder:free"

# Codestral - Code-Optimierung (benötigt Mistral Key)
model = "mistral/codestral-latest"

# Compound - Code-Generierung
model = "groq/groq/compound"
```

**Verwendungszweck:**
- Code-Generierung
- Code-Review
- Refactoring
- Debugging-Hilfe

## Integration in Mastersommelier Agents

### Agent-spezifische Modell-Auswahl

Du kannst jedem Agenten ein anderes Modell zuweisen:

```python
# In hotel/agents/orchestrator.py

class AgentOrchestrator:
    def __init__(self):
        self.llm_client = LLMClient()
        
        # Standard-Modell für alle Agents
        self.default_model = "auto"
        
        # Agent-spezifische Modelle
        self.agent_models = {
            "miss_lou": "groq/llama-3.3-70b-versatile",  # Schnell, freundlich
            "daedalus": "openrouter/qwen/qwen3-next-80b-a3b-instruct:free",  # Intelligent
            "echo": "groq/llama-3.1-8b-instant",  # Sehr schnell
        }
    
    def _execute_agent(self, agent_type, intent_data):
        # Agent-spezifisches Modell wählen
        model = self.agent_models.get(agent_type, self.default_model)
        
        # LLM-Aufruf mit spezifischem Modell
        response = self.llm_client.chat(messages, model=model)
        return response
```

### Kontext-abhängige Modell-Auswahl

Basierend auf der Komplexität des Intents:

```python
def _select_model_by_intent(self, intent_data):
    intent = intent_data.get("intent", "")
    complexity = len(intent.split())
    
    # Einfache Anfragen - schnelles Modell
    if complexity < 10:
        return "groq/llama-3.1-8b-instant"
    
    # Mittlere Komplexität - ausgewogenes Modell
    elif complexity < 30:
        return "groq/llama-3.3-70b-versatile"
    
    # Komplexe Anfragen - intelligentes Modell
    else:
        return "openrouter/qwen/qwen3-next-80b-a3b-instruct:free"
```

### Load-Balancing zwischen Modellen

Für hohe Verfügbarkeit:

```python
import random

class ModelLoadBalancer:
    def __init__(self):
        self.fast_models = [
            "groq/llama-3.3-70b-versatile",
            "groq/openai/gpt-oss-120b",
            "groq/meta-llama/llama-4-scout-17b-16e-instruct",
        ]
        self.quality_models = [
            "openrouter/qwen/qwen3-next-80b-a3b-instruct:free",
            "openrouter/openai/gpt-oss-120b:free",
        ]
    
    def get_fast_model(self):
        return random.choice(self.fast_models)
    
    def get_quality_model(self):
        return random.choice(self.quality_models)
```

## Dynamische Modell-Auswahl

### Basierend auf Tageszeit

```python
from datetime import datetime

def get_time_based_model():
    hour = datetime.now().hour
    
    # Tagsüber - schnell für schnelle Antworten
    if 9 <= hour < 18:
        return "groq/llama-3.3-70b-versatile"
    
    # Abends/Nachts - Qualität für tiefere Analysen
    else:
        return "openrouter/qwen/qwen3-next-80b-a3b-instruct:free"
```

### Basierend auf User-Typ

```python
def get_model_by_user_type(user_type):
    if user_type == "premium":
        return "openrouter/qwen/qwen3-next-80b-a3b-instruct:free"
    elif user_type == "developer":
        return "openrouter/qwen/qwen3-coder:free"
    else:
        return "groq/llama-3.3-70b-versatile"
```

### Basierend auf Anfrage-Typ

```python
def get_model_by_request_type(request_type):
    models = {
        "chat": "groq/llama-3.3-70b-versatile",
        "code": "openrouter/qwen/qwen3-coder:free",
        "analysis": "openrouter/qwen/qwen3-next-80b-a3b-instruct:free",
        "vision": "groq/meta-llama/llama-4-scout-17b-16e-instruct",
    }
    return models.get(request_type, "auto")
```

## Monitoring und Analytics

### Modell-Performance tracken

```python
class ModelPerformanceTracker:
    def __init__(self):
        self.metrics = {}
    
    def track_request(self, model, latency, success):
        if model not in self.metrics:
            self.metrics[model] = {
                "total_requests": 0,
                "successful_requests": 0,
                "total_latency": 0,
            }
        
        self.metrics[model]["total_requests"] += 1
        if success:
            self.metrics[model]["successful_requests"] += 1
        self.metrics[model]["total_latency"] += latency
    
    def get_best_model(self):
        best_model = None
        best_score = 0
        
        for model, data in self.metrics.items():
            if data["total_requests"] == 0:
                continue
            
            success_rate = data["successful_requests"] / data["total_requests"]
            avg_latency = data["total_latency"] / data["total_requests"]
            
            # Score: Erfolg * (1 / Latenz)
            score = success_rate * (1000 / avg_latency)
            
            if score > best_score:
                best_score = score
                best_model = model
        
        return best_model
```

## Fehlerbehandlung und Fallback

### Fallback-Kette implementieren

```python
class ModelWithFallback:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.fallback_chain = [
            "groq/llama-3.3-70b-versatile",
            "openrouter/qwen/qwen3-next-80b-a3b-instruct:free",
            "openrouter/openai/gpt-oss-120b:free",
            "pollinations/openai-fast",
        ]
    
    def chat_with_fallback(self, messages, max_tokens=500):
        for model in self.fallback_chain:
            try:
                response = self.llm_client.chat(messages, model=model, max_tokens=max_tokens)
                return response
            except Exception as e:
                print(f"Model {model} failed: {e}, trying next...")
                continue
        
        raise Exception("All models in fallback chain failed")
```

## Best Practices

### 1. Auto-Modus als Standard
Verwende `model="auto"` für die meisten Anwendungen. FreeLLM wählt dann automatisch das beste Modell.

### 2. Spezifische Modelle für kritische Pfade
Für wichtige Funktionen (z.B. Code-Generierung) verwende spezifische Modelle mit bekannter Qualität.

### 3. Monitoring implementieren
Tracke welche Modelle wie oft verwendet werden und wie sie performen.

### 4. Fallback-Strategie haben
Immer eine Fallback-Kette implementieren für den Fall, dass ein Modell ausfällt.

### 5. Kosten beachten
Einige Modelle haben Limits (z.B. Kilo: 200 req/hr). Berücksichtige dies bei der Auswahl.

## Beispiel: Vollständige Integration

```python
# hotel/agents/smart_orchestrator.py

from services.llm_client import LLMClient

class SmartOrchestrator:
    def __init__(self):
        self.llm_client = LLMClient()
        
        # Modell-Strategie
        self.model_strategy = {
            "fast": "groq/llama-3.3-70b-versatile",
            "quality": "openrouter/qwen/qwen3-next-80b-a3b-instruct:free",
            "code": "openrouter/qwen/qwen3-coder:free",
            "vision": "groq/meta-llama/llama-4-scout-17b-16e-instruct",
        }
        
        # Fallback-Kette
        self.fallback_chain = [
            self.model_strategy["fast"],
            self.model_strategy["quality"],
            "pollinations/openai-fast",
        ]
    
    def process_intent(self, intent_data, strategy="auto"):
        """
        Verarbeitet einen Intent mit der angegebenen Strategie.
        
        Args:
            intent_data: Dict mit Intent-Daten
            strategy: 'auto', 'fast', 'quality', 'code', 'vision'
        """
        # Modell wählen
        if strategy == "auto":
            model = "auto"
        else:
            model = self.model_strategy.get(strategy, "auto")
        
        # Kontext aufbauen
        messages = self._build_messages(intent_data)
        
        # Mit Fallback versuchen
        for current_model in ([model] if model != "auto" else self.fallback_chain):
            try:
                response = self.llm_client.chat(messages, model=current_model)
                return {
                    "response": response,
                    "model_used": current_model,
                    "strategy": strategy,
                }
            except Exception as e:
                print(f"Model {current_model} failed: {e}")
                continue
        
        # Wenn alles fehlschlägt
        return self._fallback_response(intent_data)
    
    def _build_messages(self, intent_data):
        # System-Prompt und User-Message aufbauen
        return [
            {"role": "system", "content": "Du bist ein hilfreicher Assistent."},
            {"role": "user", "content": intent_data.get("intent", "")},
        ]
    
    def _fallback_response(self, intent_data):
        # Statische Fallback-Antwort
        return {
            "response": "Entschuldigung, ich konnte keine Antwort generieren.",
            "model_used": "fallback",
            "strategy": "fallback",
        }
```

## Zusammenfassung

- **Auto-Modus:** Einfachste Methode, FreeLLM wählt automatisch
- **Spezifische Modelle:** Für präzise Kontrolle
- **Routing-Strategy:** Globale Strategie ändern
- **Agent-spezifisch:** Jeder Agent kann eigenes Modell nutzen
- **Kontext-abhängig:** Dynamische Auswahl basierend auf Bedingungen
- **Monitoring:** Performance tracken und optimieren
- **Fallback:** Immer eine Fallback-Kette haben

Die Dokumentation in `FREELLM_SETUP_GUIDE.md` enthält alle Details zur Konfiguration und Wartung.
