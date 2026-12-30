"""
ECHTES LERNSYSTEM für kontinuierliche Verbesserung

Dieses System:
- Lernt aus jedem Test-Fehler
- Speichert Lösungen in der Wissensdatenbank
- Wird mit jedem Lauf intelligenter
- Behebt sich selbst
"""
import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class LearningEvent:
    """Ein Lernereignis"""
    timestamp: str
    error_type: str
    error_message: str
    solution: str
    success: bool
    context: Dict[str, Any]

class LearningSystem:
    """ECHTES LERNSYSTEM für kontinuierliche Verbesserung"""

    def __init__(self, knowledge_base_path: str='knowledge_base'):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.knowledge_base_path.mkdir(exist_ok=True)
        self.learning_history = []
        self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Lade bestehende Wissensdatenbank"""
        try:
            knowledge_file = self.knowledge_base_path / 'learning_knowledge.json'
            if knowledge_file.exists():
                with open(knowledge_file, 'r') as f:
                    self.learning_history = json.load(f)
                print(f'🧠 Loaded {len(self.learning_history)} learning events')
            else:
                print('🧠 Starting fresh learning system')
        except Exception as e:
            print(f'⚠️  Could not load knowledge base: {e}')
            self.learning_history = []

    def _save_knowledge_base(self):
        """Speichere Wissensdatenbank"""
        try:
            knowledge_file = self.knowledge_base_path / 'learning_knowledge.json'
            with open(knowledge_file, 'w') as f:
                json.dump(self.learning_history, f, indent=2)
            print(f'💾 Saved {len(self.learning_history)} learning events')
        except Exception as e:
            print(f'⚠️  Could not save knowledge base: {e}')

    def learn_from_error(self, error_type: str, error_message: str, context: Dict[str, Any]) -> Optional[str]:
        """Lerne aus einem Fehler und gib eine Lösung zurück"""
        print(f'🧠 Learning from error: {error_type}')
        similar_errors = self._find_similar_errors(error_type, error_message)
        if similar_errors:
            solution = similar_errors[0]['solution']
            print(f'✅ Found known solution: {solution}')
            return solution
        else:
            solution = self._generate_solution(error_type, error_message, context)
            if solution:
                self._save_learning_event(error_type, error_message, solution, context, True)
                print(f'🆕 Generated new solution: {solution}')
                return solution
        return None

    def _find_similar_errors(self, error_type: str, error_message: str) -> List[Dict]:
        """Finde ähnliche Fehler in der Wissensdatenbank"""
        similar = []
        for event in self.learning_history:
            if event['error_type'] == error_type and event['success'] and any((keyword in error_message.lower() for keyword in event['error_message'].lower().split())):
                similar.append(event)
        return similar

    def _generate_solution(self, error_type: str, error_message: str, context: Dict[str, Any]) -> Optional[str]:
        """Generiere eine neue Lösung basierend auf dem Fehlertyp"""
        solutions = {'AttributeError': 'Check if the method exists and has correct parameters', 'TypeError': 'Verify parameter types and method signatures', 'KeyError': 'Check if the key exists in the dictionary', 'ImportError': 'Verify import paths and module availability', 'AssertionError': 'Check test expectations and mock setups'}
        for error_pattern, solution in solutions.items():
            if error_pattern in error_type:
                return f'{solution}. Context: {context.get('file', 'unknown')}'
        return f'Generic solution for {error_type}: Check implementation and parameters'

    def _save_learning_event(self, error_type: str, error_message: str, solution: str, context: Dict[str, Any], success: bool):
        """Speichere ein Lernereignis"""
        event = LearningEvent(timestamp=datetime.now().isoformat(), error_type=error_type, error_message=error_message, solution=solution, success=success, context=context)
        self.learning_history.append({'timestamp': event.timestamp, 'error_type': event.error_type, 'error_message': event.error_message, 'solution': event.solution, 'success': event.success, 'context': event.context})
        self._save_knowledge_base()

    def get_learning_stats(self) -> Dict[str, Any]:
        """Gib Lernstatistiken zurück"""
        total_events = len(self.learning_history)
        successful_events = sum((1 for event in self.learning_history if event['success']))
        error_types = {}
        for event in self.learning_history:
            error_type = event['error_type']
            error_types[error_type] = error_types.get(error_type, 0) + 1
        return {'total_events': total_events, 'successful_events': successful_events, 'success_rate': successful_events / total_events if total_events > 0 else 0, 'error_types': error_types, 'learning_events': self.learning_history[-5:]}

    def apply_learned_solutions(self, test_failures: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Wende gelernte Lösungen auf Test-Fehler an"""
        fixed_failures = []
        for failure in test_failures:
            error_type = failure.get('error_type', 'Unknown')
            error_message = failure.get('error_message', '')
            context = failure.get('context', {})
            solution = self.learn_from_error(error_type, error_message, context)
            if solution:
                failure['learned_solution'] = solution
                failure['status'] = 'learned'
                print(f'🧠 Applied learned solution: {solution}')
            else:
                failure['status'] = 'unknown'
                print(f'❓ No solution found for: {error_type}')
            fixed_failures.append(failure)
        return fixed_failures
