"""
🩹 WAVE AUTO-HEALING INTEGRATION

Verbindet Wave-Monitor mit Self-Healing Hub für automatische Fehlerbehebung.
"""

import asyncio
from pathlib import Path
from typing import Dict, List, Set, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class RepeatedError:
    """Ein wiederholter Fehler, der geheilt werden soll"""
    file_path: str
    line: int
    error_type: str
    error_message: str
    occurrence_count: int
    first_seen: datetime
    last_seen: datetime
    
    def to_dict(self) -> Dict:
        return {
            "file_path": self.file_path,
            "line": self.line,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "occurrence_count": self.occurrence_count,
            "first_seen": self.first_seen.isoformat(),
            "last_seen": self.last_seen.isoformat(),
        }


class WaveAutoHealer:
    """
    🩹 Automatische Heilung für wiederholte Wave-Monitor-Fehler
    
    Integriert mit:
    - SelfHealingHub (bestehend)
    - AutoHealingSystem (bestehend)
    - WaveSupervisorBridge (neu)
    """
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(".")
        self.error_history: Dict[str, RepeatedError] = {}
        self.repeated_error_threshold = 3  # Ab 3x = wiederholt
        self.auto_fix_enabled = True
        
        # Healing-Strategien
        self.fix_strategies = {
            "syntax_error": self._fix_syntax_error,
            "unterminated_string": self._fix_unterminated_string,
            "indentation_error": self._fix_indentation,
            "missing_import": self._fix_missing_import,
        }
    
    def analyze_wave_logs(self, logs: List[Dict]) -> List[RepeatedError]:
        """
        Analysiere Wave-Logs auf wiederholte Fehler
        
        Args:
            logs: Liste von WaveLogEntry-Dicts
            
        Returns:
            Liste von RepeatedError-Objekten
        """
        # Sammle alle Syntax-Errors
        syntax_errors = []
        for log in logs:
            analysis = log.get("metadata", {}).get("phase_results", {}).get("analysis", {})
            for issue in analysis.get("syntax_issues", []):
                error_key = f"{issue['file']}:{issue['line']}:{issue['error']}"
                syntax_errors.append({
                    "key": error_key,
                    "file": issue["file"],
                    "line": issue["line"],
                    "error": issue["error"],
                    "timestamp": log.get("timestamp"),
                })
        
        # Zähle Vorkommen
        error_counts = {}
        for err in syntax_errors:
            key = err["key"]
            if key not in error_counts:
                error_counts[key] = {
                    "file": err["file"],
                    "line": err["line"],
                    "error": err["error"],
                    "timestamps": [],
                }
            error_counts[key]["timestamps"].append(err["timestamp"])
        
        # Finde wiederholte (>= threshold)
        repeated = []
        for key, data in error_counts.items():
            if len(data["timestamps"]) >= self.repeated_error_threshold:
                repeated.append(RepeatedError(
                    file_path=data["file"],
                    line=data["line"],
                    error_type="syntax_error",
                    error_message=data["error"],
                    occurrence_count=len(data["timestamps"]),
                    first_seen=datetime.fromisoformat(data["timestamps"][0]),
                    last_seen=datetime.fromisoformat(data["timestamps"][-1]),
                ))
        
        return repeated
    
    def should_auto_fix(self, error: RepeatedError) -> bool:
        """Prüfe ob Auto-Fix sicher ist"""
        # Nur bei häufigen, bekannten Fehlertypen
        if error.occurrence_count < self.repeated_error_threshold:
            return False
        
        # Prüfe ob wir eine Strategie haben
        for error_pattern, strategy in self.fix_strategies.items():
            if error_pattern in error.error_type.lower() or error_pattern in error.error_message.lower():
                return True
        
        return False
    
    async def attempt_fix(self, error: RepeatedError) -> Dict:
        """
        Versuche automatische Fehlerbehebung
        
        Returns:
            Dict mit Fix-Status und Details
        """
        if not self.auto_fix_enabled:
            return {"success": False, "reason": "auto_fix_disabled"}
        
        # Finde passende Strategie
        strategy = None
        for pattern, strat in self.fix_strategies.items():
            if pattern in error.error_type.lower() or pattern in error.error_message.lower():
                strategy = strat
                break
        
        if not strategy:
            return {"success": False, "reason": "no_strategy_available"}
        
        # Führe Fix aus
        try:
            result = await strategy(error)
            return {
                "success": result.get("success", False),
                "fix_type": result.get("fix_type", "unknown"),
                "changes_made": result.get("changes", []),
                "backup_created": result.get("backup_path"),
            }
        except Exception as e:
            return {"success": False, "reason": f"fix_failed: {e}"}
    
    async def _fix_syntax_error(self, error: RepeatedError) -> Dict:
        """Generische Syntax-Fix-Strategie"""
        file_path = Path(error.file_path)
        
        if not file_path.exists():
            return {"success": False, "reason": "file_not_found"}
        
        # Lese Datei
        try:
            content = file_path.read_text()
            lines = content.split("\n")
        except Exception as e:
            return {"success": False, "reason": f"read_error: {e}"}
        
        # Hier könnten spezifische Fixes implementiert werden
        # Beispiel: Unterminated String
        if "unterminated" in error.error_message.lower() and "string" in error.error_message.lower():
            return await self._fix_unterminated_string(error)
        
        return {"success": False, "reason": "specific_fix_not_implemented"}
    
    async def _fix_unterminated_string(self, error: RepeatedError) -> Dict:
        """Fix für unterminierte String-Literale"""
        file_path = Path(error.file_path)
        
        try:
            content = file_path.read_text()
            lines = content.split("\n")
            
            # Erstelle Backup
            backup_path = file_path.with_suffix(f".py.backup_{datetime.now():%Y%m%d_%H%M%S}")
            backup_path.write_text(content)
            
            # Analysiere die betroffene Zeile
            line_idx = error.line - 1
            if line_idx < len(lines):
                line_content = lines[line_idx]
                
                # Prüfe auf ungeschlossene Quotes
                quote_counts = {
                    '"': line_content.count('"') - line_content.count('\\"'),
                    "'": line_content.count("'") - line_content.count("\\'"),
                    '"""': line_content.count('"""'),
                    "'''": line_content.count("'''"),
                }
                
                # Versuche zu schließen
                changes = []
                if quote_counts['"""'] % 2 == 1:
                    lines[line_idx] = line_content + '"""'
                    changes.append(f"Line {error.line}: Added closing triple-quote")
                elif quote_counts["'''"] % 2 == 1:
                    lines[line_idx] = line_content + "'''"
                    changes.append(f"Line {error.line}: Added closing triple-quote (single)")
                elif quote_counts['"'] % 2 == 1:
                    lines[line_idx] = line_content + '"'
                    changes.append(f"Line {error.line}: Added closing quote")
                elif quote_counts["'"] % 2 == 1:
                    lines[line_idx] = line_content + "'"
                    changes.append(f"Line {error.line}: Added closing quote (single)")
                
                if changes:
                    # Schreibe korrigierte Datei
                    file_path.write_text("\n".join(lines))
                    return {
                        "success": True,
                        "fix_type": "unterminated_string",
                        "changes": changes,
                        "backup_path": str(backup_path),
                    }
            
            return {"success": False, "reason": "could_not_auto_fix"}
            
        except Exception as e:
            return {"success": False, "reason": f"fix_error: {e}"}
    
    async def _fix_indentation(self, error: RepeatedError) -> Dict:
        """Fix für Indentation-Errors"""
        return {"success": False, "reason": "indentation_fix_not_yet_implemented"}
    
    async def _fix_missing_import(self, error: RepeatedError) -> Dict:
        """Fix für fehlende Imports"""
        return {"success": False, "reason": "import_fix_not_yet_implemented"}
    
    def get_healing_report(self) -> Dict:
        """Erstelle Bericht über bekannte Fehler und Fixes"""
        return {
            "total_tracked_errors": len(self.error_history),
            "repeated_errors": [
                err.to_dict() for err in self.error_history.values()
                if err.occurrence_count >= self.repeated_error_threshold
            ],
            "auto_fix_enabled": self.auto_fix_enabled,
            "available_strategies": list(self.fix_strategies.keys()),
        }


# Integration mit WaveSupervisorBridge
class WaveHealingIntegration:
    """
    Verbindet WaveSupervisorBridge mit WaveAutoHealer
    """
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(".")
        self.auto_healer = WaveAutoHealer(project_root)
    
    async def process_wave_logs(self, logs: List[Dict]) -> Dict:
        """
        Verarbeite Logs und führe ggf. Auto-Healing durch
        
        Returns:
            Dict mit Healing-Ergebnissen
        """
        # Analysiere auf wiederholte Fehler
        repeated_errors = self.auto_healer.analyze_wave_logs(logs)
        
        if not repeated_errors:
            return {"healing_needed": False}
        
        # Versuche Fixes
        healing_results = []
        for error in repeated_errors:
            if self.auto_healer.should_auto_fix(error):
                result = await self.auto_healer.attempt_fix(error)
                healing_results.append({
                    "error": error.to_dict(),
                    "fix_result": result,
                })
        
        return {
            "healing_needed": True,
            "repeated_errors_found": len(repeated_errors),
            "fixes_attempted": len(healing_results),
            "successful_fixes": sum(1 for r in healing_results if r["fix_result"].get("success")),
            "results": healing_results,
        }


# Demo/Testing
async def demo_auto_healing():
    """Demo der Auto-Healing-Funktionalität"""
    print("🩹 WAVE AUTO-HEALING DEMO")
    print("=" * 60)
    
    healer = WaveAutoHealer()
    
    # Beispiel-Logs (wie sie vom Wave-Monitor kommen würden)
    sample_logs = [
        {
            "timestamp": "2026-03-31T00:40:18.981056",
            "metadata": {
                "phase_results": {
                    "analysis": {
                        "syntax_issues": [
                            {
                                "file": "/Users/johannesschreiber/PycharmProjects/PythonProject10/src/ai_swarm_supervisor/code_healing_swarm.py",
                                "line": 274,
                                "error": "unterminated triple-quoted string literal"
                            }
                        ]
                    }
                }
            }
        },
        # Wiederholung 2
        {
            "timestamp": "2026-03-31T00:40:24.591263",
            "metadata": {
                "phase_results": {
                    "analysis": {
                        "syntax_issues": [
                            {
                                "file": "/Users/johannesschreiber/PycharmProjects/PythonProject10/src/ai_swarm_supervisor/code_healing_swarm.py",
                                "line": 274,
                                "error": "unterminated triple-quoted string literal"
                            }
                        ]
                    }
                }
            }
        },
        # Wiederholung 3
        {
            "timestamp": "2026-03-31T00:40:30.283146",
            "metadata": {
                "phase_results": {
                    "analysis": {
                        "syntax_issues": [
                            {
                                "file": "/Users/johannesschreiber/PycharmProjects/PythonProject10/src/ai_swarm_supervisor/code_healing_swarm.py",
                                "line": 274,
                                "error": "unterminated triple-quoted string literal"
                            }
                        ]
                    }
                }
            }
        },
    ]
    
    print(f"\n📊 Analysiere {len(sample_logs)} Log-Einträge...")
    
    # Analysiere
    repeated = healer.analyze_wave_logs(sample_logs)
    print(f"   🔍 Gefunden: {len(repeated)} wiederholte Fehler")
    
    for err in repeated:
        print(f"\n   📍 {err.file_path}:{err.line}")
        print(f"      Typ: {err.error_type}")
        print(f"      Vorkommen: {err.occurrence_count}x")
        print(f"      Erster: {err.first_seen}")
        print(f"      Letzter: {err.last_seen}")
        
        # Prüfe ob Auto-Fix möglich
        if healer.should_auto_fix(err):
            print(f"      ✅ Auto-Fix verfügbar!")
            # In echtem Einsatz würden wir hier fixen
            # result = await healer.attempt_fix(err)
            # print(f"      Fix-Result: {result}")
        else:
            print(f"      ❌ Kein Auto-Fix verfügbar")
    
    # Healing-Report
    print("\n" + "=" * 60)
    print("📋 HEALING REPORT:")
    report = healer.get_healing_report()
    print(f"   Tracked Errors: {report['total_tracked_errors']}")
    print(f"   Repeated Errors: {len(report['repeated_errors'])}")
    print(f"   Auto-Fix Enabled: {report['auto_fix_enabled']}")
    print(f"   Available Strategies: {report['available_strategies']}")
    
    print("\n" + "=" * 60)
    print("✅ Wave Auto-Healing Demo complete!")


if __name__ == "__main__":
    asyncio.run(demo_auto_healing())
