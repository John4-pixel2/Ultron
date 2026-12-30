"""
Free-for.dev Harvester - Integration für unsere Systeme

Analysiert free-for.dev Ressourcen und integriert sie in:
- Harvester: Externes Wissen sammeln
- University: Lernmaterialien und Kurse
- Lab: Experimentelle Plattformen und Tools

Basierend auf free-for.dev (https://github.com/ripienaar/free-for-dev)
"""

import json
import asyncio
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
import sys
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.knowledge.harvester import HarvesterAgent
from src.ai.knowledge.knowledge_manager import KnowledgeManager


@dataclass
class FreeDevResource:
    """Struktur für free-for.dev Ressource"""
    name: str
    url: str
    description: str
    category: str
    subcategory: str
    free_tier: str
    limitations: Optional[str] = None
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class FreeForDevHarvester:
    """
    Spezieller Harvester für free-for.dev Ressourcen
    Integriert kostenlose Entwickler-Tools in unsere Systeme
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_manager = KnowledgeManager(project_root)
        self.base_harvester = HarvesterAgent(project_root)
        
        # Kategorien für unsere Systeme
        self.harvester_categories = [
            "APIs, Data, and ML",
            "Generative AI", 
            "Code Generation",
            "Code Quality",
            "Security and PKI",
            "Authentication, Authorization, and User Management"
        ]
        
        self.university_categories = [
            "Education and Career Development",
            "Documentation",
            "Learning Platforms"
        ]
        
        self.lab_categories = [
            "PaaS",
            "IaaS", 
            "Managed Data Services",
            "CI and CD",
            "Testing",
            "Monitoring"
        ]
        
        print(f"🆓 Free-for.dev Harvester initialized")
        print(f"   Harvester categories: {len(self.harvester_categories)}")
        print(f"   University categories: {len(self.university_categories)}")
        print(f"   Lab categories: {len(self.lab_categories)}")
    
    async def analyze_free_for_dev_content(self, content: str) -> List[FreeDevResource]:
        """Analysiert free-for.dev Content und extrahiert Ressourcen"""
        
        # Pattern für Markdown Links mit Beschreibung
        # Beispiel: - [Service Name](https://example.com) - Description with free tier info
        link_pattern = r'- \[([^\]]+)\]\(([^)]+)\) - ([^-]+?)(?=\- |\n|$)'
        
        resources = []
        current_category = "Unknown"
        current_subcategory = "Unknown"
        
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Kategorie-Header erkennen
            if line.startswith('## '):
                current_category = line[3:].strip()
                current_subcategory = current_category
                continue
                
            # Subcategory-Header erkennen  
            if line.startswith('### '):
                current_subcategory = line[4:].strip()
                continue
            
            # Ressourcen-Links extrahieren
            matches = re.findall(link_pattern, line)
            for match in matches:
                name, url, description = match
                
                # Free Tier Informationen extrahieren
                free_tier = self._extract_free_tier(description)
                limitations = self._extract_limitations(description)
                tags = self._generate_tags(name, description, current_category)
                
                resource = FreeDevResource(
                    name=name.strip(),
                    url=url.strip(),
                    description=description.strip(),
                    category=current_category,
                    subcategory=current_subcategory,
                    free_tier=free_tier,
                    limitations=limitations,
                    tags=tags
                )
                
                resources.append(resource)
        
        return resources
    
    def _extract_free_tier(self, description: str) -> str:
        """Extrahiert Free Tier Informationen aus Beschreibung"""
        
        # Common patterns für free tier descriptions
        patterns = [
            r'free plan includes? ([^.]+)',
            r'free tier ([^.]+)',
            r'(\d+[^.]*?free[^.]*)',
            r'(unlimited[^.]*?free[^.]*)',
            r'(no cost[^.]*)',
            r'(\$\d+[^.]*?free[^.]*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Free tier available"
    
    def _extract_limitations(self, description: str) -> Optional[str]:
        """Extrahiert Limitationen aus Beschreibung"""
        
        limitation_patterns = [
            r'(limited to \d+[^.]*)',
            r'(up to \d+[^.]*)',
            r'(maximum \d+[^.]*)',
            r'(\d+[^.]*?per month[^.]*)',
            r'(\d+[^.]*?per day[^.]*)'
        ]
        
        for pattern in limitation_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _generate_tags(self, name: str, description: str, category: str) -> List[str]:
        """Generiert Tags für die Ressource"""
        tags = []
        
        # Category als Tag
        tags.append(category.lower().replace(' ', '_'))
        
        # Common technology tags
        tech_keywords = [
            'api', 'database', 'ai', 'ml', 'monitoring', 'security',
            'authentication', 'deployment', 'testing', 'analytics',
            'storage', 'cdn', 'serverless', 'docker', 'kubernetes',
            'redis', 'postgresql', 'mysql', 'graphql', 'rest'
        ]
        
        text = f"{name} {description}".lower()
        for keyword in tech_keywords:
            if keyword in text:
                tags.append(keyword)
        
        # Special tags für interessante Ressourcen
        if 'unlimited' in text:
            tags.append('unlimited')
        if 'open source' in text or '#opensource' in text:
            tags.append('open_source')
        if 'forever' in text:
            tags.append('forever_free')
            
        return list(set(tags))
    
    async def harvest_and_integrate(self, free_for_dev_url: str = "https://raw.githubusercontent.com/ripienaar/free-for/dev/README.md"):
        """Hauptfunktion: Harvested und integriert free-for.dev Ressourcen"""
        
        print(f"\n{'='*60}")
        print(f"🆓 FREE-FOR.DEV HARVEST & INTEGRATION")
        print(f"{'='*60}")
        
        # 1. Content von free-for.dev holen
        print(f"\n📥 Fetching free-for.dev content...")
        content = await asyncio.to_thread(self.base_harvester.fetch_content, free_for_dev_url)
        
        if content.startswith("Error"):
            print(f"❌ Failed to fetch content: {content}")
            return {"success": False, "error": content}
        
        # 2. Ressourcen analysieren
        print(f"🔍 Analyzing resources...")
        resources = await self.analyze_free_for_dev_content(content)
        
        print(f"   Found {len(resources)} free resources")
        
        # 3. Nach System kategorisieren
        harvester_resources = []
        university_resources = []
        lab_resources = []
        
        for resource in resources:
            if resource.category in self.harvester_categories:
                harvester_resources.append(resource)
            elif resource.category in self.university_categories:
                university_resources.append(resource)
            elif resource.category in self.lab_categories:
                lab_resources.append(resource)
        
        print(f"\n📊 Categorization:")
        print(f"   🌾 Harvester: {len(harvester_resources)} resources")
        print(f"   🎓 University: {len(university_resources)} resources") 
        print(f"   🧪 Lab: {len(lab_resources)} resources")
        
        # 4. In Knowledge Base speichern
        await self._save_to_knowledge_base(harvester_resources, university_resources, lab_resources)
        
        # 5. Integration Reports erstellen
        reports = await self._create_integration_reports(harvester_resources, university_resources, lab_resources)
        
        return {
            "success": True,
            "total_resources": len(resources),
            "harvester_count": len(harvester_resources),
            "university_count": len(university_resources),
            "lab_count": len(lab_resources),
            "reports": reports
        }
    
    async def _save_to_knowledge_base(self, harvester_res: List[FreeDevResource], 
                                     university_res: List[FreeDevResource], 
                                     lab_res: List[FreeDevResource]):
        """Speichert Ressourcen in der Knowledge Base"""
        
        kb_data = self.knowledge_manager._load_kb()
        
        # Free-for.dev Sektion erstellen/aktualisieren
        if "free_for_dev" not in kb_data:
            kb_data["free_for_dev"] = {
                "last_updated": datetime.now().isoformat(),
                "total_harvested": 0,
                "resources": []
            }
        
        # Ressourcen konvertieren
        all_resources = harvester_res + university_res + lab_res
        
        for resource in all_resources:
            resource_dict = {
                "name": resource.name,
                "url": resource.url,
                "description": resource.description,
                "category": resource.category,
                "subcategory": resource.subcategory,
                "free_tier": resource.free_tier,
                "limitations": resource.limitations,
                "tags": resource.tags,
                "target_system": self._determine_target_system(resource),
                "harvested_at": datetime.now().isoformat()
            }
            
            kb_data["free_for_dev"]["resources"].append(resource_dict)
        
        # Metadaten aktualisieren
        kb_data["free_for_dev"]["last_updated"] = datetime.now().isoformat()
        kb_data["free_for_dev"]["total_harvested"] += len(all_resources)
        
        # Speichern
        self.knowledge_manager._save_kb(kb_data)
        
        print(f"💾 Saved {len(all_resources)} resources to knowledge base")
    
    def _determine_target_system(self, resource: FreeDevResource) -> str:
        """Bestimmt Zielsystem für die Ressource"""
        if resource.category in self.harvester_categories:
            return "harvester"
        elif resource.category in self.university_categories:
            return "university"
        elif resource.category in self.lab_categories:
            return "lab"
        return "general"
    
    async def _create_integration_reports(self, harvester_res: List[FreeDevResource],
                                        university_res: List[FreeDevResource],
                                        lab_res: List[FreeDevResource]) -> Dict[str, Any]:
        """Erstellt detaillierte Integrations-Reports"""
        
        reports = {}
        
        # Harvester Report
        reports["harvester"] = {
            "focus": "External Knowledge & APIs",
            "top_resources": self._get_top_resources(harvester_res, 5),
            "categories": self._summarize_categories(harvester_res),
            "integration_suggestions": [
                "Integrate AI APIs for enhanced knowledge distillation",
                "Add web scraping APIs for better content harvesting", 
                "Use monitoring APIs to track harvester performance",
                "Implement security APIs for safer external access"
            ]
        }
        
        # University Report
        reports["university"] = {
            "focus": "Learning & Education Platforms",
            "top_resources": self._get_top_resources(university_res, 5),
            "categories": self._summarize_categories(university_res),
            "integration_suggestions": [
                "Create learning paths from free courses",
                "Integrate coding platforms for practical training",
                "Add certification tracking",
                "Build curriculum from free resources"
            ]
        }
        
        # Lab Report
        reports["lab"] = {
            "focus": "Experimental Platforms & Tools",
            "top_resources": self._get_top_resources(lab_res, 5),
            "categories": self._summarize_categories(lab_res),
            "integration_suggestions": [
                "Deploy lab environments on free PaaS",
                "Use free databases for experiment storage",
                "Implement CI/CD with free tools",
                "Add monitoring for lab experiments"
            ]
        }
        
        return reports
    
    def _get_top_resources(self, resources: List[FreeDevResource], n: int) -> List[Dict[str, Any]]:
        """Gibt die Top n Ressourcen zurück (basierend auf Tags)"""
        
        # Scoring: mehr relevante Tags = höherer Score
        def score_resource(resource: FreeDevResource) -> int:
            score = 0
            if 'unlimited' in resource.tags:
                score += 3
            if 'forever_free' in resource.tags:
                score += 3
            if 'open_source' in resource.tags:
                score += 2
            if 'api' in resource.tags:
                score += 1
            if 'ai' in resource.tags:
                score += 1
            return score
        
        sorted_resources = sorted(resources, key=score_resource, reverse=True)
        
        return [
            {
                "name": r.name,
                "url": r.url,
                "free_tier": r.free_tier,
                "tags": r.tags,
                "score": score_resource(r)
            }
            for r in sorted_resources[:n]
        ]
    
    def _summarize_categories(self, resources: List[FreeDevResource]) -> Dict[str, int]:
        """Summarisiert Ressourcen nach Kategorien"""
        category_count = {}
        for resource in resources:
            category_count[resource.category] = category_count.get(resource.category, 0) + 1
        return category_count
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Gibt aktuellen Integrations-Status zurück"""
        
        kb_data = self.knowledge_manager._load_kb()
        free_dev_data = kb_data.get("free_for_dev", {})
        
        resources = free_dev_data.get("resources", [])
        
        # Nach Systemen gruppieren
        system_counts = {}
        for resource in resources:
            target = resource.get("target_system", "general")
            system_counts[target] = system_counts.get(target, 0) + 1
        
        return {
            "total_resources": len(resources),
            "last_updated": free_dev_data.get("last_updated"),
            "system_distribution": system_counts,
            "categories": list(set(r.get("category", "Unknown") for r in resources)),
            "top_tags": self._get_top_tags(resources)
        }
    
    def _get_top_tags(self, resources: List[Dict[str, Any]], n: int = 10) -> List[str]:
        """Gibt die häufigsten Tags zurück"""
        tag_count = {}
        for resource in resources:
            for tag in resource.get("tags", []):
                tag_count[tag] = tag_count.get(tag, 0) + 1
        
        sorted_tags = sorted(tag_count.items(), key=lambda x: x[1], reverse=True)
        return [tag for tag, count in sorted_tags[:n]]


# ─── Convenience Functions ─────────────────────────────────────────────────

async def run_free_for_dev_integration():
    """Führt vollständige free-for.dev Integration durch"""
    
    project_root = Path(__file__).parent.parent.parent.parent
    harvester = FreeForDevHarvester(project_root)
    
    # Integration durchführen
    result = await harvester.harvest_and_integrate()
    
    if result["success"]:
        print(f"\n✅ Free-for.dev integration completed!")
        print(f"   Total resources: {result['total_resources']}")
        print(f"   Harvester: {result['harvester_count']}")
        print(f"   University: {result['university_count']}")
        print(f"   Lab: {result['lab_count']}")
        
        # Status anzeigen
        status = harvester.get_integration_status()
        print(f"\n📊 Integration Status:")
        print(f"   Last updated: {status['last_updated']}")
        print(f"   System distribution: {status['system_distribution']}")
        print(f"   Top tags: {', '.join(status['top_tags'][:5])}")
    else:
        print(f"❌ Integration failed: {result['error']}")
    
    return result


if __name__ == "__main__":
    asyncio.run(run_free_for_dev_integration())
