#!/usr/bin/env python3
"""
🚨 AI Agency Comprehensive Error Handler
Advanced error detection, analysis, and automated resolution system
"""

import os
import sys
import subprocess
import json
import time
import re
import psutil
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/error_handler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ErrorType(Enum):
    DOCKER_DAEMON = "docker_daemon"
    ENVIRONMENT = "environment"
    DOCKER_COMPOSE = "docker_compose"
    SYSTEM_RESOURCES = "system_resources"
    NETWORK = "network"
    DOCKER_IMAGES = "docker_images"
    PERMISSIONS = "permissions"
    DEPENDENCIES = "dependencies"
    CONFIGURATION = "configuration"

class ErrorSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class ErrorPattern:
    name: str
    pattern: str
    error_type: ErrorType
    severity: ErrorSeverity
    description: str
    auto_fix: bool
    fix_commands: List[str]
    prerequisites: List[str]

@dataclass
class ErrorDetection:
    timestamp: str
    error_type: ErrorType
    severity: ErrorSeverity
    message: str
    context: Dict[str, Any]
    pattern_match: Optional[str]
    suggested_fix: Optional[str]
    auto_fixable: bool

class ComprehensiveErrorHandler:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.error_patterns = self._initialize_error_patterns()
        self.error_history = []
        self.system_info = self._get_system_info()
        
    def _initialize_error_patterns(self) -> List[ErrorPattern]:
        """Initialize known error patterns"""
        return [
            # Docker Daemon Errors
            ErrorPattern(
                name="docker_daemon_not_running",
                pattern=r"Cannot connect to the Docker daemon",
                error_type=ErrorType.DOCKER_DAEMON,
                severity=ErrorSeverity.CRITICAL,
                description="Docker daemon is not running or not accessible",
                auto_fix=True,
                fix_commands=[
                    "open -a Docker" if sys.platform == "darwin" else "sudo systemctl start docker"
                ],
                prerequisites=[]
            ),
            ErrorPattern(
                name="docker_permission_denied",
                pattern=r"permission denied while trying to connect to the Docker daemon socket",
                error_type=ErrorType.PERMISSIONS,
                severity=ErrorSeverity.HIGH,
                description="User doesn't have permission to access Docker",
                auto_fix=True,
                fix_commands=[
                    "sudo usermod -aG docker $USER",
                    "newgrp docker"
                ],
                prerequisites=["sudo"]
            ),
            
            # Environment Variable Errors
            ErrorPattern(
                name="missing_env_file",
                pattern=r"\.env.*not found",
                error_type=ErrorType.ENVIRONMENT,
                severity=ErrorSeverity.HIGH,
                description="Environment configuration file is missing",
                auto_fix=True,
                fix_commands=[
                    "cp .env.example .env"
                ],
                prerequisites=[]
            ),
            ErrorPattern(
                name="missing_env_var",
                pattern=r"The \"([A-Z_]+)\" variable is not set",
                error_type=ErrorType.ENVIRONMENT,
                severity=ErrorSeverity.MEDIUM,
                description="Required environment variable is not set",
                auto_fix=False,
                fix_commands=[
                    "echo '{var}=your_value_here' >> .env"
                ],
                prerequisites=[]
            ),
            
            # Docker Compose Errors
            ErrorPattern(
                name="compose_version_obsolete",
                pattern=r"the attribute `version` is obsolete",
                error_type=ErrorType.CONFIGURATION,
                severity=ErrorSeverity.LOW,
                description="Docker Compose version attribute is obsolete",
                auto_fix=True,
                fix_commands=[
                    "sed -i '' '/^version:/d' docker-compose.yml"
                ],
                prerequisites=[]
            ),
            ErrorPattern(
                name="compose_config_error",
                pattern=r"docker-compose.*config.*error",
                error_type=ErrorType.DOCKER_COMPOSE,
                severity=ErrorSeverity.HIGH,
                description="Docker Compose configuration has syntax errors",
                auto_fix=False,
                fix_commands=[
                    "docker-compose config"
                ],
                prerequisites=[]
            ),
            
            # System Resource Errors
            ErrorPattern(
                name="insufficient_memory",
                pattern=r"out of memory|insufficient memory|memory allocation",
                error_type=ErrorType.SYSTEM_RESOURCES,
                severity=ErrorSeverity.HIGH,
                description="System has insufficient memory",
                auto_fix=False,
                fix_commands=[
                    "free -h",
                    "ps aux --sort=-%mem | head -10"
                ],
                prerequisites=[]
            ),
            ErrorPattern(
                name="disk_space_full",
                pattern=r"No space left on device|disk full",
                error_type=ErrorType.SYSTEM_RESOURCES,
                severity=ErrorSeverity.CRITICAL,
                description="System has insufficient disk space",
                auto_fix=False,
                fix_commands=[
                    "df -h",
                    "du -sh * | sort -hr | head -10"
                ],
                prerequisites=[]
            ),
            
            # Network Errors
            ErrorPattern(
                name="port_already_in_use",
                pattern=r"Port.*already in use|address already in use",
                error_type=ErrorType.NETWORK,
                severity=ErrorSeverity.MEDIUM,
                description="Required port is already in use",
                auto_fix=False,
                fix_commands=[
                    "lsof -i :{port}",
                    "netstat -tulpn | grep :{port}"
                ],
                prerequisites=[]
            ),
            
            # Docker Image Errors
            ErrorPattern(
                name="image_not_found",
                pattern=r"unable to get image|image not found",
                error_type=ErrorType.DOCKER_IMAGES,
                severity=ErrorSeverity.MEDIUM,
                description="Docker image is not available",
                auto_fix=True,
                fix_commands=[
                    "docker-compose build",
                    "docker-compose pull"
                ],
                prerequisites=[]
            ),
            
            # Dependency Errors
            ErrorPattern(
                name="command_not_found",
                pattern=r"command not found|No such file or directory",
                error_type=ErrorType.DEPENDENCIES,
                severity=ErrorSeverity.HIGH,
                description="Required command/tool is not installed",
                auto_fix=False,
                fix_commands=[
                    "brew install {command}" if sys.platform == "darwin" else "sudo apt-get install {command}"
                ],
                prerequisites=[]
            )
        ]
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information"""
        return {
            "platform": sys.platform,
            "python_version": sys.version,
            "cpu_count": psutil.cpu_count(),
            "memory_total": psutil.virtual_memory().total,
            "memory_available": psutil.virtual_memory().available,
            "disk_total": psutil.disk_usage('/').total,
            "disk_free": psutil.disk_usage('/').free,
            "load_average": psutil.getloadavg() if hasattr(psutil, 'getloadavg') else None,
            "boot_time": psutil.boot_time(),
        }
    
    def analyze_error(self, error_output: str, context: Dict[str, Any] = None) -> ErrorDetection:
        """Analyze error output and detect patterns"""
        if context is None:
            context = {}
        
        detected_error = None
        best_match = None
        highest_severity = ErrorSeverity.LOW
        
        # Check against all patterns
        for pattern in self.error_patterns:
            match = re.search(pattern.pattern, error_output, re.IGNORECASE)
            if match:
                severity_value = {
                    ErrorSeverity.LOW: 1,
                    ErrorSeverity.MEDIUM: 2,
                    ErrorSeverity.HIGH: 3,
                    ErrorSeverity.CRITICAL: 4
                }[pattern.severity]
                
                current_highest = {
                    ErrorSeverity.LOW: 1,
                    ErrorSeverity.MEDIUM: 2,
                    ErrorSeverity.HIGH: 3,
                    ErrorSeverity.CRITICAL: 4
                }[highest_severity]
                
                if severity_value > current_highest:
                    detected_error = ErrorDetection(
                        timestamp=datetime.now().isoformat(),
                        error_type=pattern.error_type,
                        severity=pattern.severity,
                        message=error_output,
                        context=context,
                        pattern_match=pattern.name,
                        suggested_fix=pattern.description,
                        auto_fixable=pattern.auto_fix
                    )
                    best_match = pattern
                    highest_severity = pattern.severity
        
        # If no pattern matched, create generic error detection
        if detected_error is None:
            detected_error = ErrorDetection(
                timestamp=datetime.now().isoformat(),
                error_type=ErrorType.CONFIGURATION,
                severity=ErrorSeverity.MEDIUM,
                message=error_output,
                context=context,
                pattern_match=None,
                suggested_fix="Manual investigation required",
                auto_fixable=False
            )
        
        self.error_history.append(detected_error)
        return detected_error
    
    def execute_command(self, command: str, timeout: int = 60) -> Tuple[bool, str, str]:
        """Execute command safely with timeout"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.project_root
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def auto_fix_error(self, error_detection: ErrorDetection) -> Tuple[bool, str]:
        """Attempt to automatically fix an error"""
        if not error_detection.auto_fixable:
            return False, "Error is not auto-fixable"
        
        # Find the matching pattern
        pattern = None
        for p in self.error_patterns:
            if p.name == error_detection.pattern_match:
                pattern = p
                break
        
        if not pattern:
            return False, "No fix pattern found"
        
        # Check prerequisites
        for prereq in pattern.prerequisites:
            if prereq == "sudo":
                # Check if user has sudo privileges
                success, _, _ = self.execute_command("sudo -n true", 5)
                if not success:
                    return False, "Sudo privileges required for auto-fix"
        
        # Execute fix commands
        for command in pattern.fix_commands:
            success, stdout, stderr = self.execute_command(command)
            if not success:
                logger.error(f"Auto-fix command failed: {command}")
                logger.error(f"Error: {stderr}")
                return False, f"Auto-fix failed: {stderr}"
            
            logger.info(f"Auto-fix command succeeded: {command}")
        
        return True, f"Successfully applied auto-fix for {pattern.name}"
    
    def run_comprehensive_check(self) -> Dict[str, Any]:
        """Run comprehensive system check"""
        check_results = {
            "timestamp": datetime.now().isoformat(),
            "system_info": self.system_info,
            "checks": {},
            "errors": [],
            "warnings": [],
            "recommendations": []
        }
        
        # Docker Daemon Check
        success, stdout, stderr = self.execute_command("docker info", 10)
        if not success:
            error = self.analyze_error(stderr, {"check": "docker_daemon"})
            check_results["errors"].append(asdict(error))
        else:
            check_results["checks"]["docker_daemon"] = "healthy"
        
        # Environment Check
        env_file = self.project_root / ".env"
        if not env_file.exists():
            error = self.analyze_error(".env file not found", {"check": "environment"})
            check_results["errors"].append(asdict(error))
        else:
            check_results["checks"]["environment"] = "file_exists"
            
            # Check required variables
            required_vars = ["POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "DATABASE_URL"]
            missing_vars = []
            
            try:
                with open(env_file, 'r') as f:
                    env_content = f.read()
                    for var in required_vars:
                        if var not in env_content or not env_content.split(f"{var}=")[1].split("\n")[0].strip():
                            missing_vars.append(var)
            except Exception:
                missing_vars = required_vars
            
            if missing_vars:
                error = self.analyze_error(f"Missing environment variables: {', '.join(missing_vars)}", {"check": "environment"})
                check_results["errors"].append(asdict(error))
            else:
                check_results["checks"]["environment"] = "configured"
        
        # Docker Compose Check
        compose_file = self.project_root / "docker-compose.yml"
        if not compose_file.exists():
            error = self.analyze_error("docker-compose.yml not found", {"check": "docker_compose"})
            check_results["errors"].append(asdict(error))
        else:
            success, stdout, stderr = self.execute_command("docker-compose config", 30)
            if not success:
                error = self.analyze_error(stderr, {"check": "docker_compose"})
                check_results["errors"].append(asdict(error))
            else:
                check_results["checks"]["docker_compose"] = "valid"
        
        # System Resources Check
        memory_gb = self.system_info["memory_total"] / (1024**3)
        disk_gb = self.system_info["disk_free"] / (1024**3)
        
        if memory_gb < 4:
            check_results["warnings"].append(f"Low memory: {memory_gb:.1f}GB (8GB+ recommended)")
        elif memory_gb < 8:
            check_results["warnings"].append(f"Moderate memory: {memory_gb:.1f}GB (8GB+ recommended)")
        
        if disk_gb < 5:
            check_results["errors"].append(f"Low disk space: {disk_gb:.1f}GB free (20GB+ recommended)")
        elif disk_gb < 20:
            check_results["warnings"].append(f"Moderate disk space: {disk_gb:.1f}GB free (20GB+ recommended)")
        
        check_results["checks"]["system_resources"] = {
            "memory_gb": memory_gb,
            "disk_free_gb": disk_gb
        }
        
        return check_results
    
    def generate_error_report(self) -> Dict[str, Any]:
        """Generate comprehensive error report"""
        return {
            "timestamp": datetime.now().isoformat(),
            "system_info": self.system_info,
            "error_patterns_count": len(self.error_patterns),
            "error_history_count": len(self.error_history),
            "recent_errors": [asdict(error) for error in self.error_history[-10:]],
            "error_types": list(set(error.error_type.value for error in self.error_history)),
            "severity_distribution": {
                severity.value: len([e for e in self.error_history if e.severity == severity])
                for severity in ErrorSeverity
            }
        }
    
    def save_error_history(self) -> None:
        """Save error history to file"""
        history_file = self.project_root / "logs" / "error_history.json"
        history_file.parent.mkdir(exist_ok=True)
        
        with open(history_file, 'w') as f:
            json.dump([asdict(error) for error in self.error_history], f, indent=2)
    
    def load_error_history(self) -> None:
        """Load error history from file"""
        history_file = self.project_root / "logs" / "error_history.json"
        
        if history_file.exists():
            try:
                with open(history_file, 'r') as f:
                    history_data = json.load(f)
                    self.error_history = [
                        ErrorDetection(**error_data) for error_data in history_data
                    ]
            except Exception as e:
                logger.error(f"Failed to load error history: {e}")

def main():
    """Main error handler function"""
    handler = ComprehensiveErrorHandler()
    
    # Load existing history
    handler.load_error_history()
    
    print("🚨 AI Agency Comprehensive Error Handler")
    print("=====================================")
    
    # Run comprehensive check
    print("\n🔍 Running comprehensive system check...")
    check_results = handler.run_comprehensive_check()
    
    print(f"\n📊 System Check Results:")
    print(f"  Timestamp: {check_results['timestamp']}")
    print(f"  Errors: {len(check_results['errors'])}")
    print(f"  Warnings: {len(check_results['warnings'])}")
    
    if check_results['errors']:
        print(f"\n🚨 Errors Found:")
        for error in check_results['errors']:
            print(f"  ❌ {error['message']}")
            if error.get('auto_fixable'):
                print(f"     ✅ Auto-fixable")
    
    if check_results['warnings']:
        print(f"\n⚠️  Warnings:")
        for warning in check_results['warnings']:
            print(f"  ⚠️  {warning}")
    
    # Attempt auto-fixes
    if check_results['errors']:
        print(f"\n🔧 Attempting auto-fixes...")
        fixed_count = 0
        
        for error_data in check_results['errors']:
            if error_data.get('auto_fixable'):
                error = ErrorDetection(**error_data)
                success, message = handler.auto_fix_error(error)
                if success:
                    print(f"  ✅ Fixed: {message}")
                    fixed_count += 1
                else:
                    print(f"  ❌ Failed: {message}")
        
        print(f"\n📊 Auto-fix Results: {fixed_count}/{len(check_results['errors'])} fixed")
    
    # Generate and save report
    report = handler.generate_error_report()
    handler.save_error_history()
    
    print(f"\n📋 Error Report:")
    print(f"  Total errors in history: {report['error_history_count']}")
    print(f"  Error types encountered: {', '.join(report['error_types'])}")
    print(f"  Severity distribution: {report['severity_distribution']}")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    if len(check_results['errors']) == 0:
        print(f"  ✅ System is healthy and ready for deployment!")
        print(f"  🚀 Run: ./scripts/deploy_ai_agency.sh")
    else:
        print(f"  🔧 Address remaining errors before deployment")
        print(f"  📄 Check logs/error_handler.log for detailed information")

if __name__ == "__main__":
    main()
