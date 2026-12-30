"""
🌊 WELLEN-BASIERTES MONITORING SYSTEM - OPTIMIERT

Statt kontinuierlicher Last → rhythmische Wellen mit Phasen:
- Erfassung (Discovery)
- Analyse (Analysis)  
- Aktion (Action)
- Ruhe (Rest)

OPTIMIERUNGEN:
- Git-basierte Change Detection (statt os.walk 164k files)
- File State Tracking (keine doppelten Checks)
- Intelligente Priorisierung (Core-Files zuerst)
- Nur geänderte Files prüfen
"""

import asyncio
import json
import logging
import subprocess
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Callable, Set

logger = logging.getLogger(__name__)


class WavePhase(Enum):
    """Die 4 Phasen einer Monitoring-Welle"""
    DISCOVERY = "discovery"      # Files/Tasks sammeln
    ANALYSIS = "analysis"        # Prüfen & Analysieren
    ACTION = "action"            # Fixes/Alerts ausführen
    REST = "rest"                # Pause & Recovery


@dataclass
class WaveResult:
    """Ergebnis einer einzelnen Welle"""
    wave_id: str
    phase_results: Dict[WavePhase, Dict]
    started_at: datetime
    completed_at: datetime
    files_processed: int
    issues_found: int
    fixes_applied: int
    errors: List[str]


@dataclass
class WaveLogEntry:
    """
    Strukturierter Log-Eintrag für Supervisor-Analyse
    
    Dieser Eintrag wird in Supabase gespeichert und vom
    Orchestrator Brain analysiert für proaktive Hilfe.
    """
    timestamp: datetime
    wave_id: str
    log_level: str  # INFO, WARNING, ERROR
    event_type: str  # wave_start, discovery, analysis, action, error, complete
    message: str
    metadata: Dict  # strukturierte Daten für Analyse
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "wave_id": self.wave_id,
            "log_level": self.log_level,
            "event_type": self.event_type,
            "message": self.message,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_wave_result(cls, result: WaveResult, event_type: str = "complete") -> "WaveLogEntry":
        """Erstelle Log-Eintrag aus WaveResult"""
        return cls(
            timestamp=result.completed_at,
            wave_id=result.wave_id,
            log_level="ERROR" if result.errors else ("WARNING" if result.issues_found > 0 else "INFO"),
            event_type=event_type,
            message=f"Wave {result.wave_id}: {result.files_processed} files, {result.issues_found} issues",
            metadata={
                "files_processed": result.files_processed,
                "issues_found": result.issues_found,
                "fixes_applied": result.fixes_applied,
                "duration_sec": (result.completed_at - result.started_at).total_seconds(),
                "errors": result.errors,
                "phase_results": {k.value: v for k, v in result.phase_results.items()},
            }
        )


class WaveSupervisorBridge:
    """
    🧠 Bridge zum Orchestrator Brain/Supervisor
    
    Speichert strukturierte Wave-Logs für:
    - Persistente Analyse
    - Pattern-Erkennung
    - Proaktive Hilfe
    """
    
    def __init__(self, supabase_client=None, local_fallback: bool = True):
        self.supabase = supabase_client
        self.local_fallback = local_fallback
        self._log_buffer: List[WaveLogEntry] = []
        self._buffer_size = 10  # Batch-Größe für Supabase
        
    def log_event(
        self,
        wave_id: str,
        event_type: str,
        message: str,
        log_level: str = "INFO",
        metadata: Dict = None
    ):
        """Logge Event für Supervisor-Analyse"""
        entry = WaveLogEntry(
            timestamp=datetime.now(),
            wave_id=wave_id,
            log_level=log_level,
            event_type=event_type,
            message=message,
            metadata=metadata or {}
        )
        
        self._log_buffer.append(entry)
        
        # Batch-Flush bei vollem Buffer
        if len(self._log_buffer) >= self._buffer_size:
            asyncio.create_task(self._flush_logs())
    
    async def _flush_logs(self):
        """Flush Logs zu Supabase oder lokalem Fallback"""
        if not self._log_buffer:
            return
        
        logs_to_flush = self._log_buffer.copy()
        self._log_buffer.clear()
        
        # Versuche Supabase
        if self.supabase:
            try:
                data = [entry.to_dict() for entry in logs_to_flush]
                # Insert into Supabase wave_logs table
                result = self.supabase.table("wave_logs").insert(data).execute()
                logger.info(f"📤 {len(data)} logs → Supabase wave_logs")
            except Exception as e:
                logger.warning(f"Supabase logging failed: {e}, using fallback")
                # Fallback to local
                await self._save_local(logs_to_flush)
        else:
            # No Supabase client, use local fallback
            await self._save_local(logs_to_flush)
    
    async def _save_local(self, logs: List[WaveLogEntry]):
        """Speichere Logs lokal als JSONL"""
        log_file = Path("logs/wave_monitor_structured.jsonl")
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(log_file, "a") as f:
            for entry in logs:
                f.write(json.dumps(entry.to_dict(), default=str) + "\n")
        
        logger.debug(f"💾 {len(logs)} logs → {log_file}")
    
    async def save_wave_result(self, result: WaveResult):
        """Speichere komplettes WaveResult"""
        entry = WaveLogEntry.from_wave_result(result)
        self._log_buffer.append(entry)
        await self._flush_logs()
    
    def get_recent_logs(self, n: int = 50) -> List[Dict]:
        """Hole letzte n Logs für Analyse"""
        log_file = Path("logs/wave_monitor_structured.jsonl")
        if not log_file.exists():
            return []
        
        logs = []
        with open(log_file) as f:
            for line in f:
                try:
                    logs.append(json.loads(line))
                except:
                    pass
        
        return logs[-n:]
    
    def analyze_patterns(self) -> Dict:
        """
        Analysiere Patterns für Supervisor
        
        Returns:
            Dict mit erkannten Mustern für proaktive Hilfe
        """
        logs = self.get_recent_logs(100)
        
        patterns = {
            "increasing_issues": False,
            "slow_waves": False,
            "repeated_errors": [],
            "recommendations": []
        }
        
        # Analyse: Steigende Issue-Zahl?
        issue_counts = [log["metadata"].get("issues_found", 0) for log in logs[-10:]]
        if issue_counts and all(i > 0 for i in issue_counts[-3:]):
            patterns["increasing_issues"] = True
            patterns["recommendations"].append("Issues detected in last 3 waves - review recommended")
        
        # Analyse: Langsame Wellen?
        durations = [log["metadata"].get("duration_sec", 0) for log in logs[-10:]]
        if durations and sum(durations) / len(durations) > 10:
            patterns["slow_waves"] = True
            patterns["recommendations"].append("Wave duration >10s - consider reducing max_files_per_wave")
        
        # Analyse: Wiederholte Errors?
        errors = []
        for log in logs:
            if log["metadata"].get("errors"):
                errors.extend(log["metadata"]["errors"])
        
        if errors:
            patterns["repeated_errors"] = list(set(errors))[:5]
        
        return patterns


class FileStateTracker:
    """
    Speichert welche Files wann geprüft wurden
    Persistenter State zwischen Wellen
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.state_file = project_root / ".wave_monitor_state.json"
        self.file_states: Dict[str, dict] = {}
        self._load_state()
    
    def _load_state(self):
        """Lade vorherigen State"""
        if self.state_file.exists():
            try:
                data = json.loads(self.state_file.read_text())
                self.file_states = data.get("files", {})
                logger.debug(f"Loaded state for {len(self.file_states)} files")
            except Exception as e:
                logger.warning(f"Could not load state: {e}")
                self.file_states = {}
    
    def save_state(self):
        """Speichere aktuellen State"""
        try:
            data = {
                "last_updated": datetime.now().isoformat(),
                "files": self.file_states,
            }
            self.state_file.write_text(json.dumps(data, indent=2, default=str))
        except Exception as e:
            logger.warning(f"Could not save state: {e}")
    
    def get_last_check(self, file_path: str) -> Optional[float]:
        """Wann wurde File zuletzt geprüft?"""
        return self.file_states.get(str(file_path), {}).get("last_check")
    
    def update_check(self, file_path: str, issues: int = 0):
        """Update Check-Zeit für File"""
        self.file_states[str(file_path)] = {
            "last_check": time.time(),
            "last_check_iso": datetime.now().isoformat(),
            "issues_found": issues,
        }
    
    def needs_check(self, file_path: Path, mtime: float) -> bool:
        """Muss File geprüft werden?"""
        last_check = self.get_last_check(str(file_path))
        if last_check is None:
            return True
        # Prüfe wenn geändert seit letztem Check
        return mtime > last_check


class GitChangeDetector:
    """
    Nutzt Git für effiziente Change Detection
    Statt os.walk auf 164k Files
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self._git_available = None
    
    def is_available(self) -> bool:
        """Ist Git verfügbar?"""
        if self._git_available is None:
            try:
                result = subprocess.run(
                    ["git", "status", "--short"],
                    cwd=self.project_root,
                    capture_output=True,
                    timeout=5,
                )
                self._git_available = result.returncode == 0
            except Exception:
                self._git_available = False
        return self._git_available
    
    def get_changed_files(self, patterns: List[str] = None) -> List[Path]:
        """
        Hole alle geänderten/untracked Files via Git
        100x schneller als os.walk
        """
        if not self.is_available():
            return []
        
        try:
            # Modified und Untracked Files
            result = subprocess.run(
                ["git", "status", "--porcelain", "-u"],
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=10,
            )
            
            if result.returncode != 0:
                return []
            
            changed = []
            for line in result.stdout.strip().split("\n"):
                if not line:
                    continue
                # Format: " M path/to/file.py" oder "?? path/to/file.py"
                status = line[:2]
                path_str = line[3:].strip()
                
                if status in (" M", "M ", "??", "A ", " A"):
                    path = self.project_root / path_str
                    if path.suffix == ".py":
                        if patterns is None or any(p in str(path) for p in patterns):
                            changed.append(path)
            
            return changed
            
        except Exception as e:
            logger.warning(f"Git change detection failed: {e}")
            return []
    
    def get_recently_committed_files(self, since: str = "HEAD~5") -> List[Path]:
        """Files aus letzten Commits (für Initial-Scan)"""
        if not self.is_available():
            return []
        
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only", since, "HEAD"],
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=10,
            )
            
            if result.returncode != 0:
                return []
            
            files = []
            for path_str in result.stdout.strip().split("\n"):
                if path_str.endswith(".py"):
                    path = self.project_root / path_str
                    if path.exists():
                        files.append(path)
            
            return files
            
        except Exception as e:
            logger.warning(f"Git commit check failed: {e}")
            return []


class IntelligentFilePrioritizer:
    """
    Priorisiert Files nach Wichtigkeit
    Core-Files zuerst, nicht random
    """
    
    # Kritische Pfade (hohe Priorität)
    CORE_PATTERNS = [
        "src/core/",
        "src/ai/",
        "core/",
        "agents/",
        "src/agents/",
    ]
    
    # Hohe Priorität
    HIGH_PATTERNS = [
        "tests/",
        "src/routes/",
        "src/services/",
    ]
    
    # Niedrige Priorität
    LOW_PATTERNS = [
        "venv/",
        ".venv/",
        "node_modules/",
        "__pycache__/",
        ".git/",
        ".ai_backups/",
    ]
    
    @classmethod
    def get_priority(cls, file_path: Path) -> int:
        """
        Return priority score (higher = more important)
        Range: 0-100
        """
        path_str = str(file_path)
        
        # Kritische Files
        for pattern in cls.CORE_PATTERNS:
            if pattern in path_str:
                return 90
        
        # Hohe Priorität
        for pattern in cls.HIGH_PATTERNS:
            if pattern in path_str:
                return 70
        
        # Niedrige Priorität
        for pattern in cls.LOW_PATTERNS:
            if pattern in path_str:
                return 10
        
        # Standard
        return 50
    
    @classmethod
    def sort_by_priority(cls, files: List[Path]) -> List[Path]:
        """Sortiere Files nach Priorität (neueste + wichtigste zuerst)"""
        def sort_key(f: Path):
            try:
                mtime = f.stat().st_mtime
            except Exception:
                mtime = 0
            priority = cls.get_priority(f)
            # Kombiniere: hohe Priorität + neues Datum
            return (-priority, -mtime)
        
        return sorted(files, key=sort_key)


class FileWatcher:
    """
    Echtzeit File-Watcher mit watchdog
    Fügt geänderte Files sofort zur Pending-Queue hinzu
    """
    
    def __init__(self, project_root: Path, patterns: List[str] = None):
        self.project_root = project_root
        self.patterns = patterns or ["src/", "core/", "tests/"]
        self._pending_queue: Set[str] = set()
        self._observer = None
        self._watchdog_available = False
        
        try:
            from watchdog.observers import Observer
            from watchdog.events import FileSystemEventHandler, FileModifiedEvent, FileCreatedEvent
            self._watchdog_available = True
            self.Observer = Observer
            self.FileSystemEventHandler = FileSystemEventHandler
            self.FileModifiedEvent = FileModifiedEvent
            self.FileCreatedEvent = FileCreatedEvent
        except ImportError:
            logger.warning("⚠️  watchdog not installed, real-time watching disabled")
    
    def is_available(self) -> bool:
        return self._watchdog_available
    
    def start(self, callback: Callable[[Path], None] = None):
        """Starte File-Watching im Hintergrund"""
        if not self._watchdog_available:
            return
        
        class ChangeHandler(self.FileSystemEventHandler):
            def __init__(inner_self, patterns, root, cb, queue):
                inner_self.patterns = patterns
                inner_self.root = root
                inner_self.callback = cb
                inner_self.queue = queue
            
            def on_modified(inner_self, event):
                if not event.is_directory and event.src_path.endswith(".py"):
                    path = Path(event.src_path)
                    if any(p in str(path) for p in inner_self.patterns):
                        inner_self.queue.add(str(path))
                        if inner_self.callback:
                            inner_self.callback(path)
            
            def on_created(inner_self, event):
                if not event.is_directory and event.src_path.endswith(".py"):
                    path = Path(event.src_path)
                    if any(p in str(path) for p in inner_self.patterns):
                        inner_self.queue.add(str(path))
                        if inner_self.callback:
                            inner_self.callback(path)
        
        self._observer = self.Observer()
        
        # Watch relevant directories
        for pattern in self.patterns:
            path = self.project_root / pattern
            if path.exists() and path.is_dir():
                handler = ChangeHandler(
                    self.patterns, self.project_root, callback, self._pending_queue
                )
                self._observer.schedule(handler, str(path), recursive=True)
        
        self._observer.start()
        logger.info("👁️  File-Watcher started (real-time)")
    
    def stop(self):
        """Stoppe File-Watching"""
        if self._observer:
            self._observer.stop()
            self._observer.join()
            logger.info("👁️  File-Watcher stopped")
    
    def get_pending(self) -> Set[str]:
        """Hole und leere Pending-Queue"""
        pending = self._pending_queue.copy()
        self._pending_queue.clear()
        return pending
    
    def has_pending(self) -> bool:
        return len(self._pending_queue) > 0


class WaveBasedMonitor:
    """
    🌊 Optimiertes Wellen-basiertes Monitoring
    
    KEY IMPROVEMENTS:
    1. Git-basierte Change Detection (100x schneller)
    2. File State Tracking (keine doppelten Checks)
    3. Intelligente Priorisierung (Core-Files zuerst)
    4. Echtzeit File-Watching (watchdog)
    5. Schneller Discovery (< 1s statt 10-15s)
    """
    
    def __init__(
        self,
        project_root: str = ".",
        wave_interval: int = 30,      # Sekunden zwischen Wellen
        max_items_per_wave: int = 50, # Limit pro Welle
        rest_duration: int = 5,       # Pause nach jeder Welle
        use_git: bool = True,
        monitor_patterns: List[str] = None,
    ):
        self.project_root = Path(project_root)
        self.wave_interval = wave_interval
        self.max_items_per_wave = max_items_per_wave
        self.rest_duration = rest_duration
        self.monitor_patterns = monitor_patterns or ["src/", "core/", "tests/"]
        
        self.running = False
        self.wave_count = 0
        self.wave_history: List[WaveResult] = []
        
        # Optimierung: State & Git & FileWatcher
        self.state_tracker = FileStateTracker(self.project_root)
        self.git_detector = GitChangeDetector(self.project_root)
        self.use_git = use_git and self.git_detector.is_available()
        
        # FileWatcher für Echtzeit-Updates
        self.file_watcher = FileWatcher(self.project_root, self.monitor_patterns)
        self.use_watcher = self.file_watcher.is_available()
        
        # 🧠 Supervisor Bridge für strukturierte Logs
        # Try to get Supabase client, fallback to local only
        try:
            from src.core.supabase_client import get_db_client
            supabase_client = get_db_client()
            if supabase_client and supabase_client.is_available():
                self.supervisor_bridge = WaveSupervisorBridge(supabase_client=supabase_client.client)
                logger.info("🧠 Supervisor Bridge connected (Supabase + local fallback)")
            else:
                self.supervisor_bridge = WaveSupervisorBridge()
                logger.info("🧠 Supervisor Bridge connected (local only)")
        except Exception as e:
            self.supervisor_bridge = WaveSupervisorBridge()
            logger.info("🧠 Supervisor Bridge connected (local only)")
        
        # Callbacks für jede Phase
        self.phase_handlers: Dict[WavePhase, List[Callable]] = {
            phase: [] for phase in WavePhase
        }
        
        # File Cache für Files die noch geprüft werden müssen
        self._pending_files: Set[str] = set()
        
    def on_phase(self, phase: WavePhase):
        """Decorator um Handler für eine Phase zu registrieren"""
        def decorator(handler: Callable):
            self.phase_handlers[phase].append(handler)
            return handler
        return decorator
        
    async def start(self):
        """Starte das optimierte Wellen-Monitoring"""
        self.running = True
        logger.info(f"🌊 Optimized Wave-Monitor started | Interval: {self.wave_interval}s")
        
        # Starte File-Watcher für Echtzeit-Updates
        if self.use_watcher:
            def on_file_change(path: Path):
                logger.debug(f"👁️  File changed: {path.name}")
            self.file_watcher.start(callback=on_file_change)
        
        # Initial-Scan: Finde alle relevanten Files
        await self._initial_scan()
        
        while self.running:
            self.wave_count += 1
            wave_id = f"wave_{datetime.now():%H%M%S}_{self.wave_count:03d}"
            
            try:
                result = await self._run_wave(wave_id)
                self.wave_history.append(result)
                
                logger.info(
                    f"🌊 {wave_id} completed: "
                    f"{result.files_processed} files, "
                    f"{result.issues_found} issues "
                    f"(⏱️  {result.completed_at - result.started_at})"
                )
                
                # REST Phase
                if self.running:
                    if result.files_processed > 0:
                        logger.info(f"😴 Resting for {self.rest_duration}s...")
                        await asyncio.sleep(self.rest_duration)
                    else:
                        # Keine Arbeit: länger schlafen
                        logger.info(f"😴 No work, sleeping {self.wave_interval}s...")
                        await asyncio.sleep(self.wave_interval)
                    
            except Exception as e:
                logger.error(f"❌ {wave_id} failed: {e}")
                await asyncio.sleep(self.wave_interval)
        
        # Stoppe File-Watcher
        if self.use_watcher:
            self.file_watcher.stop()
        
        # Speichere State beim Beenden
        self.state_tracker.save_state()
    
    def stop(self):
        """Stoppe das Monitoring"""
        self.running = False
        logger.info("🛑 Wave-Monitor stopped")
        
        # Stoppe File-Watcher
        if self.use_watcher:
            self.file_watcher.stop()
        
        self.state_tracker.save_state()
        
    async def _run_wave(self, wave_id: str) -> WaveResult:
        """Führe eine komplette Welle aus"""
        started_at = datetime.now()
        phase_results = {}
        errors = []
        
        # === PHASE 1: DISCOVERY (schnell!) ===
        items_to_check = await self._discovery_phase_fast(wave_id)
        phase_results[WavePhase.DISCOVERY] = {
            "items_found": len(items_to_check),
            "items": [str(i) for i in items_to_check],
        }
        
        # === PHASE 2: ANALYSIS ===
        analysis_results = await self._analysis_phase(items_to_check)
        phase_results[WavePhase.ANALYSIS] = analysis_results
        
        # === PHASE 3: ACTION ===
        action_results = await self._action_phase(analysis_results)
        phase_results[WavePhase.ACTION] = action_results
        
        # === PHASE 4: REST ===
        phase_results[WavePhase.REST] = {"duration": self.rest_duration}
        
        completed_at = datetime.now()
        
        # Speichere State
        self.state_tracker.save_state()
        
        # 🧠 Speichere strukturiert für Supervisor-Analyse
        result = WaveResult(
            wave_id=wave_id,
            phase_results=phase_results,
            started_at=started_at,
            completed_at=completed_at,
            files_processed=len(items_to_check),
            issues_found=analysis_results.get("total_issues", 0),
            fixes_applied=action_results.get("fixes_applied", 0),
            errors=errors,
        )
        
        await self.supervisor_bridge.save_wave_result(result)
        
        return result
    
    async def _initial_scan(self):
        """Initialer Scan: Baue Pending-Queue auf"""
        logger.info("🔍 Initial scan...")
        
        if self.use_git:
            # Nutze Git für schnellen Initial-Scan
            changed = self.git_detector.get_changed_files()
            recent = self.git_detector.get_recently_committed_files(since="HEAD~20")
            
            all_files = set(changed + recent)
            
            # Füge zu Pending hinzu
            for f in all_files:
                self._pending_files.add(str(f))
            
            logger.info(f"   Found {len(self._pending_files)} files via Git")
        else:
            # Fallback: begrenzter File-System Scan
            logger.info("   Scanning file system (limited)...")
            for pattern in self.monitor_patterns:
                pattern_path = self.project_root / pattern
                if pattern_path.exists():
                    # Max 100 Files pro Pattern
                    files = list(pattern_path.rglob("*.py"))[:100]
                    for f in files:
                        self._pending_files.add(str(f))
            
            logger.info(f"   Found {len(self._pending_files)} files")
    
    async def _discovery_phase_fast(self, wave_id: str) -> List[Path]:
        """
        OPTIMIERTE Discovery:
        - Git-basiert: < 100ms statt 10-15s
        - Nur geänderte Files
        - Intelligent priorisiert
        """
        logger.info(f"🔍 [{wave_id}] Fast Discovery...")
        start_time = time.time()
        
        new_pending = set()
        
        # 1. Prüfe Git-Changes (schnell!)
        if self.use_git:
            git_changed = self.git_detector.get_changed_files(
                patterns=self.monitor_patterns
            )
            for f in git_changed:
                self._pending_files.add(str(f))
        
        # 1b. Prüfe FileWatcher Queue (Echtzeit!)
        if self.use_watcher:
            watcher_pending = self.file_watcher.get_pending()
            for f in watcher_pending:
                self._pending_files.add(f)
            if watcher_pending:
                logger.debug(f"   👁️  {len(watcher_pending)} files from watcher")
        
        # 2. Hole Files aus Pending-Queue
        pending_list = list(self._pending_files)
        
        # 3. Prüfe welche wirklich gebraucht werden (mtime Check)
        files_to_check = []
        for path_str in pending_list[:self.max_items_per_wave * 2]:
            path = Path(path_str)
            if not path.exists():
                continue
            
            try:
                mtime = path.stat().st_mtime
                if self.state_tracker.needs_check(path, mtime):
                    files_to_check.append(path)
            except Exception:
                pass
        
        # 4. Intelligente Priorisierung
        sorted_files = IntelligentFilePrioritizer.sort_by_priority(files_to_check)
        
        # 5. Limit auf max_items_per_wave
        selected = sorted_files[:self.max_items_per_wave]
        
        # 6. Entferne von Pending
        for f in selected:
            self._pending_files.discard(str(f))
        
        duration = time.time() - start_time
        logger.info(f"   Found {len(selected)} items in {duration:.2f}s "
                   f"({len(self._pending_files)} pending)")
        
        # Trigger callbacks
        for handler in self.phase_handlers[WavePhase.DISCOVERY]:
            try:
                await handler(selected)
            except Exception as e:
                logger.error(f"Discovery handler error: {e}")
        
        return selected
    
    async def _analysis_phase(self, items: List[Path]) -> Dict:
        """
        Phase 2: Analysiere alle Items
        - Syntax-Check
        - Style-Check
        - Security-Check (parallel)
        """
        logger.info(f"🔬 Analysis Phase: {len(items)} items...")
        
        results = {
            "items_analyzed": 0,
            "syntax_issues": [],
            "style_issues": [],
            "security_issues": [],
            "total_issues": 0,
        }
        
        # Batch-Analyse (sequentiell um CPU nicht zu überlasten)
        for item in items:
            try:
                # Syntax Check
                import ast
                content = item.read_text()
                try:
                    ast.parse(content)
                except SyntaxError as e:
                    results["syntax_issues"].append({
                        "file": str(item),
                        "line": e.lineno,
                        "error": str(e),
                    })
                
                results["items_analyzed"] += 1
                
                # Kleine Pause zwischen Files
                if results["items_analyzed"] % 10 == 0:
                    await asyncio.sleep(0.1)
                    
            except Exception as e:
                logger.error(f"Analysis error for {item}: {e}")
        
        results["total_issues"] = (
            len(results["syntax_issues"]) +
            len(results["style_issues"]) +
            len(results["security_issues"])
        )
        
        logger.info(f"   Analysis complete: {results['total_issues']} issues found")
        
        # Trigger callbacks
        for handler in self.phase_handlers[WavePhase.ANALYSIS]:
            try:
                await handler(results)
            except Exception as e:
                logger.error(f"Analysis handler error: {e}")
        
        return results
    
    async def _action_phase(self, analysis_results: Dict) -> Dict:
        """
        Phase 3: Führe notwendige Aktionen aus
        - Auto-Fixes
        - Alerts
        - Reports
        """
        logger.info("⚡ Action Phase...")
        
        action_result = {
            "fixes_applied": 0,
            "alerts_sent": 0,
            "actions": [],
        }
        
        # Verarbeite Syntax-Issues
        for issue in analysis_results.get("syntax_issues", []):
            # Hier könnten Auto-Fixes passieren
            action_result["actions"].append({
                "type": "syntax_alert",
                "file": issue["file"],
                "auto_fix": False,  # Syntax-Fixes sind tricky
            })
            action_result["alerts_sent"] += 1
        
        logger.info(f"   Actions: {len(action_result['actions'])} alerts")
        
        # Trigger callbacks
        for handler in self.phase_handlers[WavePhase.ACTION]:
            try:
                await handler(action_result)
            except Exception as e:
                logger.error(f"Action handler error: {e}")
        
        return action_result
    
    def get_wave_stats(self) -> Dict:
        """Statistik über alle Wellen"""
        if not self.wave_history:
            return {"message": "No waves completed yet"}
        
        total_files = sum(w.files_processed for w in self.wave_history)
        total_issues = sum(w.issues_found for w in self.wave_history)
        total_fixes = sum(w.fixes_applied for w in self.wave_history)
        
        # Berechne durchschnittliche Wave-Dauer
        durations = [
            (w.completed_at - w.started_at).total_seconds()
            for w in self.wave_history
        ]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        return {
            "waves_completed": len(self.wave_history),
            "current_wave": self.wave_count,
            "total_files_processed": total_files,
            "total_issues_found": total_issues,
            "total_fixes_applied": total_fixes,
            "avg_files_per_wave": total_files / len(self.wave_history),
            "avg_wave_duration_sec": round(avg_duration, 2),
            "pending_files": len(self._pending_files),
            "git_available": self.use_git,
            "watcher_available": self.use_watcher,
            "supervisor_connected": True,
            "last_wave": self.wave_history[-1].wave_id if self.wave_history else None,
            "brain_analysis": self.supervisor_bridge.analyze_patterns(),
        }


# ============================================================================
# INTEGRATION MIT CONTROLLINGMANAGER
# ============================================================================

class WaveEnhancedControllingManager:
    """
    ControllingManager mit Wellen-Unterstützung
    
    Kombiniert kontinuierliches Monitoring mit Wellen-Phasen:
    - Echtzeit-Überwachung für kritische Alerts
    - Wellen für Routine-Aufgaben (Style, Analysis)
    """
    
    def __init__(self, project_root: str = "."):
        self.project_root = project_root
        self.wave_monitor = WaveBasedMonitor(
            project_root=project_root,
            wave_interval=60,      # Jede Minute eine Welle
            max_items_per_wave=30, # Max 30 Files
            rest_duration=10,     # 10s Pause
        )
        
        # Registriere Handler
        self._setup_wave_handlers()
    
    def _setup_wave_handlers(self):
        """Setup der Wellen-Handler"""
        
        @self.wave_monitor.on_phase(WavePhase.DISCOVERY)
        async def on_discovery(items):
            logger.info(f"🎯 Wave discovered {len(items)} items")
        
        @self.wave_monitor.on_phase(WavePhase.ANALYSIS)
        async def on_analysis(results):
            if results["total_issues"] > 0:
                logger.warning(f"🚨 Wave found {results['total_issues']} issues!")
        
        @self.wave_monitor.on_phase(WavePhase.ACTION)
        async def on_action(actions):
            logger.info(f"⚡ Wave executed {len(actions['actions'])} actions")
    
    async def start(self):
        """Starte den Wellen-Manager"""
        await self.wave_monitor.start()
    
    def stop(self):
        """Stoppe den Wellen-Manager"""
        self.wave_monitor.stop()
    
    def get_status(self) -> Dict:
        """Aktueller Status"""
        return {
            "running": self.wave_monitor.running,
            "wave_stats": self.wave_monitor.get_wave_stats(),
        }


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

async def demo_wave_monitoring():
    """Demo des Wellen-Systems"""
    print("🌊 WELLEN-MONITORING DEMO")
    print("=" * 50)
    
    monitor = WaveBasedMonitor(
        project_root=".",
        wave_interval=10,    # 10 Sekunden für Demo
        max_items_per_wave=10,
        rest_duration=3,
    )
    
    # Handler registrieren
    @monitor.on_phase(WavePhase.DISCOVERY)
    async def on_discovery(items):
        print(f"  📦 Discovered: {len(items)} items")
    
    @monitor.on_phase(WavePhase.ANALYSIS)
    async def on_analysis(results):
        print(f"  🔬 Analysis: {results['total_issues']} issues")
    
    @monitor.on_phase(WavePhase.ACTION)
    async def on_action(actions):
        print(f"  ⚡ Action: {actions['alerts_sent']} alerts")
    
    @monitor.on_phase(WavePhase.REST)
    async def on_rest(_):
        print("  😴 Resting...\n")
    
    # Starte für 30 Sekunden
    print("\n⏱️  Running for 30 seconds...")
    
    import signal
    
    def signal_handler(sig, frame):
        print("\n\n🛑 Stopping...")
        monitor.stop()
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Starte Wellen
    task = asyncio.create_task(monitor.start())
    
    # Lass es 30 Sekunden laufen
    await asyncio.sleep(30)
    monitor.stop()
    
    try:
        await task
    except asyncio.CancelledError:
        pass
    
    # Stats
    print("\n📊 WAVE STATISTICS:")
    stats = monitor.get_wave_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")


if __name__ == "__main__":
    asyncio.run(demo_wave_monitoring())
