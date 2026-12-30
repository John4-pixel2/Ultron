"""
🔍 Self-Healing Systems Inventory & Validation Tool

Analyzes all self-healing components in the project:
1. Categorizes systems by type and location
2. Checks for valid/usable data
3. Identifies isolated vs connected systems
4. Finds outdated/unused systems
5. Generates integration recommendations
"""

import json
import ast
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Set
from datetime import datetime
from enum import Enum


class SystemStatus(Enum):
    ACTIVE = "active"           # Currently used
    ISOLATED = "isolated"       # Exists but not connected
    OUTDATED = "outdated"       # Superseded by newer version
    BROKEN = "broken"          # Syntax errors or issues
    UNKNOWN = "unknown"        # Can't determine status


@dataclass
class HealingSystem:
    """Represents a self-healing system component."""
    name: str
    file_path: Path
    category: str
    status: SystemStatus
    has_valid_data: bool
    last_modified: Optional[str]
    imports: List[str]
    exported_classes: List[str]
    description: str
    integration_status: str  # connected, standalone, deprecated
    issues: List[str]


class SelfHealingInventory:
    """Inventory and validator for all self-healing systems."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.systems: List[HealingSystem] = []
        self.knowledge_bases: List[Path] = []
        self.validation_results = {}
        
    def scan_all_systems(self) -> List[HealingSystem]:
        """Scan and categorize all healing-related files."""
        
        # Define scan patterns
        patterns = [
            "src/core/*heal*.py",
            "src/ai/*heal*.py",
            "src/ai/agents/*heal*.py",
            "tools/*heal*.py",
            "*heal*.py",  # Root level
        ]
        
        found_files: Set[Path] = set()
        
        for pattern in patterns:
            for file_path in self.project_root.glob(pattern):
                # Skip venv and backup files
                if "venv" in str(file_path) or "_backups" in str(file_path) or "crewai" in str(file_path):
                    continue
                found_files.add(file_path)
        
        # Also find knowledge bases
        self.knowledge_bases = list(self.project_root.glob(".knowledge/*.json"))
        self.knowledge_bases.extend(self.project_root.glob(".unified_knowledge/*.json"))
        self.knowledge_bases.extend(self.project_root.glob("*knowledge*.json"))
        
        # Analyze each file
        for file_path in sorted(found_files):
            system = self._analyze_file(file_path)
            if system:
                self.systems.append(system)
        
        return self.systems
    
    def _analyze_file(self, file_path: Path) -> Optional[HealingSystem]:
        """Analyze a single file for healing system characteristics."""
        
        try:
            # Read and parse
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check syntax
            try:
                tree = ast.parse(content)
                status = SystemStatus.ACTIVE
                issues = []
            except SyntaxError as e:
                return HealingSystem(
                    name=file_path.stem,
                    file_path=file_path,
                    category=self._categorize_file(file_path),
                    status=SystemStatus.BROKEN,
                    has_valid_data=False,
                    last_modified=None,
                    imports=[],
                    exported_classes=[],
                    description=f"Syntax error: {e.msg}",
                    integration_status="broken",
                    issues=[f"Syntax error at line {e.lineno}: {e.msg}"]
                )
            
            # Extract imports
            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.extend([alias.name for alias in node.names])
                elif isinstance(node, ast.ImportFrom):
                    imports.append(node.module or "")
            
            # Extract classes
            classes = []
            docstring = ast.get_docstring(tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    classes.append(node.name)
            
            # Determine category
            category = self._categorize_file(file_path)
            
            # Check integration status
            integration_status = self._check_integration(file_path, imports)
            
            # Check for valid data (knowledge bases, configs)
            has_data = self._check_valid_data(file_path)
            
            # Get modification time
            stat = file_path.stat()
            last_modified = datetime.fromtimestamp(stat.st_mtime).isoformat()
            
            return HealingSystem(
                name=file_path.stem,
                file_path=file_path,
                category=category,
                status=status,
                has_valid_data=has_data,
                last_modified=last_modified,
                imports=list(set(imports))[:10],  # Top 10 unique
                exported_classes=classes,
                description=docstring or f"{file_path.stem} healing component",
                integration_status=integration_status,
                issues=issues
            )
            
        except Exception as e:
            return None
    
    def _categorize_file(self, file_path: Path) -> str:
        """Categorize file by path and name."""
        path_str = str(file_path).lower()
        name = file_path.stem.lower()
        
        if "src/core" in path_str:
            return "Core System"
        elif "src/ai/agents" in path_str:
            return "Agent"
        elif "src/ai" in path_str:
            return "AI Layer"
        elif "tools" in path_str:
            return "Tool"
        elif "swarm" in path_str:
            return "Swarm"
        elif "dashboard" in path_str:
            return "Dashboard"
        elif "test" in path_str:
            return "Test"
        else:
            return "Utility"
    
    def _check_integration(self, file_path: Path, imports: List[str]) -> str:
        """Check how well the file is integrated."""
        
        # Check if it imports from core systems
        core_imports = [i for i in imports if i and "core" in i]
        
        # Check if it's imported by others
        imported_by_others = False
        name = file_path.stem
        
        for other_file in self.project_root.rglob("*.py"):
            if other_file == file_path:
                continue
            try:
                with open(other_file, 'r') as f:
                    content = f.read()
                if name in content:
                    imported_by_others = True
                    break
            except:
                pass
        
        if core_imports and imported_by_others:
            return "connected"
        elif core_imports or imported_by_others:
            return "partial"
        else:
            return "standalone"
    
    def _check_valid_data(self, file_path: Path) -> bool:
        """Check if the system has valid data/knowledge."""
        
        # Check for associated knowledge files
        base_name = file_path.stem
        
        knowledge_patterns = [
            f".knowledge/{base_name}*.json",
            f".unified_knowledge/{base_name}*.json",
            f"{base_name}*.json",
        ]
        
        for pattern in knowledge_patterns:
            matches = list(self.project_root.glob(pattern))
            if matches:
                # Check if file has content
                for match in matches:
                    try:
                        with open(match, 'r') as f:
                            data = json.load(f)
                            if data:  # Non-empty
                                return True
                    except:
                        pass
        
        return False
    
    def validate_systems(self) -> Dict:
        """Validate all discovered systems."""
        
        results = {
            "total_systems": len(self.systems),
            "by_category": {},
            "by_status": {},
            "with_valid_data": 0,
            "connected": 0,
            "isolated": 0,
            "issues": []
        }
        
        for system in self.systems:
            # By category
            cat = system.category
            results["by_category"][cat] = results["by_category"].get(cat, 0) + 1
            
            # By status
            status = system.status.value
            results["by_status"][status] = results["by_status"].get(status, 0) + 1
            
            # Data validation
            if system.has_valid_data:
                results["with_valid_data"] += 1
            
            # Integration
            if system.integration_status == "connected":
                results["connected"] += 1
            elif system.integration_status == "standalone":
                results["isolated"] += 1
            
            # Collect issues
            if system.issues:
                results["issues"].extend(system.issues)
        
        self.validation_results = results
        return results
    
    def generate_report(self) -> str:
        """Generate comprehensive markdown report."""
        
        lines = []
        lines.append("# 🔍 Self-Healing Systems Inventory Report")
        lines.append(f"Generated: {datetime.now().isoformat()}")
        lines.append("")
        
        # Summary
        lines.append("## 📊 Summary")
        lines.append(f"- **Total Systems:** {len(self.systems)}")
        lines.append(f"- **Knowledge Bases:** {len(self.knowledge_bases)}")
        lines.append("")
        
        if self.validation_results:
            lines.append("### By Category")
            for cat, count in sorted(self.validation_results["by_category"].items()):
                lines.append(f"- {cat}: {count}")
            lines.append("")
            
            lines.append("### By Status")
            for status, count in sorted(self.validation_results["by_status"].items()):
                emoji = {
                    "active": "✅",
                    "isolated": "⚠️",
                    "outdated": "🔄",
                    "broken": "❌",
                    "unknown": "❓"
                }.get(status, "⚪")
                lines.append(f"- {emoji} {status.title()}: {count}")
            lines.append("")
            
            lines.append("### Integration Status")
            lines.append(f"- Connected: {self.validation_results['connected']}")
            lines.append(f"- Isolated: {self.validation_results['isolated']}")
            lines.append(f"- With Valid Data: {self.validation_results['with_valid_data']}")
            lines.append("")
        
        # Detailed Systems
        lines.append("## 🔧 Detailed System Analysis")
        lines.append("")
        
        for system in sorted(self.systems, key=lambda x: x.category):
            status_emoji = {
                SystemStatus.ACTIVE: "✅",
                SystemStatus.ISOLATED: "⚠️",
                SystemStatus.OUTDATED: "🔄",
                SystemStatus.BROKEN: "❌",
                SystemStatus.UNKNOWN: "❓"
            }.get(system.status, "⚪")
            
            lines.append(f"### {status_emoji} {system.name}")
            lines.append(f"- **Category:** {system.category}")
            lines.append(f"- **Status:** {system.status.value}")
            lines.append(f"- **Integration:** {system.integration_status}")
            lines.append(f"- **Valid Data:** {'✅' if system.has_valid_data else '❌'}")
            lines.append(f"- **Path:** `{system.file_path}`")
            
            if system.exported_classes:
                lines.append(f"- **Classes:** {', '.join(system.exported_classes)}")
            
            if system.issues:
                lines.append(f"- **Issues:** {', '.join(system.issues)}")
            
            lines.append("")
        
        # Knowledge Bases
        if self.knowledge_bases:
            lines.append("## 📚 Knowledge Bases Found")
            for kb in sorted(self.knowledge_bases)[:10]:  # Top 10
                lines.append(f"- `{kb}`")
            if len(self.knowledge_bases) > 10:
                lines.append(f"- ... and {len(self.knowledge_bases) - 10} more")
            lines.append("")
        
        # Recommendations
        lines.append("## 🎯 Recommendations")
        
        isolated = [s for s in self.systems if s.integration_status == "standalone"]
        if isolated:
            lines.append(f"### Connect {len(isolated)} Isolated Systems")
            for sys in isolated[:5]:
                lines.append(f"- Integrate `{sys.name}` with core orchestrator")
        
        broken = [s for s in self.systems if s.status == SystemStatus.BROKEN]
        if broken:
            lines.append(f"\n### Fix {len(broken)} Broken Systems")
            for sys in broken:
                lines.append(f"- Repair `{sys.name}`: {sys.issues[0] if sys.issues else 'Unknown error'}")
        
        no_data = [s for s in self.systems if not s.has_valid_data and s.status == SystemStatus.ACTIVE]
        if no_data:
            lines.append(f"\n### Initialize {len(no_data)} Systems Without Data")
            for sys in no_data:
                lines.append(f"- Create knowledge base for `{sys.name}`")
        
        lines.append("")
        lines.append("---")
        lines.append("*Report generated by SelfHealingInventory*")
        
        return "\n".join(lines)
    
    def save_report(self, output_file: Path = None):
        """Save report to file."""
        if output_file is None:
            output_file = self.project_root / "self_healing_inventory_report.md"
        
        report = self.generate_report()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        # Also save JSON data
        json_file = output_file.with_suffix('.json')
        data = {
            "systems": [asdict(s) for s in self.systems],
            "knowledge_bases": [str(kb) for kb in self.knowledge_bases],
            "validation": self.validation_results,
            "generated_at": datetime.now().isoformat()
        }
        
        with open(json_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        return output_file, json_file


def main():
    """Run inventory analysis."""
    project_root = Path(__file__).parent.parent
    
    print("🔍 Scanning self-healing systems...")
    
    inventory = SelfHealingInventory(project_root)
    systems = inventory.scan_all_systems()
    
    print(f"   Found {len(systems)} systems")
    print(f"   Found {len(inventory.knowledge_bases)} knowledge bases")
    
    print("\n📊 Validating systems...")
    validation = inventory.validate_systems()
    
    print(f"   Connected: {validation['connected']}")
    print(f"   Isolated: {validation['isolated']}")
    print(f"   With Valid Data: {validation['with_valid_data']}")
    
    print("\n💾 Saving report...")
    md_file, json_file = inventory.save_report()
    
    print(f"   Markdown: {md_file}")
    print(f"   JSON: {json_file}")
    
    print("\n✅ Inventory complete!")
    
    return inventory


if __name__ == "__main__":
    main()
