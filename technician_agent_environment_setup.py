#!/usr/bin/env python3
"""
🔧 TECHNICIAN AGENT - ENVIRONMENT SETUP
=========================================
Purpose: Masterschool Automation Environment preparation
Author: Master Sommelier System
Version: 1.0
"""

import os
import sys
import subprocess
import json
import platform
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime

class TechnicianAgent:
    """Environment Setup and Configuration Agent"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.python_version = sys.version_info
        self.system_platform = platform.system()
        self.setup_log = []
        self.issues_found = []
        
    def log_message(self, message: str, level: str = "INFO"):
        """Log setup messages"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}"
        self.setup_log.append(log_entry)
        print(log_entry)
        
    def check_python_environment(self) -> Dict:
        """Check Python environment compatibility"""
        self.log_message("🐍 PYTHON ENVIRONMENT CHECK", "INFO")
        print("=" * 50)
        
        python_info = {
            "version": f"{self.python_version.major}.{self.python_version.minor}.{self.python_version.micro}",
            "compatible": self.python_version >= (3, 8),
            "platform": self.system_platform,
            "executable": sys.executable
        }
        
        print(f"📊 Python Version: {python_info['version']}")
        print(f"🖥️  Platform: {python_info['platform']}")
        print(f"📁 Executable: {python_info['executable']}")
        
        if python_info['compatible']:
            print("✅ Python Version kompatibel")
            self.log_message("Python version compatible", "SUCCESS")
        else:
            print("❌ Python Version nicht kompatibel (>= 3.8 benötigt)")
            self.log_message("Python version incompatible", "ERROR")
            self.issues_found.append("Python version < 3.8")
            
        return python_info
    
    def check_dependencies(self) -> Dict:
        """Check required Python packages"""
        self.log_message("📦 DEPENDENCIES CHECK", "INFO")
        print("=" * 40)
        
        required_packages = {
            'selenium': '4.15.0',
            'opencv-python': '4.8.0',
            'pytesseract': '0.3.10',
            'pillow': '10.0.0',
            'numpy': '1.24.0',
            'requests': '2.31.0',
            'beautifulsoup4': '4.12.0',
            'openai': '1.3.0',
            'supabase': '1.0.0'
        }
        
        installed_packages = {}
        compatible_count = 0
        
        for package, min_version in required_packages.items():
            try:
                if package == 'opencv-python':
                    import cv2
                    version = cv2.__version__
                elif package == 'pillow':
                    from PIL import Image
                    version = Image.__version__
                elif package == 'beautifulsoup4':
                    import bs4
                    version = bs4.__version__
                else:
                    module = package.replace('-', '_')
                    if module == 'openai':
                        import openai
                        version = openai.VERSION
                    else:
                        module_obj = __import__(module)
                        version = getattr(module_obj, '__version__', 'unknown')
                
                installed_packages[package] = {
                    'installed': True,
                    'version': version,
                    'compatible': True  # Simplified compatibility check
                }
                print(f"✅ {package}: {version}")
                compatible_count += 1
                
            except ImportError:
                installed_packages[package] = {
                    'installed': False,
                    'version': None,
                    'compatible': False
                }
                print(f"❌ {package}: Nicht installiert")
                self.issues_found.append(f"Missing package: {package}")
        
        print(f"📊 Compatible: {compatible_count}/{len(required_packages)}")
        return installed_packages
    
    def check_system_tools(self) -> Dict:
        """Check system tools and external dependencies"""
        self.log_message("🛠️ SYSTEM TOOLS CHECK", "INFO")
        print("=" * 45)
        
        tools_to_check = {
            'chromedriver': ['chromedriver', '--version'],
            'tesseract': ['tesseract', '--version'],
            'chrome': self._get_chrome_command()
        }
        
        available_tools = {}
        available_count = 0
        
        for tool_name, command in tools_to_check.items():
            if command is None:
                available_tools[tool_name] = {
                    'available': False,
                    'path': None,
                    'version': None
                }
                print(f"❌ {tool_name}: Nicht gefunden")
                continue
                
            try:
                result = subprocess.run(command, capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    version_output = result.stdout.strip() or result.stderr.strip()
                    available_tools[tool_name] = {
                        'available': True,
                        'path': command[0],
                        'version': version_output.split('\n')[0] if version_output else 'unknown'
                    }
                    print(f"✅ {tool_name}: {available_tools[tool_name]['version']}")
                    available_count += 1
                else:
                    available_tools[tool_name] = {
                        'available': False,
                        'path': None,
                        'version': None
                    }
                    print(f"❌ {tool_name}: Nicht verfügbar")
                    self.issues_found.append(f"Missing tool: {tool_name}")
                    
            except (subprocess.TimeoutExpired, FileNotFoundError):
                available_tools[tool_name] = {
                    'available': False,
                    'path': None,
                    'version': None
                }
                print(f"❌ {tool_name}: Nicht gefunden")
                self.issues_found.append(f"Missing tool: {tool_name}")
        
        print(f"📊 Available: {available_count}/{len(tools_to_check)}")
        return available_tools
    
    def _get_chrome_command(self) -> Optional[List[str]]:
        """Get Chrome command based on platform"""
        if self.system_platform == "Darwin":  # macOS
            chrome_paths = [
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/usr/bin/google-chrome",
                "/usr/local/bin/google-chrome"
            ]
        else:  # Linux and others
            chrome_paths = [
                "/usr/bin/google-chrome",
                "/usr/local/bin/google-chrome",
                "/snap/bin/chromium"
            ]
        
        for path in chrome_paths:
            if os.path.exists(path):
                return [path, "--version"]
        return None
    
    def setup_masterschool_environment(self) -> Dict:
        """Setup Masterschool-specific environment"""
        self.log_message("🎓 MASTERSCHOOL ENVIRONMENT SETUP", "INFO")
        print("=" * 55)
        
        # Create directories
        directories = [
            "masterschool_data",
            "masterschool_screenshots", 
            "masterschool_logs",
            "masterschool_cache"
        ]
        
        created_dirs = []
        for directory in directories:
            dir_path = self.project_root / directory
            try:
                dir_path.mkdir(exist_ok=True)
                print(f"📁 Verzeichnis erstellt: {directory}")
                created_dirs.append(directory)
            except Exception as e:
                print(f"❌ Konnte Verzeichnis nicht erstellen: {directory}")
                self.issues_found.append(f"Directory creation failed: {directory}")
        
        # Create configuration
        config = {
            "masterschool": {
                "base_url": "https://app.masterschool.com",
                "login_proxy_url": "https://app.masterschool.com/campus/login-proxy",
                "user_id": "347188",
                "client_id": "0eb92c2d-a057-477c-9be4-bc61c974028f"
            },
            "automation": {
                "screenshot_quality": 95,
                "default_timeout": 30,
                "retry_attempts": 3,
                "headless_mode": True
            },
            "paths": {
                "data_dir": str(self.project_root / "masterschool_data"),
                "screenshots_dir": str(self.project_root / "masterschool_screenshots"),
                "logs_dir": str(self.project_root / "masterschool_logs"),
                "cache_dir": str(self.project_root / "masterschool_cache")
            },
            "setup_timestamp": datetime.now().isoformat()
        }
        
        config_path = self.project_root / "masterschool_config.json"
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            print(f"⚙️ Konfiguration gespeichert: masterschool_config.json")
        except Exception as e:
            print(f"❌ Konfiguration konnte nicht gespeichert werden: {e}")
            self.issues_found.append("Configuration save failed")
        
        return {
            "directories_created": created_dirs,
            "config_saved": config_path.exists(),
            "config_path": str(config_path)
        }
    
    def generate_setup_report(self, python_info: Dict, dependencies: Dict, 
                            tools: Dict, masterschool_setup: Dict) -> Dict:
        """Generate comprehensive setup report"""
        self.log_message("📋 GENERATING SETUP REPORT", "INFO")
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "system_info": {
                "platform": self.system_platform,
                "python_version": python_info["version"],
                "project_root": str(self.project_root)
            },
            "python_environment": python_info,
            "dependencies": dependencies,
            "system_tools": tools,
            "masterschool_setup": masterschool_setup,
            "issues": self.issues_found,
            "setup_log": self.setup_log,
            "overall_status": "READY" if len(self.issues_found) == 0 else "NEEDS_ATTENTION"
        }
        
        # Save report
        report_path = self.project_root / "technician_setup_report.json"
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"📄 Setup Report gespeichert: {report_path}")
        except Exception as e:
            print(f"❌ Report konnte nicht gespeichert werden: {e}")
        
        return report
    
    def print_final_summary(self, report: Dict):
        """Print final setup summary"""
        print("\n" + "=" * 60)
        print("🎉 TECHNICIAN AGENT COMPLETE!")
        print("=" * 60)
        
        print(f"📊 Environment Status:")
        print(f"   🐍 Python: {'✅' if report['python_environment']['compatible'] else '❌'}")
        
        compatible_deps = sum(1 for dep in report['dependencies'].values() if dep['compatible'])
        total_deps = len(report['dependencies'])
        print(f"   📦 Dependencies: {compatible_deps}/{total_deps}")
        
        compatible_tools = sum(1 for tool in report['system_tools'].values() if tool['available'])
        total_tools = len(report['system_tools'])
        print(f"   🛠️ Tools: {compatible_tools}/{total_tools}")
        
        print(f"   ⚠️ Issues: {len(report['issues'])}")
        print(f"   🎓 Masterschool: {'✅' if report['masterschool_setup']['config_saved'] else '❌'}")
        
        if report['overall_status'] == 'READY':
            print("\n🚀 ENVIRONMENT READY FOR MASTERSCHOOL AUTOMATION!")
            print("✅ Alle Systeme sind konfiguriert")
            print("✅ Masterschool Agent kann starten")
        else:
            print("\n⚠️ ENVIRONMENT NEEDS ATTENTION")
            print("❌ Folgende Probleme müssen gelöst werden:")
            for issue in report['issues']:
                print(f"   - {issue}")
        
        print("\n🔧 Nächste Schritte:")
        if report['overall_status'] == 'READY':
            print("   1. Masterschool Agent starten")
            print("   2. JWT Token konfigurieren")
            print("   3. Automatisierung testen")
        else:
            print("   1. Fehlende Dependencies installieren")
            print("   2. System Tools installieren")
            print("   3. Technician Agent erneut ausführen")
    
    def run_environment_setup(self) -> Dict:
        """Run complete environment setup"""
        print("🔧 TECHNICIAN AGENT - ENVIRONMENT SETUP")
        print("=" * 60)
        print("🎯 Ziel: Masterschool Automation Environment vorbereiten")
        print()
        
        # Step 1: Check Python environment
        python_info = self.check_python_environment()
        print()
        
        # Step 2: Check dependencies
        dependencies = self.check_dependencies()
        print()
        
        # Step 3: Check system tools
        tools = self.check_system_tools()
        print()
        
        # Step 4: Setup Masterschool environment
        masterschool_setup = self.setup_masterschool_environment()
        print()
        
        # Step 5: Generate report
        report = self.generate_setup_report(python_info, dependencies, tools, masterschool_setup)
        
        # Step 6: Print summary
        self.print_final_summary(report)
        
        return report

def main():
    """Main entry point"""
    technician = TechnicianAgent()
    report = technician.run_environment_setup()
    
    # Exit with appropriate code
    exit_code = 0 if report['overall_status'] == 'READY' else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
