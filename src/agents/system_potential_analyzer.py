"""
🎯 System Potential Analyzer Agent

Analyzes existing tools and components to identify integration opportunities
and strategic recommendations for the Master Sommelier.

Part of the Swarm Intelligence System for optimal gap closure.
"""

import json
import ast
import inspect
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple, Any
from enum import Enum
import sys


class PotentialType(Enum):
    """Types of potential identified."""
    QUICK_WIN = "quick_win"           # Low effort, high value
    INTEGRATION = "integration"       # Combining existing components
    GAP_FILL = "gap_fill"            # Missing piece needed
    OPTIMIZATION = "optimization"    # Improve existing
    STRATEGIC = "strategic"          # Long-term value


@dataclass
class ComponentCapability:
    """A capability discovered in a component."""
    name: str
    component: str
    description: str
    inputs: List[str]
    outputs: List[str]
    confidence: float  # 0-1
    file_path: Path


@dataclass
class IntegrationOpportunity:
    """An opportunity to combine components."""
    name: str
    components: List[str]
    description: str
    potential_type: PotentialType
    effort_score: int  # 1-10 (1 = trivial, 10 = complex)
    value_score: int   # 1-10 (1 = minimal, 10 = transformative)
    prerequisites: List[str]


@dataclass
class SystemPotential:
    """Complete potential analysis result."""
    user_intent: str
    available_components: List[ComponentCapability]
    integration_opportunities: List[IntegrationOpportunity]
    gaps: List[str]
    quick_wins: List[IntegrationOpportunity]
    recommendations: List[Dict[str, Any]]
    priority_matrix: Dict[str, List[IntegrationOpportunity]]


class SystemPotentialAnalyzer:
    """
    Analyzes the system's potential based on existing components.
    
    Provides strategic recommendations to the Master Sommelier by:
    1. Inventorizing all available tools and components
    2. Identifying integration opportunities
    3. Finding gaps between user intent and current capabilities
    4. Suggesting optimal execution paths
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.components: List[ComponentCapability] = []
        self.command_library: Optional[Dict] = None
        
    def analyze_for_intent(self, user_intent: str) -> SystemPotential:
        """
        Main entry point: Analyze system potential for a user intent.
        
        Args:
            user_intent: What the user wants to achieve
            
        Returns:
            SystemPotential with complete analysis
        """
        # Step 1: Inventory all components
        self._inventory_components()
        
        # Step 2: Load command library if available
        self._load_command_library()
        
        # Step 3: Find integration opportunities
        opportunities = self._find_integration_opportunities(user_intent)
        
        # Step 4: Identify gaps
        gaps = self._identify_gaps(user_intent, opportunities)
        
        # Step 5: Find quick wins
        quick_wins = self._find_quick_wins(opportunities)
        
        # Step 6: Generate recommendations
        recommendations = self._generate_recommendations(
            user_intent, opportunities, gaps, quick_wins
        )
        
        # Step 7: Create priority matrix
        priority_matrix = self._create_priority_matrix(opportunities)
        
        return SystemPotential(
            user_intent=user_intent,
            available_components=self.components,
            integration_opportunities=opportunities,
            gaps=gaps,
            quick_wins=quick_wins,
            recommendations=recommendations,
            priority_matrix=priority_matrix
        )
    
    def _inventory_components(self):
        """Find and catalog all available components - FIXED TO ACTUALLY SCAN."""
        self.components = []
        
        # Comprehensive scan patterns
        scan_patterns = [
            # Core system
            self.project_root / "src" / "core" / "*.py",
            self.project_root / "src" / "agents" / "*.py",
            self.project_root / "src" / "ai" / "*.py",
            # Scripts and tools
            self.project_root / "scripts" / "*.py",
            self.project_root / "tools" / "*.py",
            # Root level scripts
            self.project_root / "activate_*.py",
            self.project_root / "*_demo.py",
            self.project_root / "*_analyzer.py",
            self.project_root / "*_engine.py",
            self.project_root / "*_framework.py",
            self.project_root / "*library*.py",
        ]
        
        scanned_files = set()
        
        for pattern in scan_patterns:
            for py_file in pattern.parent.glob(pattern.name) if pattern.parent.exists() else []:
                if py_file not in scanned_files and py_file.is_file():
                    scanned_files.add(py_file)
                    self._analyze_component_file(py_file)
        
        # Also scan any Python file that contains classes
        for py_file in self.project_root.rglob("*.py"):
            if py_file not in scanned_files and not any(x in str(py_file) for x in ['__pycache__', '.git', 'venv', 'env']):
                try:
                    content = py_file.read_text(encoding='utf-8')
                    if 'class ' in content and len(content) > 100:  # Has actual classes
                        self._analyze_component_file(py_file)
                except:
                    pass
        
        print(f"✓ Inventoried {len(self.components)} components from {len(scanned_files)} files")
        
        # If STILL no components, add default ones based on what we know exists
        if len(self.components) == 0:
            print("⚠️ No components found via scanning, adding known components...")
            self._add_known_components()
    
    def _analyze_component_file(self, file_path: Path):
        """Analyze a single Python file for capabilities."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse AST
            try:
                tree = ast.parse(content)
            except SyntaxError:
                return
            
            # Extract docstring
            docstring = ast.get_docstring(tree)
            
            # Find classes
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_doc = ast.get_docstring(node)
                    
                    # Determine inputs/outputs from method signatures
                    inputs = []
                    outputs = []
                    
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            # Analyze method signature
                            args = [arg.arg for arg in item.args.args if arg.arg != 'self']
                            if args:
                                inputs.extend(args[:3])  # First 3 args as inputs
                            
                            # Check for return type hint
                            if item.returns and isinstance(item.returns, ast.Name):
                                outputs.append(item.returns.id)
                    
                    component = ComponentCapability(
                        name=node.name,
                        component=file_path.stem,
                        description=class_doc or docstring or f"{node.name} component",
                        inputs=list(set(inputs))[:5],  # Top 5 unique inputs
                        outputs=list(set(outputs))[:3],  # Top 3 unique outputs
                        confidence=0.7 if class_doc else 0.5,
                        file_path=file_path
                    )
                    
                    self.components.append(component)
                    
        except Exception as e:
            pass  # Skip files that can't be analyzed
    
    def _add_known_components(self):
        """Add known components as fallback when scanning fails."""
        known_components = [
            ComponentCapability(
                name="MasterSommelierOrchestrator",
                component="sommelier_orchestrator",
                description="Strategic orchestrator for multi-phase workflows",
                inputs=["user_intent", "project_root"],
                outputs=["recommendation"],
                confidence=0.9,
                file_path=Path("src/core/sommelier_orchestrator.py")
            ),
            ComponentCapability(
                name="SystemPotentialAnalyzer",
                component="system_potential_analyzer",
                description="Analyzes available components and finds integration opportunities",
                inputs=["user_intent", "project_root"],
                outputs=["potential_analysis"],
                confidence=0.9,
                file_path=Path("src/agents/system_potential_analyzer.py")
            ),
            ComponentCapability(
                name="BrainstormAgent",
                component="sommelier_orchestrator",
                description="Extracts requirements and approaches from user intent",
                inputs=["user_intent"],
                outputs=["brainstorm_result"],
                confidence=0.8,
                file_path=Path("src/core/sommelier_orchestrator.py")
            ),
            ComponentCapability(
                name="SelfHealingIntegrationHub",
                component="self_healing_hub",
                description="Connects isolated healing agents to ControllingManager",
                inputs=["healing_task"],
                outputs=["healing_result"],
                confidence=0.8,
                file_path=Path("src/core/self_healing_hub.py")
            ),
            ComponentCapability(
                name="WaveKnowledgeBase",
                component="wave_knowledge_base",
                description="Persistent storage for wave monitoring metrics",
                inputs=["metrics"],
                outputs=["patterns", "recommendations"],
                confidence=0.8,
                file_path=Path("src/core/wave_knowledge_base.py")
            ),
            ComponentCapability(
                name="BankingAuthSystem",
                component="banking_auth_demo",
                description="Role-based authentication system for banking apps",
                inputs=["user_credentials", "role"],
                outputs=["auth_token", "permissions"],
                confidence=0.9,
                file_path=Path("banking_auth_demo.py")
            ),
        ]
        self.components.extend(known_components)
        print(f"✓ Added {len(known_components)} known components as fallback")
    
    def _load_command_library(self):
        """Load command library if it exists."""
        library_file = self.project_root / "command_library.json"
        if library_file.exists():
            try:
                with open(library_file, 'r') as f:
                    self.command_library = json.load(f)
            except:
                pass
    
    def _find_integration_opportunities(self, user_intent: str) -> List[IntegrationOpportunity]:
        """Find ways to combine components for the user intent."""
        opportunities = []
        
        # Analyze intent keywords
        intent_lower = user_intent.lower()
        keywords = self._extract_keywords(intent_lower)
        
        # Find matching components
        matching_components = []
        for component in self.components:
            score = self._match_score(component, keywords)
            if score > 0.3:  # Threshold
                matching_components.append((component, score))
        
        # Sort by match score
        matching_components.sort(key=lambda x: x[1], reverse=True)
        
        # Generate integration opportunities
        if len(matching_components) >= 2:
            # Pair top components
            for i in range(min(3, len(matching_components))):
                for j in range(i+1, min(4, len(matching_components))):
                    comp1, score1 = matching_components[i]
                    comp2, score2 = matching_components[j]
                    
                    opportunity = self._create_integration_opportunity(
                        comp1, comp2, user_intent
                    )
                    opportunities.append(opportunity)
        
        # Add single-component opportunities
        for component, score in matching_components[:3]:
            opportunity = IntegrationOpportunity(
                name=f"Use {component.name}",
                components=[component.component],
                description=f"Leverage {component.name} for {user_intent}",
                potential_type=PotentialType.QUICK_WIN if score > 0.7 else PotentialType.OPTIMIZATION,
                effort_score=2,
                value_score=int(score * 10),
                prerequisites=[]
            )
            opportunities.append(opportunity)
        
        # Add command library integrations if available
        if self.command_library:
            cmd_opportunities = self._analyze_command_library_integrations(user_intent)
            opportunities.extend(cmd_opportunities)
        
        return opportunities
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract relevant keywords from text."""
        # Remove common words and extract meaningful terms
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'}
        
        words = text.lower().split()
        keywords = {word.strip('.,!?;:"') for word in words if len(word) > 2 and word not in stop_words}
        return keywords
    
    def _match_score(self, component: ComponentCapability, keywords: Set[str]) -> float:
        """Calculate how well a component matches keywords."""
        score = 0.0
        
        # Check component name
        name_words = set(component.name.lower().split('_'))
        score += len(name_words & keywords) * 0.3
        
        # Check description
        desc_words = set(component.description.lower().split())
        score += len(desc_words & keywords) * 0.2
        
        # Check component file name
        file_words = set(component.component.lower().split('_'))
        score += len(file_words & keywords) * 0.2
        
        # Check inputs/outputs
        io_words = set(' '.join(component.inputs + component.outputs).lower().split('_'))
        score += len(io_words & keywords) * 0.15
        
        return min(score, 1.0)
    
    def _create_integration_opportunity(
        self, 
        comp1: ComponentCapability, 
        comp2: ComponentCapability,
        user_intent: str
    ) -> IntegrationOpportunity:
        """Create an integration opportunity from two components."""
        
        # Determine if they can chain (output of 1 -> input of 2)
        can_chain = bool(set(comp1.outputs) & set(comp2.inputs))
        
        name = f"{comp1.name} + {comp2.name}"
        
        if can_chain:
            description = f"Chain {comp1.name} → {comp2.name} for {user_intent}"
            effort = 4
        else:
            description = f"Combine {comp1.name} and {comp2.name} for {user_intent}"
            effort = 6
        
        return IntegrationOpportunity(
            name=name,
            components=[comp1.component, comp2.component],
            description=description,
            potential_type=PotentialType.INTEGRATION,
            effort_score=effort,
            value_score=8,
            prerequisites=[comp1.file_path.name, comp2.file_path.name]
        )
    
    def _analyze_command_library_integrations(self, user_intent: str) -> List[IntegrationOpportunity]:
        """Analyze command library for integration opportunities."""
        opportunities = []
        
        if not self.command_library or 'commands' not in self.command_library:
            return opportunities
        
        keywords = self._extract_keywords(user_intent.lower())
        
        for cmd_id, cmd_info in self.command_library['commands'].items():
            # Match command to intent
            cmd_text = f"{cmd_info.get('name', '')} {cmd_info.get('description', '')}".lower()
            cmd_keywords = set(cmd_text.split())
            
            match_count = len(cmd_keywords & keywords)
            
            if match_count > 0:
                risk_level = cmd_info.get('risk_level', 'LOW')
                effort = 2 if risk_level == 'LOW' else (4 if risk_level == 'MEDIUM' else 6)
                
                opportunity = IntegrationOpportunity(
                    name=f"Command: {cmd_info.get('name', cmd_id)}",
                    components=['command_library'],
                    description=f"Execute {cmd_info.get('name')} for {user_intent}",
                    potential_type=PotentialType.QUICK_WIN,
                    effort_score=effort,
                    value_score=7,
                    prerequisites=[cmd_info.get('file_path', 'command_library.py')]
                )
                opportunities.append(opportunity)
        
        return opportunities
    
    def _identify_gaps(self, user_intent: str, opportunities: List[IntegrationOpportunity]) -> List[str]:
        """Identify what's missing for the user intent."""
        gaps = []
        
        # Analyze if we have enough coverage
        intent_lower = user_intent.lower()
        
        # Check for common capability gaps
        if 'auth' in intent_lower or 'security' in intent_lower:
            has_security = any('security' in opp.name.lower() or 'auth' in opp.name.lower() 
                             for opp in opportunities)
            if not has_security:
                gaps.append("Security/Authentication components not clearly matched")
        
        if 'test' in intent_lower or 'validation' in intent_lower:
            has_testing = any('test' in opp.name.lower() or 'validation' in opp.name.lower()
                            for opp in opportunities)
            if not has_testing:
                gaps.append("Testing/Validation strategy not identified")
        
        if 'deploy' in intent_lower or 'production' in intent_lower:
            has_deploy = any('deploy' in opp.name.lower() or 'production' in opp.name.lower()
                           for opp in opportunities)
            if not has_deploy:
                gaps.append("Deployment/Production readiness not covered")
        
        # Check if we have too few opportunities
        if len(opportunities) < 3:
            gaps.append("Limited integration options - may need new development")
        
        return gaps
    
    def _find_quick_wins(self, opportunities: List[IntegrationOpportunity]) -> List[IntegrationOpportunity]:
        """Find low-effort, high-value opportunities."""
        quick_wins = []
        
        for opp in opportunities:
            # ROI = value / effort
            roi = opp.value_score / opp.effort_score if opp.effort_score > 0 else 0
            
            # Quick win: High ROI or explicitly marked
            if opp.potential_type == PotentialType.QUICK_WIN or roi >= 2.0:
                quick_wins.append(opp)
        
        # Sort by ROI
        quick_wins.sort(key=lambda x: x.value_score / x.effort_score, reverse=True)
        
        return quick_wins[:5]  # Top 5
    
    def _generate_recommendations(
        self,
        user_intent: str,
        opportunities: List[IntegrationOpportunity],
        gaps: List[str],
        quick_wins: List[IntegrationOpportunity]
    ) -> List[Dict[str, Any]]:
        """Generate strategic recommendations."""
        recommendations = []
        
        # Recommendation 1: Quick wins first
        if quick_wins:
            recommendations.append({
                "priority": 1,
                "type": "quick_wins",
                "title": f"Start with {len(quick_wins)} Quick Win(s)",
                "description": f"Implement {quick_wins[0].name} first (effort: {quick_wins[0].effort_score}, value: {quick_wins[0].value_score})",
                "rationale": "Builds momentum with immediate results",
                "action": quick_wins[0].components[0] if quick_wins[0].components else None
            })
        
        # Recommendation 2: Address gaps
        if gaps:
            recommendations.append({
                "priority": 2,
                "type": "gap_closure",
                "title": f"Address {len(gaps)} Gap(s)",
                "description": f"First: {gaps[0]}",
                "rationale": "Complete solution requires these components",
                "action": "develop_new" if "new development" in ' '.join(gaps) else "integrate"
            })
        
        # Recommendation 3: Best integration
        integrations = [opp for opp in opportunities if opp.potential_type == PotentialType.INTEGRATION]
        if integrations:
            best = max(integrations, key=lambda x: x.value_score - x.effort_score)
            recommendations.append({
                "priority": 3,
                "type": "integration",
                "title": f"Integrate: {best.name}",
                "description": best.description,
                "rationale": f"Optimal value/effort ratio ({best.value_score}/{best.effort_score})",
                "action": best.components
            })
        
        return recommendations
    
    def _create_priority_matrix(self, opportunities: List[IntegrationOpportunity]) -> Dict[str, List[IntegrationOpportunity]]:
        """Create a priority matrix for decision making."""
        matrix = {
            "critical": [],      # High value, low effort
            "important": [],     # High value, high effort
            "convenient": [],    # Low value, low effort
            "avoid": []          # Low value, high effort
        }
        
        for opp in opportunities:
            if opp.value_score >= 7:
                if opp.effort_score <= 4:
                    matrix["critical"].append(opp)
                else:
                    matrix["important"].append(opp)
            else:
                if opp.effort_score <= 4:
                    matrix["convenient"].append(opp)
                else:
                    matrix["avoid"].append(opp)
        
        return matrix


def format_potential_report(potential: SystemPotential) -> str:
    """Format a potential analysis as a readable report."""
    lines = []
    
    lines.append("=" * 70)
    lines.append("🎯 SYSTEM POTENTIAL ANALYSIS REPORT")
    lines.append("=" * 70)
    lines.append(f"User Intent: {potential.user_intent}")
    lines.append("")
    
    # Components inventory
    lines.append(f"📦 Available Components: {len(potential.available_components)}")
    for comp in potential.available_components[:5]:
        lines.append(f"   • {comp.name} ({comp.component})")
    if len(potential.available_components) > 5:
        lines.append(f"   ... and {len(potential.available_components) - 5} more")
    lines.append("")
    
    # Quick wins
    if potential.quick_wins:
        lines.append("⚡ QUICK WINS (Start Here)")
        for i, win in enumerate(potential.quick_wins[:3], 1):
            roi = win.value_score / win.effort_score
            lines.append(f"   {i}. {win.name}")
            lines.append(f"      Effort: {win.effort_score}/10 | Value: {win.value_score}/10 | ROI: {roi:.1f}x")
        lines.append("")
    
    # Priority matrix
    lines.append("📊 Priority Matrix")
    for category, opps in potential.priority_matrix.items():
        emoji = {"critical": "🔴", "important": "🟡", "convenient": "🟢", "avoid": "⚪"}[category]
        lines.append(f"   {emoji} {category.upper()}: {len(opps)} opportunities")
    lines.append("")
    
    # Recommendations
    if potential.recommendations:
        lines.append("🎯 Strategic Recommendations")
        for rec in sorted(potential.recommendations, key=lambda x: x["priority"]):
            lines.append(f"   #{rec['priority']}: {rec['title']}")
            lines.append(f"      Why: {rec['rationale']}")
            lines.append(f"      Action: {rec.get('action', 'N/A')}")
        lines.append("")
    
    # Gaps
    if potential.gaps:
        lines.append("⚠️ Identified Gaps")
        for gap in potential.gaps:
            lines.append(f"   • {gap}")
        lines.append("")
    
    lines.append("=" * 70)
    
    return "\n".join(lines)


def main():
    """Demo usage of SystemPotentialAnalyzer."""
    if len(sys.argv) > 1:
        user_intent = sys.argv[1]
    else:
        user_intent = "Build secure authentication system with monitoring"
    
    project_root = Path(__file__).parent
    analyzer = SystemPotentialAnalyzer(project_root)
    
    print(f"🧠 Analyzing system potential for: '{user_intent}'\n")
    
    potential = analyzer.analyze_for_intent(user_intent)
    
    report = format_potential_report(potential)
    print(report)
    
    # Save to file
    output_file = project_root / "system_potential_analysis.json"
    
    # Convert to serializable dict
    result = {
        "user_intent": potential.user_intent,
        "components_found": len(potential.available_components),
        "component_names": [c.name for c in potential.available_components],
        "opportunities": [
            {
                "name": opp.name,
                "type": opp.potential_type.value,
                "effort": opp.effort_score,
                "value": opp.value_score,
                "components": opp.components
            }
            for opp in potential.integration_opportunities
        ],
        "quick_wins": [
            {
                "name": win.name,
                "effort": win.effort_score,
                "value": win.value_score
            }
            for win in potential.quick_wins
        ],
        "gaps": potential.gaps,
        "recommendations": potential.recommendations,
        "priority_summary": {
            k: len(v) for k, v in potential.priority_matrix.items()
        }
    }
    
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\n💾 Full analysis saved to: {output_file}")


if __name__ == "__main__":
    main()
