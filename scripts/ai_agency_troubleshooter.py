#!/usr/bin/env python3
"""
🔧 AI Agency Comprehensive Troubleshooter
Automated error detection and resolution system
"""

import os
import sys
import subprocess
import json
import time
import platform
import socket
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

class Severity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

@dataclass
class Issue:
    category: str
    severity: Severity
    description: str
    solution: str
    auto_fixable: bool
    commands: List[str]

class AIAgencyTroubleshooter:
    def __init__(self):
        self.issues = []
        self.system_info = self.get_system_info()
        self.project_root = Path(__file__).parent.parent
        
    def get_system_info(self) -> Dict:
        """Collect comprehensive system information"""
        return {
            "platform": platform.system(),
            "platform_release": platform.release(),
            "platform_version": platform.version(),
            "architecture": platform.machine(),
            "hostname": socket.gethostname(),
            "ip_address": socket.gethostbyname(socket.gethostname()),
            "processor": platform.processor(),
            "ram": self.get_ram_info(),
            "disk": self.get_disk_info(),
        }
    
    def get_ram_info(self) -> Dict:
        """Get RAM information"""
        try:
            if platform.system() == "Darwin":  # macOS
                result = subprocess.run(['sysctl', 'hw.memsize'], capture_output=True, text=True)
                mem_bytes = int(result.stdout.split(':')[1].strip())
                return {
                    "total": mem_bytes,
                    "total_gb": mem_bytes / (1024**3)
                }
            else:  # Linux
                with open('/proc/meminfo', 'r') as f:
                    meminfo = f.read()
                mem_total = int([line for line in meminfo.split('\n') if 'MemTotal' in line][0].split()[1])
                return {
                    "total": mem_total * 1024,
                    "total_gb": (mem_total * 1024) / (1024**3)
                }
        except:
            return {"total": 0, "total_gb": 0}
    
    def get_disk_info(self) -> Dict:
        """Get disk information"""
        try:
            stat = os.statvfs(self.project_root)
            total = stat.f_frsize * stat.f_blocks
            free = stat.f_frsize * stat.f_bavail
            return {
                "total": total,
                "total_gb": total / (1024**3),
                "free": free,
                "free_gb": free / (1024**3),
                "used": total - free,
                "used_gb": (total - free) / (1024**3)
            }
        except:
            return {"total": 0, "total_gb": 0, "free": 0, "free_gb": 0}
    
    def check_docker_daemon(self) -> List[Issue]:
        """Check Docker daemon status"""
        issues = []
        
        try:
            result = subprocess.run(['docker', 'info'], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                issues.append(Issue(
                    category="Docker",
                    severity=Severity.CRITICAL,
                    description="Docker daemon is not running",
                    solution="Start Docker Desktop or Docker daemon",
                    auto_fixable=False,
                    commands=[
                        "# On macOS: Start Docker Desktop",
                        "# On Linux: sudo systemctl start docker",
                        "# On Windows: Start Docker Desktop"
                    ]
                ))
            else:
                docker_info = result.stdout
                if "Server Version" in docker_info:
                    issues.append(Issue(
                        category="Docker",
                        severity=Severity.INFO,
                        description="Docker daemon is running",
                        solution="Docker is operational",
                        auto_fixable=True,
                        commands=["docker version"]
                    ))
        except subprocess.TimeoutExpired:
            issues.append(Issue(
                category="Docker",
                severity=Severity.CRITICAL,
                description="Docker command timeout",
                solution="Docker daemon may be hung or not responding",
                auto_fixable=False,
                commands=["sudo killall docker && sudo systemctl start docker"]
            ))
        except FileNotFoundError:
            issues.append(Issue(
                category="Docker",
                severity=Severity.CRITICAL,
                description="Docker is not installed",
                solution="Install Docker Desktop or Docker Engine",
                auto_fixable=False,
                commands=[
                    "# macOS: brew install --cask docker",
                    "# Ubuntu: sudo apt-get install docker.io docker-compose",
                    "# Download from: https://www.docker.com/products/docker-desktop"
                ]
            ))
        
        return issues
    
    def check_environment_variables(self) -> List[Issue]:
        """Check required environment variables"""
        issues = []
        
        required_vars = [
            "POSTGRES_DB",
            "POSTGRES_USER", 
            "POSTGRES_PASSWORD",
            "DATABASE_URL",
            "REDIS_URL",
            "JWT_SECRET"
        ]
        
        optional_vars = [
            "GROK_API_KEY",
            "OPENAI_API_KEY",
            "MASTERSCHOOL_JWT",
            "AWS_ACCESS_KEY_ID",
            "AWS_SECRET_ACCESS_KEY"
        ]
        
        env_file = self.project_root / ".env"
        if not env_file.exists():
            issues.append(Issue(
                category="Environment",
                severity=Severity.WARNING,
                description=".env file not found",
                solution="Create .env file from template",
                auto_fixable=True,
                commands=["cp .env.example .env"]
            ))
            return issues
        
        # Load environment variables
        env_vars = {}
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        env_vars[key.strip()] = value.strip()
        except Exception as e:
            issues.append(Issue(
                category="Environment",
                severity=Severity.ERROR,
                description=f"Error reading .env file: {e}",
                solution="Check .env file format",
                auto_fixable=False,
                commands=["cat .env"]
            ))
            return issues
        
        # Check required variables
        for var in required_vars:
            if var not in env_vars or not env_vars[var]:
                issues.append(Issue(
                    category="Environment",
                    severity=Severity.ERROR,
                    description=f"Required environment variable {var} is not set",
                    solution=f"Set {var} in .env file",
                    auto_fixable=False,
                    commands=[f"echo '{var}=your_value_here' >> .env"]
                ))
        
        # Check optional variables
        missing_optional = []
        for var in optional_vars:
            if var not in env_vars or not env_vars[var]:
                missing_optional.append(var)
        
        if missing_optional:
            issues.append(Issue(
                category="Environment",
                severity=Severity.WARNING,
                description=f"Optional environment variables not set: {', '.join(missing_optional)}",
                solution="Set optional variables for full functionality",
                auto_fixable=False,
                commands=[f"# Set these in .env: {', '.join(missing_optional)}"]
            ))
        
        return issues
    
    def check_docker_compose(self) -> List[Issue]:
        """Check Docker Compose configuration"""
        issues = []
        
        compose_file = self.project_root / "docker-compose.yml"
        if not compose_file.exists():
            issues.append(Issue(
                category="Docker Compose",
                severity=Severity.CRITICAL,
                description="docker-compose.yml not found",
                solution="Create docker-compose.yml file",
                auto_fixable=False,
                commands=["# Create docker-compose.yml with service definitions"]
            ))
            return issues
        
        try:
            # Check Docker Compose syntax
            result = subprocess.run(['docker-compose', 'config'], 
                                  capture_output=True, text=True, 
                                  cwd=self.project_root, timeout=30)
            
            if result.returncode != 0:
                issues.append(Issue(
                    category="Docker Compose",
                    severity=Severity.ERROR,
                    description="Docker Compose configuration error",
                    solution="Fix docker-compose.yml syntax",
                    auto_fixable=False,
                    commands=["docker-compose config"]
                ))
        
        except subprocess.TimeoutExpired:
            issues.append(Issue(
                category="Docker Compose",
                severity=Severity.ERROR,
                description="Docker Compose configuration timeout",
                solution="Check for circular dependencies or complex configurations",
                auto_fixable=False,
                commands=["docker-compose config --quiet"]
            ))
        except FileNotFoundError:
            issues.append(Issue(
                category="Docker Compose",
                severity=Severity.CRITICAL,
                description="Docker Compose is not installed",
                solution="Install Docker Compose",
                auto_fixable=False,
                commands=[
                    "# macOS: brew install docker-compose",
                    "# Ubuntu: sudo apt-get install docker-compose",
                    "# Or use Docker Compose V2: docker compose"
                ]
            ))
        
        # Check for obsolete version attribute
        try:
            with open(compose_file, 'r') as f:
                content = f.read()
                if 'version:' in content:
                    issues.append(Issue(
                        category="Docker Compose",
                        severity=Severity.WARNING,
                        description="Obsolete 'version' attribute in docker-compose.yml",
                        solution="Remove version attribute from docker-compose.yml",
                        auto_fixable=True,
                        commands=["sed -i '' '/^version:/d' docker-compose.yml"]
                    ))
        except Exception:
            pass
        
        return issues
    
    def check_system_resources(self) -> List[Issue]:
        """Check system resources"""
        issues = []
        
        # Check RAM
        ram_gb = self.system_info["ram"]["total_gb"]
        if ram_gb < 4:
            issues.append(Issue(
                category="System Resources",
                severity=Severity.WARNING,
                description=f"Low RAM: {ram_gb:.1f}GB detected (8GB+ recommended)",
                solution="Consider upgrading RAM or closing other applications",
                auto_fixable=False,
                commands=["# Close unnecessary applications", "free -h"]
            ))
        elif ram_gb < 8:
            issues.append(Issue(
                category="System Resources",
                severity=Severity.INFO,
                description=f"Moderate RAM: {ram_gb:.1f}GB (8GB+ recommended for optimal performance)",
                solution="Monitor resource usage during operation",
                auto_fixable=False,
                commands=["htop"]
            ))
        
        # Check disk space
        disk_gb = self.system_info["disk"]["free_gb"]
        if disk_gb < 5:
            issues.append(Issue(
                category="System Resources",
                severity=Severity.ERROR,
                description=f"Low disk space: {disk_gb:.1f}GB free (20GB+ recommended)",
                solution="Free up disk space",
                auto_fixable=False,
                commands=["df -h", "du -sh * | sort -hr | head -10"]
            ))
        elif disk_gb < 20:
            issues.append(Issue(
                category="System Resources",
                severity=Severity.WARNING,
                description=f"Moderate disk space: {disk_gb:.1f}GB free (20GB+ recommended)",
                solution="Monitor disk usage",
                auto_fixable=False,
                commands=["df -h"]
            ))
        
        return issues
    
    def check_ports(self) -> List[Issue]:
        """Check if required ports are available"""
        issues = []
        
        required_ports = [8000, 8001, 8002, 8003, 8004, 8005, 8501, 5432, 6379, 8080, 9090, 3000]
        
        for port in required_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex(('localhost', port))
                sock.close()
                
                if result == 0:
                    issues.append(Issue(
                        category="Network",
                        severity=Severity.WARNING,
                        description=f"Port {port} is already in use",
                        solution=f"Stop service using port {port} or change port configuration",
                        auto_fixable=False,
                        commands=[f"lsof -i :{port}", f"netstat -tulpn | grep :{port}"]
                    ))
            except Exception:
                pass
        
        return issues
    
    def check_docker_images(self) -> List[Issue]:
        """Check if Docker images exist or can be built"""
        issues = []
        
        try:
            result = subprocess.run(['docker', 'images', '--format', 'json'], 
                                  capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                images = json.loads(result.stdout)
                image_names = [img.get('Repository', '') for img in images]
                
                required_images = [
                    'pythonproject10-agent_orchestrator',
                    'pythonproject10-technician_agent',
                    'pythonproject10-harvester_agent',
                    'pythonproject10-swarm_coordinator',
                    'pythonproject10-computer_vision_service',
                    'pythonproject10-banking_framework_service',
                    'pythonproject10-dashboard_suite',
                    'pythonproject10-masterschool_automation',
                    'pythonproject10-ai_agency_backup'
                ]
                
                missing_images = []
                for image in required_images:
                    if not any(image in name for name in image_names):
                        missing_images.append(image)
                
                if missing_images:
                    issues.append(Issue(
                        category="Docker Images",
                        severity=Severity.WARNING,
                        description=f"Missing Docker images: {', '.join(missing_images)}",
                        solution="Build missing Docker images",
                        auto_fixable=True,
                        commands=["docker-compose build"]
                    ))
                else:
                    issues.append(Issue(
                        category="Docker Images",
                        severity=Severity.INFO,
                        description="All required Docker images are available",
                        solution="Docker images are ready",
                        auto_fixable=True,
                        commands=["docker images | grep pythonproject10"]
                    ))
        
        except Exception as e:
            issues.append(Issue(
                category="Docker Images",
                severity=Severity.ERROR,
                description=f"Error checking Docker images: {e}",
                solution="Check Docker daemon status",
                auto_fixable=False,
                commands=["docker ps", "docker images"]
            ))
        
        return issues
    
    def auto_fix_issue(self, issue: Issue) -> bool:
        """Attempt to automatically fix an issue"""
        if not issue.auto_fixable:
            return False
        
        try:
            for command in issue.commands:
                if command.startswith('#') or command.startswith('echo'):
                    continue
                
                # Execute command in project directory
                result = subprocess.run(command, shell=True, 
                                      capture_output=True, text=True, 
                                      cwd=self.project_root, timeout=60)
                
                if result.returncode != 0:
                    print(f"❌ Auto-fix failed: {command}")
                    print(f"Error: {result.stderr}")
                    return False
            
            print(f"✅ Auto-fixed: {issue.description}")
            return True
        
        except Exception as e:
            print(f"❌ Auto-fix error: {e}")
            return False
    
    def generate_report(self) -> Dict:
        """Generate comprehensive troubleshooting report"""
        all_issues = []
        
        # Run all checks
        all_issues.extend(self.check_docker_daemon())
        all_issues.extend(self.check_environment_variables())
        all_issues.extend(self.check_docker_compose())
        all_issues.extend(self.check_system_resources())
        all_issues.extend(self.check_ports())
        all_issues.extend(self.check_docker_images())
        
        # Sort by severity
        severity_order = {
            Severity.CRITICAL: 0,
            Severity.ERROR: 1,
            Severity.WARNING: 2,
            Severity.INFO: 3
        }
        
        all_issues.sort(key=lambda x: severity_order[x.severity])
        
        return {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "system_info": self.system_info,
            "total_issues": len(all_issues),
            "critical_issues": len([i for i in all_issues if i.severity == Severity.CRITICAL]),
            "error_issues": len([i for i in all_issues if i.severity == Severity.ERROR]),
            "warning_issues": len([i for i in all_issues if i.severity == Severity.WARNING]),
            "info_issues": len([i for i in all_issues if i.severity == Severity.INFO]),
            "issues": [
                {
                    "category": issue.category,
                    "severity": issue.severity.value,
                    "description": issue.description,
                    "solution": issue.solution,
                    "auto_fixable": issue.auto_fixable,
                    "commands": issue.commands
                }
                for issue in all_issues
            ]
        }
    
    def print_report(self, report: Dict):
        """Print formatted troubleshooting report"""
        print(f"\n🔧 AI Agency Troubleshooting Report")
        print(f"Generated: {report['timestamp']}")
        print("=" * 60)
        
        print(f"\n📊 System Information:")
        print(f"  Platform: {report['system_info']['platform']} {report['system_info']['platform_release']}")
        print(f"  Architecture: {report['system_info']['architecture']}")
        print(f"  RAM: {report['system_info']['ram']['total_gb']:.1f}GB")
        print(f"  Disk: {report['system_info']['disk']['free_gb']:.1f}GB free")
        
        print(f"\n📋 Issue Summary:")
        print(f"  Total Issues: {report['total_issues']}")
        print(f"  🚨 Critical: {report['critical_issues']}")
        print(f"  ❌ Error: {report['error_issues']}")
        print(f"  ⚠️  Warning: {report['warning_issues']}")
        print(f"  ℹ️  Info: {report['info_issues']}")
        
        if report['critical_issues'] > 0 or report['error_issues'] > 0:
            print(f"\n🚨 Critical Issues & Errors:")
            for issue in report['issues']:
                if issue['severity'] in ['critical', 'error']:
                    print(f"\n  ❌ {issue['description']}")
                    print(f"     Solution: {issue['solution']}")
                    if issue['auto_fixable']:
                        print(f"     ✅ Auto-fixable")
                    else:
                        print(f"     🔧 Manual fix required")
                    print(f"     Commands:")
                    for cmd in issue['commands']:
                        print(f"       {cmd}")
        
        if report['warning_issues'] > 0:
            print(f"\n⚠️  Warnings:")
            for issue in report['issues']:
                if issue['severity'] == 'warning':
                    print(f"\n  ⚠️  {issue['description']}")
                    print(f"     Solution: {issue['solution']}")
                    if issue['auto_fixable']:
                        print(f"     ✅ Auto-fixable")
        
        print(f"\n🎯 Recommended Actions:")
        critical_count = report['critical_issues']
        error_count = report['error_issues']
        
        if critical_count > 0:
            print(f"  1. 🚨 Address {critical_count} critical issue(s) immediately")
        if error_count > 0:
            print(f"  2. ❌ Fix {error_count} error(s) before proceeding")
        if report['warning_issues'] > 0:
            print(f"  3. ⚠️  Consider {report['warning_issues']} warning(s) for optimal performance")
        
        if critical_count == 0 and error_count == 0:
            print(f"  ✅ System is ready for deployment!")
            print(f"  🚀 Run: ./scripts/deploy_ai_agency.sh")
    
    def auto_fix_all(self, report: Dict) -> Dict:
        """Attempt to auto-fix all fixable issues"""
        fixed_issues = []
        failed_issues = []
        
        for issue_data in report['issues']:
            if issue_data['auto_fixable']:
                # Recreate Issue object
                issue = Issue(
                    category=issue_data['category'],
                    severity=Severity(issue_data['severity']),
                    description=issue_data['description'],
                    solution=issue_data['solution'],
                    auto_fixable=issue_data['auto_fixable'],
                    commands=issue_data['commands']
                )
                
                if self.auto_fix_issue(issue):
                    fixed_issues.append(issue_data['description'])
                else:
                    failed_issues.append(issue_data['description'])
        
        return {
            "fixed_count": len(fixed_issues),
            "failed_count": len(failed_issues),
            "fixed_issues": fixed_issues,
            "failed_issues": failed_issues
        }

def main():
    """Main troubleshooting function"""
    troubleshooter = AIAgencyTroubleshooter()
    
    # Generate report
    report = troubleshooter.generate_report()
    
    # Print report
    troubleshooter.print_report(report)
    
    # Ask for auto-fix
    if report['critical_issues'] > 0 or report['error_issues'] > 0:
        print(f"\n🔧 Auto-fix Options:")
        print(f"  1. Auto-fix all fixable issues")
        print(f"  2. Show detailed commands")
        print(f"  3. Exit")
        
        try:
            choice = input(f"\nSelect option (1-3): ").strip()
            
            if choice == "1":
                print(f"\n🔧 Attempting auto-fix...")
                fix_result = troubleshooter.auto_fix_all(report)
                
                print(f"\n📊 Auto-fix Results:")
                print(f"  ✅ Fixed: {fix_result['fixed_count']}")
                print(f"  ❌ Failed: {fix_result['failed_count']}")
                
                if fix_result['fixed_count'] > 0:
                    print(f"\n✅ Fixed Issues:")
                    for issue in fix_result['fixed_issues']:
                        print(f"  - {issue}")
                
                if fix_result['failed_count'] > 0:
                    print(f"\n❌ Failed Issues:")
                    for issue in fix_result['failed_issues']:
                        print(f"  - {issue}")
                
                # Re-run checks
                print(f"\n🔄 Re-running checks...")
                new_report = troubleshooter.generate_report()
                troubleshooter.print_report(new_report)
                
            elif choice == "2":
                print(f"\n📋 Detailed Commands:")
                for issue in report['issues']:
                    if issue['severity'] in ['critical', 'error']:
                        print(f"\n❌ {issue['description']}")
                        print(f"Commands:")
                        for cmd in issue['commands']:
                            print(f"  {cmd}")
            
            elif choice == "3":
                print(f"\n👋 Exiting...")
            
        except KeyboardInterrupt:
            print(f"\n\n👋 Exiting...")
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
