from pathlib import Path

from src.ai.developer_ai import DeveloperAI
from src.ai.konstrukteur import Konstrukteur


class _Client:
    def __init__(self):
        self.user_prompt = ""

    def get_text_response(self, system_prompt, user_prompt):
        self.user_prompt = user_prompt
        return {"success": True, "content": "fixed code"}


class _KnowledgeManager:
    def __init__(self):
        self.query = ""

    def get_relevant_knowledge(self, query):
        self.query = query
        return [
            {
                "solution": "Use a guarded fallback",
                "file": "src/example.py",
            }
        ]


class _Developer:
    def __init__(self):
        self.kwargs = None

    def propose_fix(self, **kwargs):
        self.kwargs = kwargs
        return True, "fixed code"


def test_developer_prompt_contains_relevant_project_knowledge():
    client = _Client()
    developer = DeveloperAI([client])

    success, code = developer.propose_fix(
        file_path="src/example.py",
        content="old code",
        instruction="Add a guarded fallback",
        knowledge_context="- Use a guarded fallback (src/example.py)",
    )

    assert success
    assert code == "fixed code"
    assert "Relevant successful project knowledge" in client.user_prompt
    assert "Use a guarded fallback" in client.user_prompt


def test_konstrukteur_passes_relevant_knowledge_to_developer(tmp_path):
    konstrukteur = Konstrukteur.__new__(Konstrukteur)
    konstrukteur.knowledge_manager = _KnowledgeManager()
    konstrukteur.developer = _Developer()

    success, code = konstrukteur._handle_generic_step(
        {
            "file_path": "src/example.py",
            "instruction": "Add a guarded fallback",
        },
        "old code",
    )

    assert success
    assert code == "fixed code"
    assert konstrukteur.knowledge_manager.query == "Add a guarded fallback"
    assert konstrukteur.developer.kwargs["knowledge_context"] == (
        "- Use a guarded fallback (src/example.py)"
    )
