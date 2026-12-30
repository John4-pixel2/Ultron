# Multica Quick Integration
from multica import AgentManager

class QuickMulticaIntegration:
    def __init__(self):
        self.manager = AgentManager()
    
    async def coordinate_task(self, task_description):
        """Koordiniert Task mit Multica"""
        # Task erstellen
        task = await self.manager.create_task(task_description)
        
        # Agent zuweisen
        agent = await self.manager.assign_agent(task)
        
        # Ausführen
        result = await agent.execute(task)
        
        return result

# Usage
integration = QuickMulticaIntegration()
result = await integration.coordinate_task("Analyze Masterschool course data")
