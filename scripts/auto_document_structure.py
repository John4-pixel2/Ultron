#!/usr/bin/env python3
"""
Automatische Struktur-Dokumentation für das Projekt.
Verhindert Fehlannahmen über die Projektstruktur durch regelmäßige Updates.
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import subprocess

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StructureDocumenter:
    """Dokumentiert die Projektstruktur automatisch."""
    
    def __init__(self, project_root: Path = None):
        if project_root is None:
            # Automatisch das Git-Root finden
            project_root = self._find_git_root()
        self.project_root = Path(project_root).resolve()
        self.output_file = self.project_root / "PROJECT_STRUCTURE_CURRENT.md"
        self.cache_file = self.project_root / ".structure_cache.json"
    
    def _find_git_root(self) -> Path:
        """Findet das Git-Root-Verzeichnis automatisch."""
        current_path = Path(__file__).resolve()
        while current_path.parent != current_path:
            if (current_path / ".git").exists():
                return current_path
            current_path = current_path.parent
        # Fallback: Parent des Skript-Verzeichnisses
        return Path(__file__).parent.parent.resolve()
        
    def get_directory_structure(self, path: Path, max_depth: int = 2) -> Dict:
        """Erstellt eine rekursive Verzeichnisstruktur."""
        if path.is_file():
            return {"name": path.name, "type": "file", "size": path.stat().st_size}
        
        if max_depth <= 0:
            return {"name": path.name, "type": "directory", "truncated": True}
        
        children = []
        try:
            for item in sorted(path.iterdir()):
                # Skip hidden directories and common exclusions
                if item.name.startswith('.') and item.name not in ['.env', '.gitignore']:
                    continue
                if item.name in ['__pycache__', 'node_modules', '.git', 'venv', '.venv']:
                    continue
                
                children.append(self.get_directory_structure(item, max_depth - 1))
        except PermissionError:
            pass
            
        return {
            "name": path.name,
            "type": "directory",
            "children": children
        }
    
    def count_files_by_type(self, path: Path) -> Dict[str, int]:
        """Zählt Dateien nach Typ."""
        counts = {}
        for ext in ['*.py', '*.md', '*.json', '*.sql', '*.yml', '*.yaml']:
            matches = list(path.rglob(ext))
            ext_name = ext.replace('*', '').replace('.', '').upper()
            counts[ext_name] = len(matches)
        return counts
    
    def get_key_components(self) -> Dict[str, List[str]]:
        """Identifiziert Schlüsselkomponenten und ihre Positionen."""
        components = {
            "Orchestrator": [],
            "CodeMapper": [],
            "Banking": [],
            "AI_University": [],
            "Agents": [],
            "Dashboard": []
        }
        
        # Orchestrator
        for path in self.project_root.rglob("*orchestrator*.py"):
            if path.is_file():
                components["Orchestrator"].append(str(path.relative_to(self.project_root)))
        
        # CodeMapper
        for path in self.project_root.rglob("*code*mapper*.py"):
            if path.is_file():
                components["CodeMapper"].append(str(path.relative_to(self.project_root)))
        
        # Banking
        for path in self.project_root.rglob("*banking*.py"):
            if path.is_file():
                components["Banking"].append(str(path.relative_to(self.project_root)))
        
        # AI University
        for path in self.project_root.rglob("*university*.py"):
            if path.is_file():
                components["AI_University"].append(str(path.relative_to(self.project_root)))
        
        # Agents
        agents_dir = self.project_root / "src" / "ai" / "agents"
        if agents_dir.exists():
            components["Agents"] = [str(p.relative_to(self.project_root)) for p in agents_dir.glob("*.py")]
        
        # Dashboard
        for path in self.project_root.rglob("*dashboard*.py"):
            if path.is_file():
                components["Dashboard"].append(str(path.relative_to(self.project_root)))
        
        return components
    
    def generate_markdown(self) -> str:
        """Generiert die Markdown-Dokumentation."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        md = f"""# Aktuelle Projektstruktur
**Letztes Update:** {timestamp}
**Automatisch generiert von:** `scripts/auto_document_structure.py`

## Übersicht

Dieses Dokument wird automatisch generiert, um Fehlannahmen über die Projektstruktur zu vermeiden.
Es zeigt die aktuelle Position aller wichtigen Komponenten.

## Schlüsselkomponenten

"""
        
        components = self.get_key_components()
        for category, paths in components.items():
            if paths:
                md += f"### {category}\n\n"
                for path in paths[:10]:  # Limit to 10 per category
                    md += f"- `{path}`\n"
                if len(paths) > 10:
                    md += f"- ... und {len(paths) - 10} weitere\n"
                md += "\n"
        
        md += """## Hauptverzeichnisse

### src/ (Hauptquellcode)
"""
        
        src_structure = self.get_directory_structure(self.project_root / "src", max_depth=1)
        md += self._dict_to_markdown(src_structure, indent=0)
        
        md += """
### core/ (Core-Infrastruktur)
"""
        
        core_structure = self.get_directory_structure(self.project_root / "core", max_depth=1)
        md += self._dict_to_markdown(core_structure, indent=0)
        
        md += """
### swarm/ (Swarm-Koordination)
"""
        
        swarm_structure = self.get_directory_structure(self.project_root / "swarm", max_depth=1)
        md += self._dict_to_markdown(swarm_structure, indent=0)
        
        md += f"""
## Dateistatistiken

"""
        
        file_counts = self.count_files_by_type(self.project_root)
        for ext, count in sorted(file_counts.items()):
            md += f"- **.{ext.lower()}**: {count} Dateien\n"
        
        md += """
## Wichtige Dateien

- `ARCHITECTURE.md` - System-Architektur
- `AGENTS.md` - Agent-Konfiguration
- `README.md` - Projekt-Übersicht
- `.codemap_cache.json` - CodeMapper Cache (89MB)
- `scripts/test_code_mapper.py` - CodeMapper Test-Skript

## Automatische Updates

Dieses Dokument wird bei Bedarf neu generiert mit:
```bash
python scripts/auto_document_structure.py
```

Für regelmäßige Updates kann dies als Git-Hook oder CI-Step hinzugefügt werden.
"""
        
        return md
    
    def _dict_to_markdown(self, data: Dict, indent: int = 0) -> str:
        """Konvertiert Dict zu Markdown mit Einrückung."""
        prefix = "  " * indent
        md = ""
        
        if data.get("type") == "directory":
            md += f"{prefix}- **{data['name']}**/\n"
            for child in data.get("children", []):
                md += self._dict_to_markdown(child, indent + 1)
        elif data.get("type") == "file":
            size_kb = data.get("size", 0) / 1024
            md += f"{prefix}- `{data['name']}` ({size_kb:.1f} KB)\n"
        
        return md
    
    def save_documentation(self):
        """Speichert die Dokumentation."""
        md_content = self.generate_markdown()
        
        with open(self.output_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        # Save cache for comparison
        cache_data = {
            "timestamp": datetime.now().isoformat(),
            "components": self.get_key_components(),
            "file_counts": self.count_files_by_type(self.project_root)
        }
        
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, indent=2)
        
        logger.info(f"✅ Dokumentation gespeichert: {self.output_file}")
        logger.info(f"📦 Cache gespeichert: {self.cache_file}")
        
        return self.output_file

def main():
    """Hauptfunktion."""
    # Akzeptiert optionales project_root Argument
    import sys
    if len(sys.argv) > 1:
        project_root = Path(sys.argv[1])
    else:
        project_root = None  # Automatisch finden
    
    documenter = StructureDocumenter(project_root)
    output_file = documenter.save_documentation()
    
    print(f"\n📄 Projektstruktur dokumentiert: {output_file}")
    print(f"📁 Projekt-Root: {documenter.project_root}")
    print("💡 Tipp: Füge dies zu deinem pre-commit Hook hinzu für automatische Updates")
    print("   Oder führe aus beliebigem Verzeichnis: python3 /absoluter/pfad/zum/skript/auto_document_structure.py")

if __name__ == "__main__":
    main()
