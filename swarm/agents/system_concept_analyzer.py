"""
🔍 System Concept Analyzer (SCA)

Ein pragmatisches Tool das:
1. Unseren Code nach Konzepten und Patterns durchsucht
2. Versteht wie Komponenten zusammenhängen
3. Verbesserungspotenzial identifiziert
4. Priorisierte Empfehlungen gibt (nicht sofort alles ändern)

Ohne Overkill. Pragmatisch. Funktioniert heute.
"""

import ast
import json
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict
import re


@dataclass
class ConceptOccurrence:
    """Wo wurde ein Konzept gefunden?"""
    file_path: str
    line_number: int
    context: str  # Funktionsname, Klassenname, etc.
    snippet: str  # Code-Ausschnitt


@dataclass
class SystemConcept:
    """Ein Konzept das im System existiert"""
    name: str
    concept_type: str  # 'pattern', 'anti-pattern', 'architecture', 'integration'
    keywords: List[str]
    description: str
    occurrences: List[ConceptOccurrence]
    confidence: float  # 0-1 wie sicher wir sind
    
    # Metadaten
    @property
    def files_affected(self) -> int:
        return len(set(o.file_path for o in self.occurrences))


@dataclass
class ImprovementOpportunity:
    """Ein Verbesserungspotenzial"""
    concept_name: str
    issue_type: str  # 'duplication', 'inconsistency', 'missing-integration', 'technical-debt'
    severity: str    # 'low', 'medium', 'high', 'critical'
    description: str
    affected_files: List[str]
    estimated_effort: str  # 'quick', 'medium', 'large'
    recommendation: str
    
    # Priorisierung
    impact_score: float = 0.0  # 0-1
    effort_score: float = 0.0   # 0-1 (niedriger = weniger Aufwand)
    priority: float = 0.0       # impact / effort


class SystemConceptAnalyzer:
    """
    🔍 Analysiert unser System nach Konzepten und Patterns
    
    Konzepte die wir suchen:
    - Self-Healing (Auto-Healing, Self-Repair)
    - Agent Patterns (Swarm, Orchestrator, Specialized)
    - UI Patterns (Streamlit, Dashboard)
    - Data Patterns (RLS, Knowledge Base)
    - Integration Patterns (API, Bridge)
    """
    
    # Bekannte Konzepte mit Keywords
    KNOWN_CONCEPTS = {
        "self_healing": {
            "keywords": ["heal", "repair", "fix", "recovery", "auto_fix", "self_heal", "healing"],
            "type": "pattern",
            "description": "Systeme die sich selbst reparieren"
        },
        "agent_swarm": {
            "keywords": ["swarm", "agent", "orchestrator", "multi_agent", "coordinator"],
            "type": "architecture", 
            "description": "Multi-Agent Systeme mit Orchestration"
        },
        "specialized_agents": {
            "keywords": ["specialist", "specialized", "expert", "dedicated_agent"],
            "type": "pattern",
            "description": "Spezialisierte Agenten für spezifische Tasks"
        },
        "ui_integration": {
            "keywords": ["streamlit", "dashboard", "frontend", "render_template"],
            "type": "integration",
            "description": "UI Integration und Dashboard-Komponenten"
        },
        "data_protection": {
            "keywords": ["rls", "security", "auth", "encrypt", "protection", "privacy"],
            "type": "pattern",
            "description": "Datenschutz und Security Patterns"
        },
        "knowledge_management": {
            "keywords": ["knowledge", "learning", "memory", "insight", "pattern"],
            "type": "architecture",
            "description": "Wissensmanagement und Learning Systeme"
        },
        "evolution": {
            "keywords": ["evolve", "evolution", "generation", "fitness", "mutation", "genome"],
            "type": "pattern",
            "description": "Evolutionäre Algorithmen und Selbstverbesserung"
        },
        "validation": {
            "keywords": ["validate", "validation", "verify", "assert"],
            "type": "pattern",
            "description": "Validierungs- und Verifikations-Patterns"
        },
        "uncertainty": {
            "keywords": ["uncertainty", "confidence", "unsure", "risk", "probability"],
            "type": "pattern",
            "description": "Uncertainty Handling und Confidence Scoring"
        }
    }
    
    def __init__(self, project_path: Path = None):
        self.project_path = project_path or Path(".")
        self.concepts_found: Dict[str, SystemConcept] = {}
        self.opportunities: List[ImprovementOpportunity] = []
        
        # Precompile word-boundary patterns (avoid substring false positives like "ui" in "build")
        self._patterns = {
            key: [re.compile(rf"\b{re.escape(kw)}\b", re.IGNORECASE) for kw in info["keywords"]]
            for key, info in self.KNOWN_CONCEPTS.items()
        }
        # Dateien die wir ignorieren
        self.ignore_patterns = [
            "venv", "__pycache__", ".git", "node_modules",
            ".json", ".md", ".txt", ".log"
        ]
    
    def analyze_project(self, max_files: int = 50) -> Dict[str, SystemConcept]:
        """
        Analysiert das Projekt nach Konzepten
        
        Args:
            max_files: Maximale Anzahl Dateien (Safety-Limit)
        """
        print(f"🔍 Analyzing project: {self.project_path.absolute()}")
        
        # Finde alle Python-Dateien
        python_files = list(self.project_path.rglob("*.py"))
        python_files = [f for f in python_files if not any(p in str(f) for p in self.ignore_patterns)]
        
        print(f"   Found {len(python_files)} Python files")
        print(f"   Analyzing first {min(max_files, len(python_files))}...")
        
        # Analysiere jede Datei
        for i, file_path in enumerate(python_files[:max_files]):
            if i % 10 == 0:
                print(f"   Progress: {i}/{min(max_files, len(python_files))}")
            
            try:
                self._analyze_file(file_path)
            except Exception as e:
                print(f"   ⚠️  Error in {file_path.name}: {e}")
                continue
        
        print(f"✅ Analysis complete")
        print(f"   Concepts found: {len(self.concepts_found)}")
        
        return self.concepts_found
    
    def _analyze_file(self, file_path: Path):
        """Analysiert eine einzelne Datei"""
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            lines = content.split('\n')
        except:
            return
        
        # AST-Parsing für strukturelle Info
        try:
            tree = ast.parse(content)
            functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        except:
            functions = []
            classes = []
        
        # Suche nach Konzepten (zeilenweise)
        for line_num, line in enumerate(lines, 1):
            line_lower = line.lower()
            
            for concept_key, patterns in self._patterns.items():
                concept_info = self.KNOWN_CONCEPTS[concept_key]
                for pattern in patterns:
                    if pattern.search(line):
                        # Finde Kontext (Funktion/Klasse)
                        context = self._find_context(line_num, functions, classes, lines)
                        
                        # Erstelle Occurrence
                        occurrence = ConceptOccurrence(
                            file_path=str(file_path.relative_to(self.project_path)),
                            line_number=line_num,
                            context=context,
                            snippet=line.strip()[:100]  # Erste 100 Zeichen
                        )
                        
                        # Füge zu Konzept hinzu
                        if concept_key not in self.concepts_found:
                            self.concepts_found[concept_key] = SystemConcept(
                                name=concept_key,
                                concept_type=concept_info["type"],
                                keywords=concept_info["keywords"],
                                description=concept_info["description"],
                                occurrences=[occurrence],
                                confidence=0.5
                            )
                        else:
                            self.concepts_found[concept_key].occurrences.append(occurrence)
                            # Confidence: file-based saturation (0.5 + 0.1 per affected file, cap 1.0)
                            concept = self.concepts_found[concept_key]
                            concept.confidence = min(1.0, 0.5 + concept.files_affected * 0.1)
    
    def _find_context(self, line_num: int, functions: List[str], classes: List[str], lines: List[str]) -> str:
        """Finde Funktions-/Klassen-Kontext für eine Zeile"""
        # Suche rückwärts nach Funktions-/Klassen-Definitionen
        for i in range(line_num - 1, max(0, line_num - 50), -1):
            line = lines[i]
            if line.strip().startswith("def "):
                return line.strip().split("(")[0].replace("def ", "")
            if line.strip().startswith("class "):
                return line.strip().split("(")[0].replace("class ", "")
        return "module-level"
    
    def identify_opportunities(self) -> List[ImprovementOpportunity]:
        """
        Identifiziert Verbesserungspotenziale basierend auf gefundenen Konzepten
        """
        opportunities = []
        
        # Opportunity 1: Fehlende Integration zwischen Konzepten
        if "agent_swarm" in self.concepts_found and "evolution" in self.concepts_found:
            # Gut - beide existieren
            pass
        elif "agent_swarm" in self.concepts_found and "evolution" not in self.concepts_found:
            opp = ImprovementOpportunity(
                concept_name="evolution",
                issue_type="missing-integration",
                severity="medium",
                description="Agent Swarm existiert ohne evolutionäre Verbesserung",
                affected_files=[o.file_path for o in self.concepts_found["agent_swarm"].occurrences[:3]],
                estimated_effort="medium",
                recommendation="Erwäge EvolutionaryLab für kontinuierliche Agent-Verbesserung",
                impact_score=0.7,
                effort_score=0.5
            )
            opp.priority = opp.impact_score / (opp.effort_score + 0.1)
            opportunities.append(opp)
        
        # Opportunity 2: Validation ohne Uncertainty Handling
        if "validation" in self.concepts_found and "uncertainty" not in self.concepts_found:
            opp = ImprovementOpportunity(
                concept_name="uncertainty",
                issue_type="missing-integration",
                severity="high",
                description="Validierung ohne Uncertainty Scoring (wie in Case 001 gesehen)",
                affected_files=[o.file_path for o in self.concepts_found["validation"].occurrences[:3]],
                estimated_effort="quick",
                recommendation="Füge uncertainty_score zu Validierungen hinzu",
                impact_score=0.8,
                effort_score=0.2
            )
            opp.priority = opp.impact_score / (opp.effort_score + 0.1)
            opportunities.append(opp)
        
        # Opportunity 3: Self-Healing ohne Monitoring
        if "self_healing" in self.concepts_found:
            healing_files = set(o.file_path for o in self.concepts_found["self_healing"].occurrences)
            
            opp = ImprovementOpportunity(
                concept_name="self_healing_monitoring",
                issue_type="technical-debt",
                severity="medium",
                description=f"Self-Healing in {len(healing_files)} Dateien - Monitoring prüfen",
                affected_files=list(healing_files)[:5],
                estimated_effort="quick",
                recommendation="Prüfe ob Healing-Aktionen geloggt und monitored werden",
                impact_score=0.6,
                effort_score=0.3
            )
            opp.priority = opp.impact_score / (opp.effort_score + 0.1)
            opportunities.append(opp)
        
        # Opportunity 4: Knowledge Management ohne Cross-Agent Sharing
        if "knowledge_management" in self.concepts_found:
            km = self.concepts_found["knowledge_management"]
            if km.files_affected < 3:
                opp = ImprovementOpportunity(
                    concept_name="knowledge_sharing",
                    issue_type="missing-integration",
                    severity="low",
                    description="Knowledge Management nur in wenigen Dateien - Ausbreitung prüfen",
                    affected_files=[o.file_path for o in km.occurrences],
                    estimated_effort="medium",
                    recommendation="Erweitere Knowledge Management auf mehr Agenten",
                    impact_score=0.5,
                    effort_score=0.6
                )
                opp.priority = opp.impact_score / (opp.effort_score + 0.1)
                opportunities.append(opp)
        
        # Sortiere nach Priority (höher = wichtiger)
        opportunities.sort(key=lambda x: x.priority, reverse=True)
        
        self.opportunities = opportunities
        return opportunities
    
    def generate_report(self) -> str:
        """Generiert menschenlesbaren Report"""
        lines = [
            "# 🔍 System Concept Analysis Report",
            "",
            f"**Project:** {self.project_path.absolute()}",
            f"**Concepts Found:** {len(self.concepts_found)}",
            f"**Opportunities:** {len(self.opportunities)}",
            "",
            "## 📊 Gefundene Konzepte",
            ""
        ]
        
        # Gruppiere nach Typ
        by_type = defaultdict(list)
        for concept in self.concepts_found.values():
            by_type[concept.concept_type].append(concept)
        
        for type_name, concepts in sorted(by_type.items()):
            lines.append(f"### {type_name.title()} ({len(concepts)})")
            for concept in sorted(concepts, key=lambda x: len(x.occurrences), reverse=True):
                lines.append(f"- **{concept.name}** ({len(concept.occurrences)} Vorkommen, {concept.files_affected} Dateien)")
                lines.append(f"  {concept.description}")
            lines.append("")
        
        # Opportunities
        if self.opportunities:
            lines.append("## 🎯 Verbesserungspotenziale (Priorisiert)")
            lines.append("")
            
            for i, opp in enumerate(self.opportunities[:5], 1):  # Top 5
                severity_emoji = {"low": "🟢", "medium": "🟡", "high": "🟠", "critical": "🔴"}[opp.severity]
                
                lines.append(f"### {i}. {severity_emoji} {opp.concept_name}")
                lines.append(f"**Issue:** {opp.issue_type}")
                lines.append(f"**Severity:** {opp.severity}")
                lines.append(f"**Description:** {opp.description}")
                lines.append(f"**Effort:** {opp.estimated_effort}")
                lines.append(f"**Recommendation:** {opp.recommendation}")
                lines.append(f"**Priority Score:** {opp.priority:.1f} (Impact: {opp.impact_score:.1f}, Effort: {opp.effort_score:.1f})")
                lines.append("")
        
        return "\n".join(lines)
    
    def save_results(self, output_path: Path = None):
        """Speichert Ergebnisse als JSON"""
        if output_path is None:
            output_path = self.project_path / ".learning_data" / "system_analysis.json"
        
        output_path.parent.mkdir(exist_ok=True)
        
        data = {
            "concepts": {
                k: {
                    "name": v.name,
                    "type": v.concept_type,
                    "occurrences": len(v.occurrences),
                    "files": v.files_affected,
                    "confidence": v.confidence,
                    "description": v.description
                }
                for k, v in self.concepts_found.items()
            },
            "opportunities": [
                {
                    "concept": o.concept_name,
                    "type": o.issue_type,
                    "severity": o.severity,
                    "priority": o.priority,
                    "recommendation": o.recommendation
                }
                for o in self.opportunities
            ],
            "summary": {
                "total_concepts": len(self.concepts_found),
                "total_opportunities": len(self.opportunities),
                "high_priority_count": len([o for o in self.opportunities if o.priority > 1.0])
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"💾 Results saved: {output_path}")


def main():
    """CLI Interface"""
    import sys
    
    # Ermittle Projekt-Root
    if len(sys.argv) > 1:
        project_path = Path(sys.argv[1])
    else:
        project_path = Path(".")
    
    print("🔍 System Concept Analyzer")
    print("=" * 50)
    
    # Analysiere
    max_files = int(sys.argv[2]) if len(sys.argv) > 2 else 0  # 0 = alle
    analyzer = SystemConceptAnalyzer(project_path)
    analyzer.analyze_project(max_files=max_files or 10**9)
    
    # Identifiziere Opportunities
    opportunities = analyzer.identify_opportunities()
    
    # Zeige Report
    report = analyzer.generate_report()
    print("\n" + report)
    
    # Speichere
    analyzer.save_results()
    
    print("\n✅ Analysis complete!")


if __name__ == "__main__":
    main()
