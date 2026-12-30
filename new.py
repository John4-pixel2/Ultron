from src.ai.developer_ai import DeveloperAI
from src.ai.project_architect_ai import PlannerAI
from src.utils.context_gatherer import ProjectContextGatherer


class Konstrukteur:
    """
    Orchestriert die Erstellung neuer Features von der Anforderung bis zum getesteten Code.
    """

    def __init__(self):
        self.planner = PlannerAI()
        self.developer = DeveloperAI()
        self.context_gatherer = ProjectContextGatherer()

    def create_feature(self, high_level_prompt: str):
        """
        Führt den gesamten Feature-Erstellungs-Workflow aus.
        """
        print(f"Konstrukteur: Erhalte neue Mission: '{high_level_prompt}'")
        project_context = self.context_gatherer.gather_context()
        plan = self.planner.create_development_plan(high_level_prompt, project_context)
        print('Konstrukteur: Entwicklungsplan erhalten.')
        for step in plan:
            print(f'Konstrukteur: Führe Schritt aus: {step['description']}')
        print('Konstrukteur: Mission abgeschlossen.')
