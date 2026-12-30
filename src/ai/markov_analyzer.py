"""
Markov Chain Analyzer

This module provides a simple, dependency-free implementation of a Markov chain
to model and predict state transitions. It's designed to be memoryless,
building its transition model on the fly from a given sequence of states.
"""
import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional


class MarkovAnalyzer:
    """
    A simple analyzer for modeling state transitions using a first-order Markov chain.
    """

    def __init__(self, log_file_path: Optional[Path]=None):
        """
        Initializes the transition model.
        Can optionally load and train from a log file upon creation.
        """
        self.chain: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.log_file_path = log_file_path

    def get_error_sequence(self) -> List[Dict[str, Any]]:
        """
        Loads and returns a sequence of errors from the specified JSON log file.
        """
        if not self.log_file_path or not self.log_file_path.exists():
            return []
        try:
            with open(self.log_file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _get_state_from_error(self, error: Dict[str, Any]) -> str:
        """Creates a unique string representation of an error state."""
        return f'{error.get('error_type', 'UnknownError')}@{error.get('file_path', 'UnknownFile')}'

    def train(self, states: List[str]):
        """
        Trains the Markov model based on a sequence of states.

        Args:
            states: A list of strings representing the sequence of observed states.
        """
        if len(states) < 2:
            return
        for i in range(len(states) - 1):
            current_state = states[i]
            next_state = states[i + 1]
            self.chain[current_state][next_state] += 1

    def predict_next_error(self, current_error: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Predicts the next error based on the current error.
        """
        current_state = self._get_state_from_error(current_error)
        if current_state not in self.chain:
            return None
        possible_next_states = self.chain[current_state]
        next_states = list(possible_next_states.keys())
        weights = list(possible_next_states.values())
        predicted_state_str = random.choices(next_states, weights=weights, k=1)[0]
        error_type, file_path = predicted_state_str.split('@', 1)
        return {'error_type': error_type, 'file_path': file_path}
