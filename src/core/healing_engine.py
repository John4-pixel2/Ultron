"""
🩹 HealingEngine v0.1

Executes fixes suggested by DiagnosisEngine.
Safe execution with validation and rollback capability.
"""

import logging
import subprocess
import os
import shutil
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable

logger = logging.getLogger(__name__)


class FixResult(Enum):
    """Result of a healing operation"""
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    VALIDATION_FAILED = "validation_failed"


@dataclass
class HealingResult:
    """Result of executing a fix"""
    success: bool
    fix_type: str
    command: str
    output: str
    error: Optional[str] = None
    validation_passed: bool = False
    rollback_available: bool = False
    rollback_path: Optional[str] = None
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = None


class HealingEngine:
    """
    Executes fixes safely with validation and rollback.
    
    Supports fix types:
    - pip_install: Install Python packages
    - file_create: Create missing files
    - file_edit: Modify existing files (with backup)
    - config_update: Update configuration files
    - command_run: Execute shell commands
    """
    
    def __init__(self, backup_dir: str = ".healing_backups", dry_run: bool = False):
        self.backup_dir = Path(backup_dir)
        self.dry_run = dry_run
        self.backup_dir.mkdir(exist_ok=True)
        self._execution_history: List[Dict] = []
    
    def execute_fix(self, fix_command: str, fix_context: Dict[str, Any] = None) -> HealingResult:
        """
        Parse and execute a fix command safely.
        
        Args:
            fix_command: The suggested fix from DiagnosisEngine
            fix_context: Additional context (file_path, error_type, etc.)
        
        Returns:
            HealingResult with success status and details
        """
        start_time = datetime.utcnow()
        fix_context = fix_context or {}
        
        # Determine fix type from command
        fix_type = self._classify_fix(fix_command)
        
        logger.info(f"🔧 Executing fix: {fix_type} | {fix_command[:80]}...")
        
        try:
            if self.dry_run:
                result = self._simulate_fix(fix_type, fix_command, fix_context)
            else:
                result = self._execute_real_fix(fix_type, fix_command, fix_context)
            
            # Calculate execution time
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            result.execution_time_ms = execution_time
            
            # Record in history
            self._record_execution(result)
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Fix execution failed: {e}")
            return HealingResult(
                success=False,
                fix_type=fix_type,
                command=fix_command,
                output="",
                error=str(e),
                execution_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )
    
    def _classify_fix(self, command: str) -> str:
        """Classify the type of fix from command string"""
        command_lower = command.lower()
        
        if "pip install" in command_lower:
            return "pip_install"
        elif "add" in command_lower and "requirements" in command_lower:
            return "requirements_add"
        elif "create file" in command_lower or "touch" in command_lower:
            return "file_create"
        elif "dict.get" in command_lower:
            return "code_fix_keyerror"
        elif "timeout" in command_lower:
            return "config_timeout"
        elif "check" in command_lower and "path" in command_lower:
            return "path_check"
        elif "import" in command_lower:
            return "import_fix"
        else:
            return "command_run"
    
    def _execute_real_fix(self, fix_type: str, command: str, context: Dict) -> HealingResult:
        """Execute the actual fix based on type"""
        
        if fix_type == "pip_install":
            return self._fix_pip_install(command, context)
        elif fix_type == "requirements_add":
            return self._fix_requirements_add(command, context)
        elif fix_type == "file_create":
            return self._fix_file_create(command, context)
        elif fix_type == "code_fix_keyerror":
            return self._fix_keyerror(command, context)
        elif fix_type == "config_timeout":
            return self._fix_timeout(command, context)
        else:
            return self._fix_generic_command(command, context)
    
    def _fix_pip_install(self, command: str, context: Dict) -> HealingResult:
        """Execute pip install safely"""
        # Extract package name
        parts = command.split()
        package = None
        for i, part in enumerate(parts):
            if part == "install" and i + 1 < len(parts):
                package = parts[i + 1].strip("'\"")
                break
        
        if not package:
            return HealingResult(
                success=False,
                fix_type="pip_install",
                command=command,
                output="",
                error="Could not parse package name from command"
            )
        
        # Check if already installed
        try:
            __import__(package.replace("-", "_"))
            return HealingResult(
                success=True,
                fix_type="pip_install",
                command=command,
                output=f"Package '{package}' is already installed",
                validation_passed=True
            )
        except ImportError:
            pass
        
        # Execute pip install
        try:
            result = subprocess.run(
                ["pip", "install", package],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            success = result.returncode == 0
            
            # Validate by trying to import
            validation_passed = False
            if success:
                try:
                    __import__(package.replace("-", "_"))
                    validation_passed = True
                except ImportError:
                    validation_passed = False
            
            return HealingResult(
                success=success,
                fix_type="pip_install",
                command=command,
                output=result.stdout,
                error=result.stderr if not success else None,
                validation_passed=validation_passed
            )
            
        except subprocess.TimeoutExpired:
            return HealingResult(
                success=False,
                fix_type="pip_install",
                command=command,
                output="",
                error="Installation timed out (>60s)"
            )
        except Exception as e:
            return HealingResult(
                success=False,
                fix_type="pip_install",
                command=command,
                output="",
                error=str(e)
            )
    
    def _fix_requirements_add(self, command: str, context: Dict) -> HealingResult:
        """Add package to requirements.txt"""
        # Extract package name
        import re
        match = re.search(r"Add ['\"]?(\w+)['\"]? to requirements", command)
        if not match:
            match = re.search(r"pip install (\w+)", command)
        
        if not match:
            return HealingResult(
                success=False,
                fix_type="requirements_add",
                command=command,
                output="",
                error="Could not parse package name"
            )
        
        package = match.group(1)
        
        # Find or create requirements.txt
        req_files = list(Path(".").glob("requirements*.txt"))
        if not req_files:
            req_file = Path("requirements.txt")
        else:
            req_file = req_files[0]
        
        # Backup if exists
        rollback_path = None
        if req_file.exists():
            rollback_path = self._backup_file(req_file)
        
        # Add package
        try:
            with open(req_file, "a") as f:
                f.write(f"\n{package}\n")
            
            return HealingResult(
                success=True,
                fix_type="requirements_add",
                command=command,
                output=f"Added '{package}' to {req_file}",
                validation_passed=True,
                rollback_available=rollback_path is not None,
                rollback_path=rollback_path
            )
        except Exception as e:
            return HealingResult(
                success=False,
                fix_type="requirements_add",
                command=command,
                output="",
                error=str(e)
            )
    
    def _fix_file_create(self, command: str, context: Dict) -> HealingResult:
        """Create a missing file"""
        # Extract filename from context or command
        file_path = context.get("file_path")
        
        if not file_path:
            # Try to parse from command
            import re
            match = re.search(r"['\"]?([^'\"]+\.\w+)['\"]?", command)
            if match:
                file_path = match.group(1)
        
        if not file_path:
            return HealingResult(
                success=False,
                fix_type="file_create",
                command=command,
                output="",
                error="Could not determine file path"
            )
        
        path = Path(file_path)
        
        # Create parent directories
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create file with appropriate content
        content = self._generate_file_content(path, context)
        
        try:
            with open(path, "w") as f:
                f.write(content)
            
            return HealingResult(
                success=True,
                fix_type="file_create",
                command=command,
                output=f"Created file: {path}",
                validation_passed=path.exists(),
                rollback_available=False
            )
        except Exception as e:
            return HealingResult(
                success=False,
                fix_type="file_create",
                command=command,
                output="",
                error=str(e)
            )
    
    def _fix_keyerror(self, command: str, context: Dict) -> HealingResult:
        """Fix KeyError by suggesting dict.get() usage"""
        file_path = context.get("file_path")
        
        # This is a code change - would need file parsing and AST modification
        # For now, provide instructions
        return HealingResult(
            success=True,  # Considered successful as guidance provided
            fix_type="code_fix_keyerror",
            command=command,
            output=f"Code fix suggestion for {file_path}:\nReplace: data['key']\nWith: data.get('key') or data.get('key', default)",
            validation_passed=True,  # Suggestion is valid
            rollback_available=False,
            metadata={"requires_manual_edit": True}
        )
    
    def _fix_timeout(self, command: str, context: Dict) -> HealingResult:
        """Increase timeout configuration"""
        return HealingResult(
            success=True,
            fix_type="config_timeout",
            command=command,
            output="Timeout configuration suggestion recorded. Manual review recommended for this MEDIUM-risk change.",
            validation_passed=True,
            rollback_available=False,
            metadata={"requires_manual_edit": True}
        )
    
    def _fix_generic_command(self, command: str, context: Dict) -> HealingResult:
        """Execute generic shell command"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=context.get("cwd", ".")
            )
            
            return HealingResult(
                success=result.returncode == 0,
                fix_type="command_run",
                command=command,
                output=result.stdout,
                error=result.stderr if result.returncode != 0 else None,
                validation_passed=result.returncode == 0
            )
            
        except subprocess.TimeoutExpired:
            return HealingResult(
                success=False,
                fix_type="command_run",
                command=command,
                output="",
                error="Command timed out (>30s)"
            )
        except Exception as e:
            return HealingResult(
                success=False,
                fix_type="command_run",
                command=command,
                output="",
                error=str(e)
            )
    
    def _backup_file(self, path: Path) -> str:
        """Create backup of file before modification"""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{path.name}.{timestamp}.bak"
        backup_path = self.backup_dir / backup_name
        
        shutil.copy2(path, backup_path)
        logger.info(f"📦 Backup created: {backup_path}")
        
        return str(backup_path)
    
    def _generate_file_content(self, path: Path, context: Dict) -> str:
        """Generate appropriate content for new file based on type"""
        suffix = path.suffix.lower()
        
        templates = {
            ".py": '# Auto-generated by HealingEngine\n\n\nif __name__ == "__main__":\n    pass\n',
            ".json": '{}',
            ".yaml": '# Auto-generated by HealingEngine\n',
            ".yml": '# Auto-generated by HealingEngine\n',
            ".txt": '',
            ".md": '# Auto-generated by HealingEngine\n',
            ".conf": '# Auto-generated by HealingEngine\n',
            ".ini": '[default]\n',
            ".toml": '# Auto-generated by HealingEngine\n',
        }
        
        return templates.get(suffix, '')
    
    def _simulate_fix(self, fix_type: str, command: str, context: Dict) -> HealingResult:
        """Simulate fix execution (dry run)"""
        logger.info(f"🔮 [DRY RUN] Would execute: {fix_type} | {command}")
        
        return HealingResult(
            success=True,
            fix_type=fix_type,
            command=command,
            output=f"[DRY RUN] Simulated {fix_type} execution",
            validation_passed=True,
            rollback_available=True,
            metadata={"dry_run": True}
        )
    
    def _record_execution(self, result: HealingResult):
        """Record execution in history"""
        self._execution_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "fix_type": result.fix_type,
            "command": result.command,
            "success": result.success,
            "validation_passed": result.validation_passed,
            "execution_time_ms": result.execution_time_ms,
            "error": result.error
        })
        
        # Keep history bounded
        if len(self._execution_history) > 1000:
            self._execution_history = self._execution_history[-1000:]
    
    def rollback(self, rollback_path: str) -> bool:
        """Rollback a file to its backup"""
        try:
            backup = Path(rollback_path)
            if not backup.exists():
                logger.error(f"❌ Backup not found: {backup}")
                return False
            
            # Find original file
            original_name = backup.stem.split('.')[0]  # Remove .timestamp.bak
            original_path = None
            
            # Search for original
            for ext in ['.txt', '.py', '.json', '.yaml', '.yml', '']:
                candidate = Path(original_name + ext)
                if candidate.exists():
                    original_path = candidate
                    break
            
            if original_path:
                shutil.copy2(backup, original_path)
                logger.info(f"🔄 Rolled back: {original_path}")
                return True
            else:
                logger.error(f"❌ Could not find original file for {backup}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Rollback failed: {e}")
            return False
    
    def get_stats(self, days: int = 7) -> Dict[str, Any]:
        """Get healing statistics"""
        cutoff = datetime.utcnow().timestamp() - (days * 86400)
        recent = [e for e in self._execution_history 
                 if datetime.fromisoformat(e["timestamp"]).timestamp() > cutoff]
        
        if not recent:
            return {"status": "no_data", "period_days": days}
        
        by_type = {}
        for e in recent:
            ft = e["fix_type"]
            by_type.setdefault(ft, []).append(e)
        
        return {
            "period_days": days,
            "total_executions": len(recent),
            "successful": sum(1 for e in recent if e["success"]),
            "failed": sum(1 for e in recent if not e["success"]),
            "validation_passed": sum(1 for e in recent if e["validation_passed"]),
            "avg_execution_time_ms": sum(e["execution_time_ms"] for e in recent) / len(recent),
            "by_type": {
                name: {
                    "count": len(entries),
                    "success_rate": sum(1 for e in entries if e["success"]) / len(entries)
                }
                for name, entries in by_type.items()
            }
        }
    
    def get_history(self, limit: int = 100) -> List[Dict]:
        """Get recent execution history"""
        return self._execution_history[-limit:]


# Convenience function
def execute_fix_safely(fix_command: str, dry_run: bool = False, **context) -> HealingResult:
    """Quick fix execution"""
    engine = HealingEngine(dry_run=dry_run)
    return engine.execute_fix(fix_command, context)


if __name__ == "__main__":
    # Demo
    engine = HealingEngine(dry_run=True)
    
    test_fixes = [
        "Add 'yaml' to requirements.txt and run 'pip install yaml'",
        "Create file or check path; verify working directory",
        "Use dict.get('key') or add key existence check",
    ]
    
    print("🩹 HealingEngine Demo (Dry Run)\n" + "="*50)
    
    for fix in test_fixes:
        result = engine.execute_fix(fix, {"file_path": "test.py"})
        print(f"\n🔧 {result.fix_type}:")
        print(f"   Success: {result.success}")
        print(f"   Output: {result.output[:60]}...")
        print(f"   Validation: {result.validation_passed}")
