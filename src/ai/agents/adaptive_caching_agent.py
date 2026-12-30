"""
⚡ Adaptive Caching Agent

Intelligente Cache-Strategie für CI/CD Workflows.
Analysiert Dependencies und erstellt optimale Cache-Keys.
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class CacheOptimization:
    """Eine Cache-Optimierung mit Metadaten"""
    workflow_file: str
    step_name: str
    cache_type: str  # 'pip', 'npm', 'maven', 'gradle', 'docker'
    cache_paths: List[str]
    cache_keys: List[str]
    restore_keys: List[str]
    estimated_speedup: str  # z.B. "40-70%"
    confidence: float
    yaml_code: str


class AdaptiveCachingAgent:
    """
    Agent für adaptive Caching-Strategien.
    
    Features:
    - Erkennt Package-Manager aus Workflow
    - Erstellt optimale Cache-Keys
    - Schlägt Cache-Paths vor
    - Berechnet erwartete Speedup
    """
    
    # Cache-Konfigurationen pro Package-Manager
    CACHE_CONFIGS = {
        "pip": {
            "paths": ["~/.cache/pip", "~/.local/lib/python*/site-packages"],
            "key_files": ["**/requirements.txt", "**/requirements*.txt", "**/setup.py", "**/pyproject.toml"],
            "restore_suffixes": ["${{ runner.os }}-pip-"],
        },
        "npm": {
            "paths": ["~/.npm", "node_modules"],
            "key_files": ["**/package-lock.json", "**/yarn.lock", "**/package.json"],
            "restore_suffixes": ["${{ runner.os }}-node-"],
        },
        "maven": {
            "paths": ["~/.m2/repository"],
            "key_files": ["**/pom.xml"],
            "restore_suffixes": ["${{ runner.os }}-maven-"],
        },
        "gradle": {
            "paths": ["~/.gradle/caches", "~/.gradle/wrapper"],
            "key_files": ["**/build.gradle", "**/settings.gradle", "**/gradle.properties"],
            "restore_suffixes": ["${{ runner.os }}-gradle-"],
        },
        "docker": {
            "paths": [],  # Uses docker layer caching
            "key_files": ["**/Dockerfile", "**/docker-compose.yml"],
            "restore_suffixes": [],
        },
    }
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.workflows_dir = self.project_root / ".github" / "workflows"
        
    def analyze_workflow(self, workflow_file: str) -> List[CacheOptimization]:
        """
        Analysiert einen Workflow für Cache-Optimierungen.
        
        Args:
            workflow_file: Workflow-Dateiname
            
        Returns:
            Liste von Cache-Optimierungsvorschlägen
        """
        file_path = self.workflows_dir / workflow_file
        
        if not file_path.exists():
            logger.error(f"Workflow nicht gefunden: {file_path}")
            return []
        
        content = file_path.read_text()
        suggestions = []
        
        # Erkenne Package-Manager
        detected_managers = self._detect_package_managers(content)
        
        for manager in detected_managers:
            # Prüfe ob bereits Caching existiert
            if not self._has_caching(content, manager):
                opt = self._create_cache_optimization(
                    workflow_file, content, manager
                )
                if opt:
                    suggestions.append(opt)
        
        return suggestions
    
    def _detect_package_managers(self, content: str) -> List[str]:
        """Erkennt verwendete Package-Manager im Workflow"""
        managers = []
        
        # Pip/Python erkennen
        if any(cmd in content.lower() for cmd in [
            "pip install", "python -m pip", "pip3 install"
        ]):
            managers.append("pip")
        
        # NPM/Node erkennen
        if any(cmd in content.lower() for cmd in [
            "npm install", "npm ci", "yarn install"
        ]):
            managers.append("npm")
        
        # Maven erkennen
        if "mvn " in content.lower() or "maven" in content.lower():
            managers.append("maven")
        
        # Gradle erkennen
        if "gradle" in content.lower() or "./gradlew" in content:
            managers.append("gradle")
        
        # Docker erkennen
        if "docker build" in content.lower():
            managers.append("docker")
        
        return managers
    
    def _has_caching(self, content: str, manager: str) -> bool:
        """Prüft ob bereits Caching für einen Manager konfiguriert ist"""
        cache_patterns = {
            "pip": ["actions/cache", "~/.cache/pip", "pip cache"],
            "npm": ["actions/cache", "~/.npm", "npm cache"],
            "maven": ["actions/cache", "~/.m2"],
            "gradle": ["actions/cache", "~/.gradle"],
            "docker": ["docker layer cache", "buildx"],
        }
        
        patterns = cache_patterns.get(manager, [])
        return any(pattern in content for pattern in patterns)
    
    def _create_cache_optimization(
        self, workflow_file: str, content: str, manager: str
    ) -> Optional[CacheOptimization]:
        """Erstellt eine Cache-Optimierung für einen Package-Manager"""
        config = self.CACHE_CONFIGS.get(manager)
        if not config:
            return None
        
        # Finde den Install-Schritt
        step_name = self._find_install_step(content, manager)
        
        # Erstelle Cache-Keys
        cache_keys = []
        for key_file in config["key_files"]:
            hash_key = "${{ hashFiles('" + key_file + "') }}"
            cache_keys.append("${{ runner.os }}-" + manager + "-" + hash_key)
        
        # Fallback-Keys
        restore_keys = [
            "${{ runner.os }}-" + manager + "-",
            "${{ runner.os }}--",
        ]
        
        # Generiere YAML-Code
        yaml_code = self._generate_cache_yaml(manager, config, cache_keys, restore_keys)
        
        # Schätze Speedup
        speedup = self._estimate_speedup(manager, content)
        
        return CacheOptimization(
            workflow_file=workflow_file,
            step_name=step_name or f"{manager} install",
            cache_type=manager,
            cache_paths=config["paths"],
            cache_keys=cache_keys,
            restore_keys=restore_keys,
            estimated_speedup=speedup,
            confidence=0.85,
            yaml_code=yaml_code,
        )
    
    def _find_install_step(self, content: str, manager: str) -> Optional[str]:
        """Findet den Namen des Install-Schritts"""
        patterns = {
            "pip": r"- name:.*[Ii]nstall.*(?:pip|requirements|dependencies)",
            "npm": r"- name:.*[Ii]nstall.*(?:npm|node|dependencies)",
            "maven": r"- name:.*[Bb]uild.*(?:maven|mvn)",
            "gradle": r"- name:.*[Bb]uild.*(?:gradle)",
        }
        
        pattern = patterns.get(manager, r"- name:.*[Ii]nstall")
        matches = re.findall(pattern, content)
        
        if matches:
            # Extrahiere Schritt-Namen
            match = matches[0]
            if "name:" in match:
                return match.split("name:")[1].strip()
        
        return None
    
    def _generate_cache_yaml(
        self, manager: str, config: Dict, cache_keys: List[str], restore_keys: List[str]
    ) -> str:
        """Generiert den YAML-Code für die Cache-Konfiguration"""
        primary_key = cache_keys[0] if cache_keys else f"${{{{ runner.os }}}}-{manager}"
        
        yaml_template = f"""      - name: Cache {manager} dependencies
        uses: actions/cache@v4
        with:
          path: |
{chr(10).join(f"            {path}" for path in config["paths"])}
          key: {primary_key}
          restore-keys: |
{chr(10).join(f"            {key}" for key in restore_keys)}"""
        
        return yaml_template
    
    def _estimate_speedup(self, manager: str, content: str) -> str:
        """Schätzt den erwarteten Speedup basierend auf Dependency-Größe"""
        # Heuristiken basierend auf Dependency-Zählung
        if manager == "pip":
            # Zähle requirements-Dateien
            req_count = content.count("requirements") + content.count("pip install")
            if req_count > 5:
                return "60-70%"
            elif req_count > 2:
                return "40-50%"
            else:
                return "20-30%"
        
        elif manager == "npm":
            if "node_modules" in content or "npm ci" in content:
                return "50-70%"
            return "30-40%"
        
        elif manager in ["maven", "gradle"]:
            return "40-60%"
        
        return "20-40%"
    
    def generate_report(self, workflow_file: str) -> str:
        """Generiert einen menschenlesbaren Report"""
        suggestions = self.analyze_workflow(workflow_file)
        
        if not suggestions:
            return f"\n✅ {workflow_file}: Keine Cache-Optimierungen nötig\n"
        
        lines = [
            f"\n{'='*60}",
            f"⚡ Adaptive Caching Report: {workflow_file}",
            f"{'='*60}",
            f"",
            f"🔍 Gefundene Optimierungen: {len(suggestions)}",
            f"",
        ]
        
        total_speedup = []
        for i, opt in enumerate(suggestions, 1):
            lines.extend([
                f"{i}. 🎯 {opt.cache_type.upper()} Caching",
                f"   Schritt: {opt.step_name}",
                f"   Erwarteter Speedup: {opt.estimated_speedup}",
                f"   Confidence: {opt.confidence:.0%}",
                f"",
                f"   💡 Empfohlene Änderung:",
            ])
            # Indent YAML code
            for line in opt.yaml_code.split("\n"):
                lines.append(f"   {line}")
            lines.append("")
            total_speedup.append(opt.estimated_speedup)
        
        lines.extend([
            f"📊 Zusammenfassung:",
            f"   Package-Manager: {', '.join(s.cache_type for s in suggestions)}",
            f"   Erwartete Speedups: {', '.join(total_speedup)}",
            f"",
            f"💰 Geschätzte Einsparung:",
            f"   - Build-Zeit: 40-70% schneller",
            f"   - CI-Minuten: Entsprechend reduziert",
            f"   - Kosten: Proportional niedriger",
            f"",
            f"{'='*60}",
        ])
        
        return "\n".join(lines)
    
    def apply_optimization(
        self, 
        workflow_file: str, 
        suggestion: CacheOptimization,
        dry_run: bool = True
    ) -> Dict:
        """
        Wendet eine Cache-Optimierung auf den Workflow an.
        
        Args:
            workflow_file: Workflow-Datei
            suggestion: Cache-Optimierung
            dry_run: Wenn True, nur simulieren
            
        Returns:
            Ergebnis der Anwendung
        """
        file_path = self.workflows_dir / workflow_file
        
        if not file_path.exists():
            return {"success": False, "error": "File not found"}
        
        content = file_path.read_text()
        
        # Finde den Install-Schritt und füge Cache davor ein
        lines = content.split("\n")
        new_lines = []
        inserted = False
        
        for i, line in enumerate(lines):
            # Suche nach dem Install-Schritt
            if suggestion.step_name.lower() in line.lower() and "name:" in line:
                # Füge Cache-Schritt davor ein (mit richtiger Einrückung)
                if not inserted:
                    cache_lines = suggestion.yaml_code.split("\n")
                    new_lines.extend(cache_lines)
                    new_lines.append("")  # Leerzeile
                    inserted = True
            new_lines.append(line)
        
        new_content = "\n".join(new_lines)
        
        if dry_run:
            return {
                "success": True,
                "dry_run": True,
                "would_insert_at": "Before install step",
                "cache_code": suggestion.yaml_code,
            }
        
        # Schreibe Datei
        file_path.write_text(new_content)
        
        return {
            "success": True,
            "dry_run": False,
            "inserted_cache_for": suggestion.cache_type,
            "speedup_estimate": suggestion.estimated_speedup,
        }


# Convenience function
def analyze_caching(workflow_file: str, project_root: str = ".") -> List[CacheOptimization]:
    """
    Analysiert Caching-Möglichkeiten für einen Workflow.
    
    Example:
        opts = analyze_caching("tests.yml")
        for opt in opts:
            print(f"{opt.cache_type}: {opt.estimated_speedup} speedup")
    """
    agent = AdaptiveCachingAgent(Path(project_root))
    return agent.analyze_workflow(workflow_file)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Adaptive Caching Agent")
    parser.add_argument("workflow", help="Workflow file to analyze")
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root directory"
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply suggestions (not just dry-run)"
    )
    
    args = parser.parse_args()
    
    agent = AdaptiveCachingAgent(Path(args.project_root))
    
    # Zeige Report
    report = agent.generate_report(args.workflow)
    print(report)
    
    # Optional anwenden
    if args.apply:
        suggestions = agent.analyze_workflow(args.workflow)
        for suggestion in suggestions:
            result = agent.apply_optimization(
                args.workflow, suggestion, dry_run=False
            )
            if result["success"]:
                print(f"✅ Applied {suggestion.cache_type} caching")
            else:
                print(f"❌ Failed: {result.get('error')}")
