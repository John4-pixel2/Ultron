# Bugfix: JSON Parsing Error in ArchitectAgent

## Problem
Der Swarm Orchestrator meldete wiederholt JSON-Parsing-Fehler beim ArchitectAgent:
```
ERROR:ai.unified_llm_client:JSON parse error: Expecting value: line 1 column 1 (char 0)
[ARCHITECT] Failed to create a plan: JSON Parse Error: Expecting value: line 1 column 1 (char 0)
```

## Root Cause
In `core/orchestrator/swarm_orchestrator.py` wurde der `system_prompt` des ArchitectAgent überschrieben, um ein anderes JSON-Format zu erwarten (`{"conflicts": [...]}`), aber die Methode `create_refactoring_plan()` wurde weiterhin aufgerufen, die `{"plan": [{"file_path": ..., "instruction": ...}]}` erwartet. Dieser Mismatch führte dazu, dass das LLM ungültiges JSON zurückgab.

## Lösung

### 1. swarm_orchestrator.py (Zeile 893-907)
**Vorher:**
```python
self._agent.system_prompt = "You are a master strategist..."
plan_tasks = self._agent.create_refactoring_plan(current_task)
```

**Nachher:**
```python
system_prompt = "You are a master strategist..."
response = self._agent.client.get_json_response(system_prompt, task_description)
if response.get('success'):
    plan_data = response.get('content', {})
    conflicts = plan_data.get('conflicts', [])
    plan_tasks = [Task(description=conflict, context={'type': 'conflict'}) for conflict in conflicts]
```

### 2. simple_groq_client.py (Zeile 92-111)
Leere Response-Detection hinzugefügt vor JSON-Parsing:
```python
if not content or content.strip() == "":
    return {
        "success": False,
        "error": "LLM returned empty response - this may indicate the prompt was unclear or the model couldn't generate valid JSON",
        "raw_response": content
    }
```

### 3. unified_llm_client.py (Zeile 296-312)
Leere Response-Detection und verbesserte Error-Messages:
```python
if not content or content.strip() == "":
    logger.error('JSON parse error: Empty response from LLM')
    return {'success': False, 'error': 'JSON Parse Error: Empty response from LLM', 'raw_content': content}
```

## Ergebnis
- ✅ JSON-Parsing-Fehler behoben
- ✅ Bessere Error-Messages für Debugging
- ✅ ArchitectAgent kann jetzt custom JSON-Formate verarbeiten

## Datum
2026-07-07
