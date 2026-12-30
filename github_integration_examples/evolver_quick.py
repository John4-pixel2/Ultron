# Evolver Quick Integration
from evolver import GeneEngine

class QuickEvolverIntegration:
    def __init__(self):
        self.evolver = GeneEngine()
    
    async def evolve_pattern(self, pattern_name, pattern_data):
        """Evolviert Pattern zu Gene"""
        gene = await self.evolver.create_gene({
            "name": pattern_name,
            "data": pattern_data,
            "confidence": pattern_data.get("confidence", 0.5)
        })
        
        # Evolution
        evolved = await self.evolver.evolve_gene(gene, generations=5)
        
        return evolved

# Usage
integration = QuickEvolverIntegration()
gene = await integration.evolve_pattern("masterschool_automation", {
    "confidence": 0.95,
    "success_rate": 1.0,
    "steps": ["login", "extract", "automate"]
})
