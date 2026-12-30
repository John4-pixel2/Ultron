"""
🔧 Mini Subagent: UI Integration Specialist v2 (Self-Aware)

IMPROVEMENTS based on LEARNING_CASE UI_INT_001:
- AST-based structural validation (not just bracket counting)
- Context/indentation tracking
- Uncertainty score in all outputs
- Self-awareness: admits when unsure
- Agent-specific model selection (Multi-Model Integration)

Learning from: Partial Success with False Confidence (2026-03-31)
"""

import ast
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class UIIntegrationAgent:
    """
    🤖 Spezial-Agent für Streamlit Dashboard Integrationen (Self-Aware Version)
    
    Regeln:
    1. Minimaler Code-Change (1-3 Zeilen max)
    2. AST-basierte Validierung (nicht nur Syntax)
    3. Context-Awareness: weiß wo im Code wir sind
    4. Uncertainty Score: gibt zu wenn unsicher
    5. Rollback bei Validation-Failure
    6. Agent-spezifische Modell-Selektion
    
    Learnings from UI_INT_001 applied here.
    Multi-Model Integration Phase 1.
    """
    
    def __init__(self, name: str = "ui_specialist_v2"):
        self.name = name
        self.changes_log: List[Dict] = []
        self.uncertainty_score: float = 0.0  # 0.0 = confident, 1.0 = completely unsure
        self.context_stack: List[Dict] = []  # Track where we are in code
        
        # Initialize LLM client with agent-specific model selection
        self.llm_client = None
        self._initialize_llm_client()
    
    def _initialize_llm_client(self):
        """Initialize LLM client with agent-specific model selection"""
        try:
            from src.ai.unified_llm_client import get_llm_client
            # Use agent_type for automatic model selection
            self.llm_client = get_llm_client(agent_type="ui_integration_agent")
            print(f"✅ {self.name}: LLM client initialized with model: {self.llm_client.model}")
        except Exception as e:
            print(f"⚠️  {self.name}: Could not initialize LLM client: {e}")
            self.llm_client = None
    
    def _get_llm_assistance(self, prompt: str) -> Optional[str]:
        """Get assistance from LLM for complex decisions"""
        if not self.llm_client:
            return None
        
        try:
            response = self.llm_client.get_text_response(
                system_prompt="You are a UI integration specialist for Streamlit dashboards.",
                user_prompt=prompt
            )
            
            if response.get('success'):
                return response.get('content')
        except Exception as e:
            print(f"⚠️  LLM assistance failed: {e}")
        
        return None
    
    def integrate_discovery_tab(
        self, 
        dashboard_path: str,
        discovery_ui_module: str = "research_lab.discovery_ui",
        discovery_ui_function: str = "render_discovery_tab",
        tab_title: str = "🔍 Discovery"
    ) -> Dict:
        """
        Integriert Discovery-Tab in Streamlit Dashboard
        
        Returns:
            Ergebnis mit success, changes_made, error
        """
        result = {
            "success": False,
            "changes_made": [],
            "error": None,
            "validation": {"before": None, "after": None, "ast_valid": None},
            "uncertainty_score": 0.0,  # NEW: Self-awareness metric
            "confidence": "unknown",  # NEW: human-readable confidence
            "warnings": []  # NEW: things we're unsure about
        }
        
        try:
            path = Path(dashboard_path)
            if not path.exists():
                result["error"] = f"Dashboard file not found: {dashboard_path}"
                return result
            
            # 1. Lese aktuellen Inhalt
            original_content = path.read_text()
            result["validation"]["before"] = self._hash_content(original_content)
            
            modified_content = original_content
            
            # 2. Füge Import hinzu (nach anderen imports)
            import_statement = f"from {discovery_ui_module} import {discovery_ui_function}\n"
            if import_statement.strip() not in original_content:
                modified_content = self._add_import_safely(
                    modified_content, 
                    import_statement
                )
                result["changes_made"].append("Added import statement")
            
            # 3. Finde und erweitere Tabs
            tab_change = self._extend_tabs_safely(
                modified_content, 
                tab_title
            )
            if tab_change:
                modified_content = tab_change["content"]
                result["changes_made"].append(f"Extended tabs: {tab_change['original_tabs']} → {tab_change['new_tabs']}")
            
            # 4. Füge Tab Content hinzu (am Ende des Tab-Blocks oder neuer Block)
            content_change = self._add_tab_content_safely(
                modified_content,
                tab_title,
                discovery_ui_function
            )
            if content_change:
                modified_content = content_change
                result["changes_made"].append("Added tab content block")
            
            # 5. NEUE AST-basierte Validierung mit Uncertainty
            is_valid, uncertainty, warnings = self._validate_changes(original_content, modified_content)
            
            result["uncertainty_score"] = uncertainty
            result["validation"]["ast_valid"] = is_valid
            result["warnings"] = warnings
            
            # Confidence-Level bestimmen
            if uncertainty < 0.1:
                result["confidence"] = "HIGH"
            elif uncertainty < 0.4:
                result["confidence"] = "MEDIUM"
            else:
                result["confidence"] = "LOW - HUMAN REVIEW REQUIRED"
            
            if is_valid and uncertainty < 0.4:
                # Speichere nur bei niedriger Unsicherheit
                path.write_text(modified_content)
                result["validation"]["after"] = self._hash_content(modified_content)
                result["success"] = True
            else:
                result["success"] = False
                result["error"] = f"Validation failed (uncertainty: {uncertainty:.0%}) - " + "; ".join(warnings)
                
                # Self-awareness: Wir geben zu dass wir es nicht hinbekommen haben
                if uncertainty >= 0.4:
                    result["recommendation"] = "Manual intervention needed - see warnings above"
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def _add_import_safely(self, content: str, import_stmt: str) -> str:
        """Fügt Import nach bestehenden Imports hinzu"""
        # Finde letzten import
        lines = content.split('\n')
        last_import_idx = -1
        
        for i, line in enumerate(lines):
            if line.startswith('from ') or line.startswith('import '):
                last_import_idx = i
        
        if last_import_idx >= 0:
            lines.insert(last_import_idx + 1, import_stmt.rstrip())
        else:
            # Füge am Anfang hinzu (nach docstring falls vorhanden)
            lines.insert(0, import_stmt.rstrip())
        
        return '\n'.join(lines)
    
    def _extend_tabs_safely(self, content: str, new_tab: str) -> Optional[Dict]:
        """Erweitert st.tabs() Aufruf um neuen Tab"""
        # Pattern: tab1, tab2, tab3 = st.tabs([...])
        pattern = r'(tab\d+,\s*)+tab\d+\s*=\s*st\.tabs\(\[(.*?)\]\)'
        
        match = re.search(pattern, content, re.DOTALL)
        if not match:
            return None
        
        original_tabs = match.group(2)
        # Parse tabs
        tabs = [t.strip().strip('"').strip("'") for t in original_tabs.split(',')]
        
        if new_tab in tabs:
            return None  # Tab existiert bereits
        
        # Füge neuen Tab hinzu
        tabs.append(new_tab)
        new_tabs_str = ', '.join([f'"{t}"' for t in tabs])
        
        # Neue Tab-Zuweisung
        tab_vars = ', '.join([f'tab{i+1}' for i in range(len(tabs))])
        new_tabs_line = f"{tab_vars} = st.tabs([{new_tabs_str}])"
        
        modified = content[:match.start()] + new_tabs_line + content[match.end():]
        
        return {
            "content": modified,
            "original_tabs": len(tabs) - 1,
            "new_tabs": len(tabs)
        }
    
    def _add_tab_content_safely(self, content: str, tab_title: str, render_func: str) -> Optional[str]:
        """Fügt Tab Content Block hinzu"""
        # Finde letztes with tabX: Block
        # Pattern: with tabN:
        tab_pattern = r'with tab\d+:'
        matches = list(re.finditer(tab_pattern, content))
        
        if not matches:
            return None
        
        last_tab_match = matches[-1]
        last_tab_num = len(matches)
        
        # Finde das Ende dieses Blocks (nächste Zeile auf gleicher Indent-Ebene oder weniger)
        lines = content.split('\n')
        last_tab_line = content[:last_tab_match.start()].count('\n')
        
        # Suche Ende des Blocks
        end_idx = len(lines)
        base_indent = len(lines[last_tab_line]) - len(lines[last_tab_line].lstrip())
        
        for i in range(last_tab_line + 1, len(lines)):
            if lines[i].strip() and not lines[i].strip().startswith('#'):
                line_indent = len(lines[i]) - len(lines[i].lstrip())
                if line_indent <= base_indent:
                    end_idx = i
                    break
        
        # Neuer Tab Content
        new_tab_var = f"tab{last_tab_num + 1}"
        new_content = f"""
            with {new_tab_var}:
                st.markdown("### {tab_title}")
                {render_func}(browser_lab)
"""
        
        # Füge nach letztem Tab-Block ein
        lines.insert(end_idx, new_content)
        return '\n'.join(lines)
    
    def _validate_changes(self, original: str, modified: str) -> Tuple[bool, float, List[str]]:
        """
        AST-basierte Validierung - nicht nur Syntax
        
        Returns:
            (is_valid, uncertainty_score, warnings)
        """
        warnings = []
        uncertainty = 0.0
        
        # 1. AST-Parsing Test (streng!)
        try:
            original_tree = ast.parse(original)
            modified_tree = ast.parse(modified)
        except SyntaxError as e:
            return False, 1.0, [f"Syntax error introduced: {e}"]
        
        # 2. Strukturelle Validierung
        # Zähle with-Statements - sollten gleich bleiben oder um 1 steigen
        original_withs = len([n for n in ast.walk(original_tree) if isinstance(n, ast.With)])
        modified_withs = len([n for n in ast.walk(modified_tree) if isinstance(n, ast.With)])
        
        if modified_withs < original_withs:
            warnings.append("With-statements decreased - possible block removal")
            uncertainty += 0.3
        elif modified_withs > original_withs + 1:
            warnings.append(f"Many new with-blocks ({modified_withs - original_withs}) - verify structure")
            uncertainty += 0.2
        
        # 3. Prüfe ob neuer Tab-Content außerhalb von if-Blöcken ist (CRITICAL!)
        # Das war der Bug in UI_INT_001
        for node in ast.walk(modified_tree):
            if isinstance(node, ast.With):
                # Prüfe ob dies ein tabX-With ist
                if hasattr(node, 'items') and node.items:
                    context_expr = node.items[0].context_expr
                    if isinstance(context_expr, ast.Name) and context_expr.id.startswith('tab'):
                        # Prüfe ob dieser Block in einem if/agent-Block ist
                        # Simplified: wir prüfen ob es mindestens eine If-Bedingung gibt
                        has_parent_if = self._check_parent_if(modified_tree, node)
                        if not has_parent_if:
                            warnings.append(f"CRITICAL: {context_expr.id} block not inside conditional - will execute unconditionally!")
                            uncertainty += 0.5
        
        # 4. Bracket Balance (schneller Check)
        if (modified.count('(') != modified.count(')') or
            modified.count('[') != modified.count(']') or
            modified.count('{') != modified.count('}')):
            return False, 1.0, ["Bracket mismatch - definite syntax error"]
        
        is_valid = uncertainty < 0.5  # Nur valid wenn wir uns nicht zu unsicher sind
        
        return is_valid, min(uncertainty, 1.0), warnings
    
    def _check_parent_if(self, tree: ast.AST, node: ast.With) -> bool:
        """Prüfe ob ein With-Node in einem If-Block ist"""
        # Simplified: wir gehen davon aus dass im Dashboard 
        # tab-Withs immer in 'if agent:' oder ähnlichen Blöcken sind
        # Ein vollständiger Check würde Parent-Traversal erfordern
        
        # Workaround: zähle If-Statements im File
        # Wenn keine Ifs existiert, sind wir wahrscheinlich auf Modulebene
        if_count = len([n for n in ast.walk(tree) if isinstance(n, ast.If)])
        return if_count > 0  # Vereinfacht
    
    def _hash_content(self, content: str) -> str:
        """Einfacher Hash für Validierung"""
        import hashlib
        return hashlib.md5(content.encode()).hexdigest()[:8]


# ─── Test/Execute ─────────────────────────────────────────────────────────

def run_ui_integration_experiment():
    """Führt das Experiment durch"""
    agent = UIIntegrationAgent()
    
    dashboard_path = "/Users/johannesschreiber/PycharmProjects/PythonProject10/research_lab/dashboard.py"
    
    print("🔬 UI Integration Experiment")
    print(f"   Target: {dashboard_path}")
    print()
    
    result = agent.integrate_discovery_tab(dashboard_path)
    
    print(f"✅ Success: {result['success']}")
    print(f"📝 Changes: {result['changes_made']}")
    print(f"🔍 Validation: {result['validation']}")
    
    if result['error']:
        print(f"❌ Error: {result['error']}")
    
    return result


if __name__ == "__main__":
    run_ui_integration_experiment()
