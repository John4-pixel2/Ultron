"""
Code Analysis Agent - Spezialisiert für Code-Graph-Erstellung und Abstraktionslayer-Analyse

Dieser Agent ist verantwortlich für:
• Code-Parsing mit AST-Generatoren
• Abhängigkeitserkennung zwischen Modulen/Klassen/Funktionen
• Graph-basierte Darstellung der Code-Struktur
• Erkennung von Abstraktionsebenen und Mustern
• Integration mit Knowledge Agent für Graph-Daten Ingestion
"""

import ast
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.unified_llm_client import UnifiedLLMClient


@dataclass
class CodeNode:
    """Repräsentiert einen Knoten im Code-Graphen"""
    id: str
    type: str  # module, class, function, variable
    name: str
    file_path: str
    line_number: int
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AbstractionLayer:
    """Repräsentiert eine Abstraktionsebene"""
    level: int  # 0=lowest, 10=highest
    name: str
    nodes: List[str] = field(default_factory=list)
    description: str = ""


@dataclass
class CodeGraph:
    """Repräsentiert den gesamten Code-Graphen"""
    nodes: Dict[str, CodeNode] = field(default_factory=dict)
    edges: List[Tuple[str, str, str]] = field(default_factory=list)  # (source, target, relationship_type)
    abstraction_layers: List[AbstractionLayer] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class CodeAnalysisAgent:
    """
    Spezialisierter Agent für Code-Graph-Erstellung und Abstraktionslayer-Analyse.
    Versteht Code-Struktur und kann Fragen über Architektur beantworten.
    """

    def __init__(self, llm_client: Optional[UnifiedLLMClient] = None, project_root: Optional[Path] = None):
        self.llm_client = llm_client or UnifiedLLMClient(model="auto", simulation_mode=True)
        self.project_root = project_root or PROJECT_ROOT
        self._code_graph_cache: Dict[str, CodeGraph] = {}
        self._ast_cache: Dict[str, ast.AST] = {}

    def analyze_file(self, file_path: str) -> CodeNode:
        """Analysiert eine einzelne Datei und erstellt einen CodeNode"""
        path = Path(file_path).resolve()
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # AST parsen
        try:
            with open(path, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            tree = ast.parse(source_code)
            self._ast_cache[str(path)] = tree
            
            # Module-Node erstellen
            module_node = CodeNode(
                id=f"module:{path.stem}",
                type="module",
                name=path.stem,
                file_path=str(path),
                line_number=1,
                metadata={"file_size": len(source_code), "line_count": len(source_code.splitlines())}
            )
            
            # Klassen und Funktionen extrahieren
            self._extract_classes_and_functions(tree, module_node, str(path))
            
            return module_node
            
        except SyntaxError as e:
            raise ValueError(f"Syntax error in {file_path}: {e}")

    def _extract_classes_and_functions(self, tree: ast.AST, parent_node: CodeNode, file_path: str) -> None:
        """Extrahiert Klassen und Funktionen aus AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_node = CodeNode(
                    id=f"class:{node.name}",
                    type="class",
                    name=node.name,
                    file_path=file_path,
                    line_number=node.lineno,
                    metadata={"bases": [base.id if isinstance(base, ast.Name) else str(base) for base in node.bases]}
                )
                parent_node.dependencies.append(class_node.id)
                
                # Methoden extrahieren
                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        method_node = CodeNode(
                            id=f"method:{node.name}.{item.name}",
                            type="method",
                            name=item.name,
                            file_path=file_path,
                            line_number=item.lineno,
                            metadata={"class": node.name, "args": [arg.arg for arg in item.args.args]}
                        )
                        class_node.dependencies.append(method_node.id)
                        
            elif isinstance(node, ast.FunctionDef) and not any(
                isinstance(parent, ast.ClassDef) for parent in ast.walk(tree) 
                if hasattr(parent, 'body') and node in parent.body
            ):
                # Top-level Funktion
                func_node = CodeNode(
                    id=f"function:{node.name}",
                    type="function",
                    name=node.name,
                    file_path=file_path,
                    line_number=node.lineno,
                    metadata={"args": [arg.arg for arg in node.args.args]}
                )
                parent_node.dependencies.append(func_node.id)

    def analyze_dependencies(self, file_path: str) -> List[str]:
        """Analysiert Import-Abhängigkeiten einer Datei"""
        path = Path(file_path).resolve()
        
        if str(path) not in self._ast_cache:
            self.analyze_file(file_path)
        
        tree = self._ast_cache[str(path)]
        dependencies = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    dependencies.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module if node.module else ""
                for alias in node.names:
                    dependencies.append(f"{module}.{alias.name}")
        
        return dependencies

    def build_code_graph(self, directory: str = None, file_pattern: str = "*.py") -> CodeGraph:
        """Erstellt einen Code-Graphen für ein ganzes Verzeichnis"""
        target_dir = Path(directory) if directory else self.project_root / "src"
        code_graph = CodeGraph()
        
        # Alle Python-Dateien finden
        python_files = list(target_dir.rglob(file_pattern))
        
        # Alle Dateien analysieren
        for file_path in python_files:
            try:
                module_node = self.analyze_file(str(file_path))
                code_graph.nodes[module_node.id] = module_node
                
                # Abhängigkeiten analysieren
                dependencies = self.analyze_dependencies(str(file_path))
                for dep in dependencies:
                    code_graph.edges.append((module_node.id, dep, "imports"))
                    
            except Exception as e:
                print(f"Warning: Could not analyze {file_path}: {e}")
                continue
        
        # Abstraktionsebenen identifizieren
        code_graph.abstraction_layers = self._identify_abstraction_layers(code_graph)
        
        # Metadaten
        code_graph.metadata = {
            "total_files": len(python_files),
            "total_nodes": len(code_graph.nodes),
            "total_edges": len(code_graph.edges),
            "analyzed_at": str(Path(__file__).stat().st_mtime)
        }
        
        return code_graph

    def _identify_abstraction_layers(self, code_graph: CodeGraph) -> List[AbstractionLayer]:
        """Identifiziert Abstraktionsebenen basierend auf Code-Struktur"""
        layers = []
        
        # Layer 0: Low-level Utilities und Helper
        layer_0 = AbstractionLayer(
            level=0,
            name="Utilities & Helpers",
            description="Low-level Funktionen und Hilfsklassen"
        )
        
        # Layer 1: Data Models und DTOs
        layer_1 = AbstractionLayer(
            level=1,
            name="Data Models",
            description="Datenstrukturen und Data Transfer Objects"
        )
        
        # Layer 2: Service Layer
        layer_2 = AbstractionLayer(
            level=2,
            name="Services",
            description="Business-Logik und Service-Klassen"
        )
        
        # Layer 3: Agent Layer
        layer_3 = AbstractionLayer(
            level=3,
            name="Agents",
            description="AI-Agenten und spezialisierte Prozessoren"
        )
        
        # Layer 4: Orchestrator Layer
        layer_4 = AbstractionLayer(
            level=4,
            name="Orchestrators",
            description="Koordinierung und High-Level-Steuerung"
        )
        
        # Nodes basierend auf Namen und Pfaden zuordnen
        for node_id, node in code_graph.nodes.items():
            if "util" in node.name.lower() or "helper" in node.name.lower():
                layer_0.nodes.append(node_id)
            elif "model" in node.name.lower() or "dto" in node.name.lower() or "data" in node.name.lower():
                layer_1.nodes.append(node_id)
            elif "service" in node.name.lower():
                layer_2.nodes.append(node_id)
            elif "agent" in node.name.lower():
                layer_3.nodes.append(node_id)
            elif "orchestrator" in node.name.lower():
                layer_4.nodes.append(node_id)
        
        layers.extend([layer_0, layer_1, layer_2, layer_3, layer_4])
        
        # Leere Layer entfernen
        return [layer for layer in layers if layer.nodes]

    def query_code_structure(self, query: str) -> Dict[str, Any]:
        """Beantwortet Fragen über die Code-Struktur"""
        # Graph erstellen wenn nicht vorhanden
        if not self._code_graph_cache.get("main"):
            self._code_graph_cache["main"] = self.build_code_graph()
        
        graph = self._code_graph_cache["main"]
        
        # Einfache Pattern-Matching Queries
        if "class" in query.lower() and "count" in query.lower():
            class_count = sum(1 for node in graph.nodes.values() if node.type == "class")
            return {"answer": f"Found {class_count} classes in the codebase"}
        
        elif "function" in query.lower() and "count" in query.lower():
            func_count = sum(1 for node in graph.nodes.values() if node.type == "function")
            return {"answer": f"Found {func_count} functions in the codebase"}
        
        elif "abstraction" in query.lower():
            layers_info = [
                {"level": layer.level, "name": layer.name, "nodes": len(layer.nodes)}
                for layer in graph.abstraction_layers
            ]
            return {"answer": "Abstraction layers found", "layers": layers_info}
        
        else:
            # Für komplexere Queries LLM nutzen
            system_prompt = "You are a code architecture expert. Answer questions about code structure based on the provided graph information."
            graph_summary = self._graph_to_summary(graph)
            
            response = self.llm_client.get_json_response(
                system_prompt=system_prompt,
                user_prompt=f"Question: {query}\n\nCode Graph Summary:\n{graph_summary}"
            )
            
            if response.get('success'):
                return response['content']
            else:
                return {"answer": "Could not process query with LLM", "error": response.get('error')}

    def _graph_to_summary(self, graph: CodeGraph) -> str:
        """Konvertiert Graph in textuelle Zusammenfassung für LLM"""
        summary = f"Code Graph Analysis:\n"
        summary += f"- Total Files: {graph.metadata.get('total_files', 0)}\n"
        summary += f"- Total Nodes: {graph.metadata.get('total_nodes', 0)}\n"
        summary += f"- Total Edges: {graph.metadata.get('total_edges', 0)}\n\n"
        
        summary += "Abstraction Layers:\n"
        for layer in graph.abstraction_layers:
            summary += f"- Level {layer.level}: {layer.name} ({len(layer.nodes)} nodes)\n"
        
        return summary


if __name__ == "__main__":
    print("--- 🔍 CodeAnalysisAgent Standalone Health Check ---")
    try:
        agent = CodeAnalysisAgent()
        
        # Test: Einzelne Datei analysieren
        print("Testing single file analysis...")
        test_file = __file__
        node = agent.analyze_file(test_file)
        print(f"✅ Analyzed {test_file}")
        print(f"   Node: {node.name} ({node.type})")
        print(f"   Dependencies: {len(node.dependencies)}")
        
        # Test: Abhängigkeiten analysieren
        print("\nTesting dependency analysis...")
        deps = agent.analyze_dependencies(test_file)
        print(f"✅ Found {len(deps)} dependencies")
        
        # Test: Code-Graph erstellen
        print("\nTesting code graph creation...")
        graph = agent.build_code_graph(directory=str(Path(__file__).parent))
        print(f"✅ Created graph with {len(graph.nodes)} nodes and {len(graph.edges)} edges")
        print(f"   Abstraction layers: {len(graph.abstraction_layers)}")
        
        # Test: Query
        print("\nTesting code structure query...")
        result = agent.query_code_structure("How many classes are there?")
        print(f"✅ Query result: {result.get('answer', 'No answer')}")
        
        print("\n✅ All tests passed!")
        
    except Exception as e:
        print(f"🔴 FAILED: {e}")
        import traceback
        traceback.print_exc()
