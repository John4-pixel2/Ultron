#!/usr/bin/env python3
"""
👁️ Observer Agent - Self-Improving Swarm
Detects automation opportunities in the system
"""

import asyncio
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any

from swarm.types import AutomationPattern, PatternType


def extract_rls_tables(text: str) -> List[str]:
    """Extract only tables listed as exposed without repo policy definitions.

    RLS_AUDIT.md mentions many identifiers (covered tables, RPCs, mappings,
    schema drift). Treating every backticked token as an uncovered table
    produced dozens of false positives, so parse the dedicated section only.
    """
    tables: List[str] = []
    collecting = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            heading = stripped.lstrip("#").strip().lower()
            if "exposed tables" in heading and "without repo policy" in heading:
                collecting = True
                continue
            if collecting:
                break
        if not collecting:
            continue
        for match in re.finditer(r"`([a-z_][a-z0-9_]*)`", line):
            table = match.group(1)
            if table not in tables:
                tables.append(table)

    if tables:
        return tables

    # Fallback for audit files without the structured section:
    # only accept explicit "table 'x' needs policy review" statements.
    for match in re.finditer(
        r"table\s+['\"]([a-z_][a-z0-9_]*)['\"][^\n]*needs policy review",
        text,
        re.IGNORECASE,
    ):
        table = match.group(1)
        if table not in tables:
            tables.append(table)
    return tables


class ObserverAgent:
    """
    👁️ Observer - Das Auge des Systems
    
    Monitors system for automation opportunities:
    - Repetitive commands (3+ executions = candidate)
    - High-latency operations (>5s threshold)
    - Error-prone manual steps (>10% error rate)
    - Resource waste patterns
    - User friction points
    """
    
    def __init__(self, metrics_endpoint: str, log_path: Path, workspace_path: Optional[Path] = None):
        self.metrics_endpoint = metrics_endpoint
        self.log_path = log_path if isinstance(log_path, Path) else Path(log_path)
        self.workspace_path = workspace_path or Path.cwd()
        self.patterns_detected: List[AutomationPattern] = []
        
        # Thresholds for detection
        self.REPETITIVE_COMMAND_THRESHOLD = 3  # 3+ times = automation candidate
        self.HIGH_LATENCY_THRESHOLD_SECONDS = 5.0
        self.ERROR_RATE_THRESHOLD = 0.1  # 10%
    
    async def scan_for_opportunities(self, time_window_hours: int = 24) -> List[AutomationPattern]:
        """
        Scan recent activity for automation candidates
        
        Returns list of AutomationPattern objects sorted by confidence
        """
        opportunities = []
        
        # 1. Detect repetitive manual commands
        repetitive = await self._find_repetitive_commands(time_window_hours)
        for cmd, count in repetitive:
            opportunities.append(AutomationPattern(
                pattern_type=PatternType.REPETITIVE_COMMAND,
                description=f"Command '{cmd[:50]}...' executed {count} times in {time_window_hours}h",
                estimated_time_saved_minutes=count * 2,  # Assume 2 min per execution
                confidence=min(0.95, 0.6 + count * 0.05),
                evidence=[f"Log entries: {count} occurrences"],
                metadata={"command": cmd, "count": count}
            ))
        
        # 2. Detect high-latency operations
        slow_ops = await self._find_slow_operations(time_window_hours, self.HIGH_LATENCY_THRESHOLD_SECONDS)
        for op, avg_latency, max_latency in slow_ops:
            opportunities.append(AutomationPattern(
                pattern_type=PatternType.HIGH_LATENCY,
                description=f"Operation '{op[:50]}...' averages {avg_latency:.1f}s (max: {max_latency:.1f}s)",
                estimated_time_saved_minutes=avg_latency / 60 * 10,  # 10 executions per day
                confidence=min(0.9, 0.5 + (avg_latency / 10) * 0.1),
                evidence=[f"Average: {avg_latency:.2f}s, Max: {max_latency:.2f}s"],
                metadata={"operation": op, "avg_latency": avg_latency, "max_latency": max_latency}
            ))
        
        # 3. Detect error-prone manual steps
        error_patterns = await self._find_error_patterns(time_window_hours)
        for step, error_rate, total_attempts in error_patterns:
            if error_rate > self.ERROR_RATE_THRESHOLD:
                opportunities.append(AutomationPattern(
                    pattern_type=PatternType.ERROR_PRONE,
                    description=f"Step '{step[:50]}...' fails {error_rate:.1%} of the time ({total_attempts} attempts)",
                    estimated_time_saved_minutes=total_attempts * error_rate * 5,  # 5 min rework per error
                    confidence=min(0.95, 0.7 + error_rate * 0.25),
                    evidence=[f"Error rate: {error_rate:.1%}, Total attempts: {total_attempts}"],
                    metadata={"step": step, "error_rate": error_rate, "attempts": total_attempts}
                ))
        
        # 4. Detect resource waste patterns
        waste_patterns = await self._find_resource_waste(time_window_hours)
        for pattern, details in waste_patterns:
            opportunities.append(AutomationPattern(
                pattern_type=PatternType.RESOURCE_WASTE,
                description=pattern,
                estimated_time_saved_minutes=details.get("wasted_minutes", 0),
                confidence=details.get("confidence", 0.7),
                evidence=details.get("evidence", []),
                metadata=details
            ))
        
        # 5. Detect user friction points
        friction_points = await self._find_user_friction(time_window_hours)
        for friction, details in friction_points:
            opportunities.append(AutomationPattern(
                pattern_type=PatternType.USER_FRICTION,
                description=friction,
                estimated_time_saved_minutes=details.get("friction_minutes", 5),
                confidence=details.get("confidence", 0.6),
                evidence=details.get("evidence", []),
                metadata=details
            ))

        # 6. Detect outcome patterns from session logs, goals, audit findings
        outcome_patterns = await self._find_outcome_patterns(time_window_hours)
        opportunities.extend(outcome_patterns)

        # Sort by confidence * estimated impact (descending)
        opportunities.sort(key=lambda x: x.confidence * x.estimated_time_saved_minutes, reverse=True)
        
        self.patterns_detected = opportunities
        return opportunities
    
    async def _find_repetitive_commands(self, hours: int) -> List[Tuple[str, int]]:
        """
        Find commands executed repeatedly by users
        
        Looks in:
        - command_history.json
        - Logs in logs/
        - Recent git commits (for manual commands)
        """
        repetitive = []
        
        # 1. Check command_history.json
        history_file = self.workspace_path / "command_history.json"
        if history_file.exists():
            try:
                with open(history_file, 'r') as f:
                    history = json.load(f)
                
                cutoff_time = (datetime.now() - timedelta(hours=hours)).timestamp()
                recent_commands = [
                    cmd for cmd in history 
                    if isinstance(cmd, dict) and cmd.get('timestamp', 0) > cutoff_time
                ]
                
                # Extract command strings
                commands = []
                for cmd in recent_commands:
                    if isinstance(cmd, dict):
                        cmd_str = cmd.get('command', cmd.get('cmd', ''))
                        if cmd_str:
                            # Normalize: remove args, keep base command
                            normalized = self._normalize_command(cmd_str)
                            commands.append(normalized)
                
                # Count occurrences
                command_counts = Counter(commands)
                repetitive = [
                    (cmd, count) for cmd, count in command_counts.most_common(10)
                    if count >= self.REPETITIVE_COMMAND_THRESHOLD
                ]
            except Exception as e:
                print(f"⚠️ Error reading command history: {e}")
        
        # 2. Check bash history if available
        bash_history = Path.home() / ".bash_history"
        if bash_history.exists() and not repetitive:
            try:
                with open(bash_history, 'r') as f:
                    lines = f.readlines()
                
                # Count recent lines (last N commands)
                recent_lines = lines[-1000:]  # Last 1000 commands
                commands = [self._normalize_command(line.strip()) for line in recent_lines if line.strip()]
                command_counts = Counter(commands)
                repetitive = [
                    (cmd, count) for cmd, count in command_counts.most_common(10)
                    if count >= self.REPETITIVE_COMMAND_THRESHOLD and len(cmd) > 5
                ]
            except Exception:
                pass
        
        return [
            (cmd, count)
            for cmd, count in repetitive
            if not self._is_command_already_automated(cmd)
        ]

    def _is_command_already_automated(self, cmd: str) -> bool:
        """Skip repetitive commands that already have a generated automation."""
        safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', cmd[:20]).lower()
        script = self.workspace_path / "scripts" / f"auto_{safe_name}.py"
        if script.exists():
            return True
        makefile = self.workspace_path / "Makefile"
        if makefile.exists():
            try:
                return f"auto-{safe_name}:" in makefile.read_text(
                    encoding="utf-8", errors="replace"
                )
            except Exception:
                return False
        return False
    
    async def _find_outcome_patterns(self, hours: int) -> List[AutomationPattern]:
        """
        Detect outcome patterns from session logs, goals, and audit findings.

        Unlike command-based detection, this reads WHAT was learned/left open:
        - SESSION_LOG_*.md 'Known Gaps' → pending work / recurring issues
        - data/goals.json pending milestones → tracked next steps
        - RLS_AUDIT.md / schema drift findings → security/reliability gaps

        Maps to PatternType.MANUAL_WORKAROUND (manual step to automate)
        or PatternType.ERROR_PRONE (recurring failure/drift).
        """
        patterns = []
        cutoff = datetime.now() - timedelta(hours=hours)

        def _classify(text: str) -> PatternType:
            t = text.lower()
            if any(k in t for k in ["missing", "drift", "leak", "fail", "bug", "broken", "404", "gap", "rls", "audit", "secur", "policy", "vulnerab"]):
                return PatternType.ERROR_PRONE
            return PatternType.MANUAL_WORKAROUND

        def _make_pattern(
            desc: str,
            source: str,
            confidence: float = 0.7,
            extra_metadata: Optional[Dict[str, Any]] = None,
        ) -> AutomationPattern:
            ptype = _classify(desc)
            # Outcome patterns represent real recurring manual work / risk —
            # estimate higher impact than trivial command repetition
            time_saved = 45.0 if ptype == PatternType.ERROR_PRONE else 25.0
            metadata = {"source": source, "outcome_pattern": True}
            if extra_metadata:
                metadata.update(extra_metadata)
            return AutomationPattern(
                pattern_type=ptype,
                description=f"[{source}] {desc[:100]}",
                estimated_time_saved_minutes=time_saved,
                confidence=confidence,
                evidence=[f"Source: {source}"],
                metadata=metadata,
            )

        # 1. SESSION_LOG_*.md — Known Gaps sections
        try:
            for log in sorted(self.workspace_path.glob("SESSION_LOG_*.md")):
                # Only recent logs (filename date within window)
                m = re.search(r"(\d{4}-\d{2}-\d{2})", log.name)
                if m:
                    try:
                        log_date = datetime.strptime(m.group(1), "%Y-%m-%d")
                        if log_date < cutoff:
                            continue
                    except ValueError:
                        pass
                text = log.read_text(encoding="utf-8", errors="replace")
                gap_match = re.search(
                    r"##\s+Known Gaps[^\n]*\n(.*?)(?=\n##\s|\Z)",
                    text, re.DOTALL | re.IGNORECASE,
                )
                if gap_match:
                    for line in gap_match.group(1).splitlines():
                        line = line.strip()
                        bm = re.match(r"^(?:[-*]|\d+[.)])\s+(.+)", line)
                        if bm:
                            item = re.sub(r"^[✅❌⚠️🔧🧠👁️📊🔍🚀⏸️🗑️🎯📋⬜]+\s*", "", bm.group(1)).strip()
                            if len(item) > 10:
                                patterns.append(_make_pattern(item, log.name, 0.75))
        except Exception as e:
            print(f"⚠️ Error reading session logs: {e}")

        # 2. data/goals.json — pending milestones
        try:
            goals_file = self.workspace_path / "data" / "goals.json"
            if goals_file.exists():
                goals_data = json.loads(goals_file.read_text())
                for goal in goals_data.get("goals", []):
                    if goal.get("status") != "active":
                        continue
                    for ms in goal.get("milestones", []):
                        if ms.get("status") == "pending":
                            title = re.sub(r"^[⬜✅❌⚠️🔧🧠👁️📊🔍🚀⏸️🗑️🎯📋]+\s*", "", ms.get("title", ""))
                            if len(title) > 10:
                                patterns.append(_make_pattern(
                                    f"Goal '{goal['title']}': {title}",
                                    "goals.json", 0.8,
                                ))
        except Exception as e:
            print(f"⚠️ Error reading goals.json: {e}")

        # 3. Audit/security findings — RLS_AUDIT.md uncovered tables only
        try:
            for audit_file in ["RLS_AUDIT.md"]:
                audit_path = self.workspace_path / audit_file
                if audit_path.exists():
                    text = audit_path.read_text(encoding="utf-8", errors="replace")
                    for tbl in extract_rls_tables(text):
                        patterns.append(_make_pattern(
                            f"RLS audit: table '{tbl}' needs policy review",
                            audit_file, 0.85,
                            extra_metadata={
                                "rls_audit": True,
                                "rls_table": tbl,
                            },
                        ))
        except Exception as e:
            print(f"⚠️ Error reading audit files: {e}")

        # Deduplicate by description
        seen = set()
        unique = []
        for p in patterns:
            key = p.description[:80]
            if key not in seen:
                seen.add(key)
                unique.append(p)

        if unique:
            print(f"📊 Outcome patterns detected: {len(unique)}")
        return unique

    def _normalize_command(self, cmd: str) -> str:
        """
        Normalize command for comparison (remove args, keep base)
        """
        # Remove common arguments
        cmd = cmd.strip()
        
        # Remove flags and their values
        cmd = re.sub(r'\s+-[a-zA-Z-]+\s+\S+', '', cmd)
        cmd = re.sub(r'\s+-[a-zA-Z-]+', '', cmd)
        
        # Remove file paths (common args)
        cmd = re.sub(r'\s+/[^\s]+', '', cmd)
        
        # Remove Python script arguments
        if 'python' in cmd or '.py' in cmd:
            parts = cmd.split()
            if parts:
                # Keep only the python part and script name
                base = [p for p in parts if 'python' in p or p.endswith('.py')]
                if base:
                    return ' '.join(base)
        
        return cmd.strip()
    
    async def _find_slow_operations(self, hours: int, threshold_sec: float) -> List[Tuple[str, float, float]]:
        """
        Find high-latency operations
        
        Looks in:
        - performance_results/
        - app.log for timing patterns
        - Metrics from metrics_manager
        """
        slow_ops = []
        
        # 1. Check performance_history.json
        perf_file = self.workspace_path / "performance_results" / "performance_history.json"
        if perf_file.exists():
            try:
                with open(perf_file, 'r') as f:
                    history = json.load(f)
                
                # Analyze operation timings
                operation_times: Dict[str, List[float]] = {}
                for entry in history if isinstance(history, list) else []:
                    if isinstance(entry, dict):
                        op = entry.get('operation', entry.get('op', 'unknown'))
                        duration = entry.get('duration_ms', entry.get('time', 0))
                        if duration:
                            if op not in operation_times:
                                operation_times[op] = []
                            operation_times[op].append(duration / 1000)  # Convert to seconds
                
                # Find slow operations
                for op, times in operation_times.items():
                    if len(times) >= 3:
                        avg_time = sum(times) / len(times)
                        max_time = max(times)
                        if avg_time > threshold_sec:
                            slow_ops.append((op, avg_time, max_time))
                
                # Sort by average time
                slow_ops.sort(key=lambda x: x[1], reverse=True)
            except Exception as e:
                print(f"⚠️ Error reading performance history: {e}")
        
        # 2. Parse app.log for timing patterns
        app_log = self.workspace_path / "app.log"
        if app_log.exists():
            try:
                operation_times = {}
                with open(app_log, 'r') as f:
                    for line in f:
                        # Look for timing patterns like "completed in X.XXs" or "took Xms"
                        match = re.search(r'(\w+)\s+(?:completed|took|finished)\s+in\s+([\d.]+)(ms|s)', line, re.IGNORECASE)
                        if match:
                            op = match.group(1)
                            duration = float(match.group(2))
                            unit = match.group(3)
                            if unit == 'ms':
                                duration /= 1000
                            
                            if op not in operation_times:
                                operation_times[op] = []
                            operation_times[op].append(duration)
                
                for op, times in operation_times.items():
                    if len(times) >= 3:
                        avg_time = sum(times) / len(times)
                        max_time = max(times)
                        if avg_time > threshold_sec:
                            slow_ops.append((op, avg_time, max_time))
            except Exception:
                pass
        
        return slow_ops[:10]  # Return top 10
    
    async def _find_error_patterns(self, hours: int) -> List[Tuple[str, float, int]]:
        """
        Find error-prone manual steps
        
        Looks in:
        - app.log for ERROR patterns
        - Logs in logs/
        - Recent failures in knowledge_base/
        """
        error_patterns = []
        
        # 1. Check app.log for error patterns
        app_log = self.workspace_path / "app.log"
        if app_log.exists():
            try:
                operation_attempts: Dict[str, Dict] = {}
                
                with open(app_log, 'r') as f:
                    for line in f:
                        # Look for ERROR patterns
                        if 'ERROR' in line or 'error' in line.lower():
                            # Extract operation context (previous line or same line)
                            match = re.search(r'(\w+)\s+(?:failed|error|exception)', line, re.IGNORECASE)
                            if match:
                                op = match.group(1)
                                if op not in operation_attempts:
                                    operation_attempts[op] = {"attempts": 0, "errors": 0}
                                operation_attempts[op]["errors"] += 1
                        
                        # Count attempts (success + error lines)
                        match = re.search(r'(\w+)\s+(?:completed|succeeded|failed)', line, re.IGNORECASE)
                        if match:
                            op = match.group(1)
                            if op not in operation_attempts:
                                operation_attempts[op] = {"attempts": 0, "errors": 0}
                            operation_attempts[op]["attempts"] += 1
                
                # Calculate error rates
                for op, stats in operation_attempts.items():
                    if stats["attempts"] >= 5:
                        error_rate = stats["errors"] / stats["attempts"]
                        error_patterns.append((op, error_rate, stats["attempts"]))
                
                # Sort by error rate
                error_patterns.sort(key=lambda x: x[1], reverse=True)
            except Exception as e:
                print(f"⚠️ Error analyzing app.log: {e}")
        
        # 2. Check knowledge_base for failures
        kb_dir = self.workspace_path / "knowledge_base"
        if kb_dir.exists():
            try:
                failure_files = list(kb_dir.glob("failure_*.json"))
                if len(failure_files) >= 3:
                    # This indicates recurring failures
                    error_patterns.append((
                        "knowledge_base_failures",
                        min(0.5, len(failure_files) / 20),
                        len(failure_files)
                    ))
            except Exception:
                pass
        
        return error_patterns[:10]
    
    async def _find_resource_waste(self, hours: int) -> List[Tuple[str, Dict]]:
        """
        Detect resource waste patterns
        """
        waste_patterns = []
        
        # 1. Check for large log files that aren't being rotated
        logs_dir = self.workspace_path / "logs"
        if logs_dir.exists():
            try:
                total_size = 0
                log_files = list(logs_dir.glob("*.log"))
                for log_file in log_files:
                    total_size += log_file.stat().st_size
                
                # If logs > 100MB, flag as resource waste
                if total_size > 100 * 1024 * 1024:  # 100MB
                    waste_patterns.append((
                        f"Unrotated log files consuming {total_size / (1024*1024):.1f}MB",
                        {
                            "wasted_minutes": 5,  # Time spent waiting for log operations
                            "confidence": 0.8,
                            "evidence": [f"{len(log_files)} log files, total {total_size / (1024*1024):.1f}MB"],
                            "recommended_action": "Implement log rotation"
                        }
                    ))
            except Exception:
                pass
        
        # 2. Check for duplicate backups
        backups_dir = self.workspace_path / ".ai_backups"
        if backups_dir.exists():
            try:
                backup_dirs = [d for d in backups_dir.iterdir() if d.is_dir()]
                if len(backup_dirs) > 10:
                    waste_patterns.append((
                        f"Excessive backups ({len(backup_dirs)} directories)",
                        {
                            "wasted_minutes": 10,
                            "confidence": 0.7,
                            "evidence": [f"{len(backup_dirs)} backup directories in .ai_backups"],
                            "recommended_action": "Implement backup retention policy"
                        }
                    ))
            except Exception:
                pass
        
        return waste_patterns
    
    async def _find_user_friction(self, hours: int) -> List[Tuple[str, Dict]]:
        """
        Detect user friction points
        """
        friction_points = []
        
        # 1. Check for recurring manual interventions in decision logs
        decisions_file = self.workspace_path / ".ai_memory" / "decisions.json"
        if decisions_file.exists():
            try:
                with open(decisions_file, 'r') as f:
                    decisions = json.load(f)
                
                # Count pending decisions (indicates user needed to intervene)
                pending_count = sum(1 for d in decisions if isinstance(d, dict) and d.get('outcome') == 'pending')
                
                if pending_count > 5:
                    friction_points.append((
                        f"{pending_count} pending decisions requiring manual intervention",
                        {
                            "friction_minutes": pending_count * 3,  # 3 min per decision
                            "confidence": 0.75,
                            "evidence": [f"{pending_count} pending decisions in .ai_memory/decisions.json"],
                            "recommended_action": "Automate decision resolution for common patterns"
                        }
                    ))
            except Exception:
                pass
        
        # 2. Check for manual workarounds in session memory
        session_files = list(self.workspace_path.glob(".session_memory_*.json"))
        if len(session_files) > 5:
            friction_points.append((
                f"Multiple session files ({len(session_files)}) indicate fragmented workflow",
                {
                    "friction_minutes": len(session_files) * 2,
                    "confidence": 0.6,
                    "evidence": [f"{len(session_files)} session memory files"],
                    "recommended_action": "Consolidate session management"
                }
            ))
        
        return friction_points
    
    async def get_detection_summary(self) -> Dict[str, Any]:
        """
        Get summary of what the Observer detected
        """
        if not self.patterns_detected:
            return {"message": "No patterns detected yet. Run scan_for_opportunities() first."}
        
        by_type = {}
        for pattern in self.patterns_detected:
            pt = pattern.pattern_type.value
            if pt not in by_type:
                by_type[pt] = []
            by_type[pt].append(pattern)
        
        return {
            "total_opportunities": len(self.patterns_detected),
            "by_type": {k: len(v) for k, v in by_type.items()},
            "top_opportunity": self.patterns_detected[0].description if self.patterns_detected else None,
            "total_estimated_savings_minutes": sum(p.estimated_time_saved_minutes for p in self.patterns_detected)
        }


# Convenience function for quick testing
async def test_observer():
    """Test the ObserverAgent"""
    observer = ObserverAgent(
        metrics_endpoint="http://localhost:8000/metrics",
        log_path=Path("logs"),
        workspace_path=Path.cwd()
    )
    
    print("👁️ ObserverAgent scanning for automation opportunities...")
    opportunities = await observer.scan_for_opportunities(time_window_hours=24)
    
    print(f"\n📊 Found {len(opportunities)} automation opportunities:")
    for i, opp in enumerate(opportunities[:5], 1):
        print(f"\n{i}. [{opp.pattern_type.value}] {opp.description}")
        print(f"   ⏱️  Estimated savings: {opp.estimated_time_saved_minutes:.1f} minutes")
        print(f"   🎯 Confidence: {opp.confidence:.1%}")
    
    summary = await observer.get_detection_summary()
    print(f"\n📈 Total estimated savings: {summary.get('total_estimated_savings_minutes', 0):.1f} minutes")
    
    return opportunities


if __name__ == "__main__":
    asyncio.run(test_observer())
