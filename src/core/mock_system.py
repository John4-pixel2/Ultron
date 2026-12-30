"""
Mock-System für Tests ohne echte API-Aufrufe.
"""


class MockGrokAPIClient:
    """Mock Grok API Client für Tests."""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    def check_model_availability(self) -> bool:
        """Mock-Methode für Modell-Verfügbarkeit."""
        return True

    def list_available_models(self) -> list:
        """Mock-Methode für verfügbare Modelle."""
        return ["llama-3.1-8b-instant", "llama-3.1-70b-versatile"]


class MockAgentFactory:
    """Mock Agent Factory für Tests."""

    def create_agents(self) -> dict:
        """Mock-Methode für Agent-Erstellung."""
        return {"developer": MockDeveloperAI(), "triage": MockTriageAgent()}


class MockDeveloperAI:
    """Mock Developer AI für Tests."""

    def __init__(self):
        self.client = MockGrokAPIClient("mock_key", "llama-3.1-8b-instant")


class MockTriageAgent:
    """Mock Triage Agent für Tests."""

    def create_refactoring_plan(self, issues):
        """Mock-Methode für Refactoring-Plan."""
        return []


def extract_data_from_url(url: str) -> dict:
    """Mock-Funktion für Daten-Extraktion."""
    return {"products": [{"name": "Mock Product", "price": 10.99}]}


def insert_data_to_db(data: dict) -> str:
    """Mock-Funktion für Datenbank-Insert."""
    return "Mock database insert successful"


class MockUserProxy:

    def __init__(self):
        self.name = "MockUserProxy"

    def chat(self, *args, **kwargs):
        return "Mock user proxy response"


class MockWaechter:

    def __init__(self):
        self.name = "MockWaechter"

    def chat(self, *args, **kwargs):
        return "Mock waechter response"


user_proxy = MockUserProxy()
waechter = MockWaechter()
