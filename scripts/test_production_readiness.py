#!/usr/bin/env python3
"""
🚀 Telegram Bot Production Readiness Tester
Automated step-by-step testing script
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"

class ProductionTester:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        
    def log(self, message, level="info"):
        """Log with color coding"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        if level == "success":
            print(f"{GREEN}✅ [{timestamp}] {message}{RESET}")
            self.passed += 1
        elif level == "error":
            print(f"{RED}❌ [{timestamp}] {message}{RESET}")
            self.failed += 1
        elif level == "warning":
            print(f"{YELLOW}⚠️ [{timestamp}] {message}{RESET}")
            self.warnings += 1
        elif level == "info":
            print(f"{BLUE}ℹ️ [{timestamp}] {message}{RESET}")
        elif level == "header":
            print(f"\n{BOLD}{'='*60}{RESET}")
            print(f"{BOLD}{message}{RESET}")
            print(f"{BOLD}{'='*60}{RESET}")
        
        self.results.append({"time": timestamp, "message": message, "level": level})
    
    def run_command(self, cmd, capture=True):
        """Run shell command and return result"""
        try:
            if capture:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
                return result.returncode == 0, result.stdout, result.stderr
            else:
                result = subprocess.run(cmd, shell=True, timeout=30)
                return result.returncode == 0, "", ""
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def test_step_1_environment(self):
        """Step 1: Environment & Dependencies"""
        self.log("STEP 1: Environment & Dependencies", "header")
        
        # Check Python version
        success, stdout, stderr = self.run_command("python3 --version")
        if success and "3." in stdout:
            version = stdout.strip()
            self.log(f"Python version: {version}", "success")
        else:
            self.log("Python 3 not found or error", "error")
        
        # Check virtual environment
        if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
            self.log("Virtual environment active", "success")
        else:
            self.log("No virtual environment detected", "warning")
        
        # Check key dependencies
        deps = ["python-telegram-bot", "python-dotenv", "requests"]
        for dep in deps:
            success, _, _ = self.run_command(f"pip show {dep}")
            if success:
                self.log(f"Dependency installed: {dep}", "success")
            else:
                self.log(f"Missing dependency: {dep}", "error")
        
        # Check file structure
        required_files = [
            "bots/telegram_sommelier.py",
            "config/agents.json",
            "config/agent_skills.json",
            "config/aios_context.json"
        ]
        
        for file in required_files:
            if Path(file).exists():
                self.log(f"File exists: {file}", "success")
            else:
                self.log(f"Missing file: {file}", "error")
        
        # Check directories
        dirs = ["logs", "data"]
        for dir_name in dirs:
            Path(dir_name).mkdir(exist_ok=True)
            self.log(f"Directory ready: {dir_name}/", "success")
    
    def test_step_2_configuration(self):
        """Step 2: Configuration & Secrets"""
        self.log("STEP 2: Configuration & Secrets", "header")
        
        # Check .env file
        env_path = Path('.env')
        if env_path.exists():
            self.log(".env file exists", "success")
            
            # Load and check token
            with open(env_path) as f:
                env_content = f.read()
                if 'TELEGRAM_BOT_TOKEN' in env_content:
                    # Extract token
                    for line in env_content.split('\n'):
                        if line.startswith('TELEGRAM_BOT_TOKEN='):
                            token = line.split('=', 1)[1].strip()
                            if len(token) > 20 and ':' in token:
                                masked = f"{token[:10]}...{token[-5:]}"
                                self.log(f"Token format valid: {masked}", "success")
                            else:
                                self.log("Token format invalid", "error")
                else:
                    self.log("TELEGRAM_BOT_TOKEN not found in .env", "error")
        else:
            self.log(".env file not found", "error")
        
        # Check .gitignore
        gitignore = Path('.gitignore')
        if gitignore.exists():
            with open(gitignore) as f:
                content = f.read()
                if '.env' in content:
                    self.log(".env is in .gitignore", "success")
                else:
                    self.log(".env should be added to .gitignore", "warning")
        
        # Validate config files are valid JSON
        for config_file in ["config/agents.json", "config/agent_skills.json", "config/aios_context.json"]:
            try:
                with open(config_file) as f:
                    json.load(f)
                    self.log(f"Valid JSON: {config_file}", "success")
            except Exception as e:
                self.log(f"Invalid JSON in {config_file}: {e}", "error")
    
    def test_step_3_imports(self):
        """Step 3: Import Tests"""
        self.log("STEP 3: Import Tests", "header")
        
        sys.path.insert(0, str(Path.cwd()))
        
        imports_to_test = [
            ("bots.telegram_sommelier", ["TelegramSommelierBot", "SommelierContext", "AgentProfile"]),
            ("services.context_memory", ["ContextMemory"]),
            ("src.core.decision_framework", ["DecisionFramework"]),
        ]
        
        for module_name, items in imports_to_test:
            try:
                module = __import__(module_name, fromlist=items)
                for item in items:
                    if hasattr(module, item):
                        self.log(f"✓ {module_name}.{item}", "success")
                    else:
                        self.log(f"✗ {module_name}.{item} not found", "error")
            except Exception as e:
                self.log(f"✗ Failed to import {module_name}: {e}", "error")
    
    def test_step_4_components(self):
        """Step 4: Component Tests"""
        self.log("STEP 4: Component Tests", "header")
        
        sys.path.insert(0, str(Path.cwd()))
        
        try:
            from bots.telegram_sommelier import SommelierContext, AgentProfile, AgentSkillValidator, UnifiedDataQuery
            
            # Test SommelierContext
            try:
                ctx = SommelierContext.load("config/aios_context.json")
                self.log(f"SommelierContext loaded: mission='{ctx.mission[:30]}...'", "success")
            except Exception as e:
                self.log(f"SommelierContext failed: {e}", "error")
            
            # Test AgentProfile
            try:
                agents = AgentProfile.load_all("config/agents.json")
                self.log(f"Loaded {len(agents)} agents: {[a.handle for a in agents]}", "success")
            except Exception as e:
                self.log(f"AgentProfile failed: {e}", "error")
            
            # Test Skill Validator
            try:
                validator = AgentSkillValidator()
                validation = validator.validate_agent("Sommelier")
                self.log(f"Skill validation: {validation['status']} (ready={validation['ready']})", "success")
            except Exception as e:
                self.log(f"Skill validator failed: {e}", "error")
            
            # Test Data Query
            try:
                data = UnifiedDataQuery()
                metrics = data.query_business_health()
                self.log(f"Data query OK: trust={metrics['trust_score']:.2f}", "success")
            except Exception as e:
                self.log(f"Data query failed: {e}", "error")
                
        except Exception as e:
            self.log(f"Component test setup failed: {e}", "error")
    
    def test_step_5_security(self):
        """Step 5: Security Checks"""
        self.log("STEP 5: Security Checks", "header")
        
        # Check for hardcoded tokens in source
        dangerous_patterns = [
            r"token\s*=\s*['\"]\d+:",
            r"TELEGRAM_BOT_TOKEN\s*=\s*['\"]\d+:",
            r"api_key\s*=\s*['\"]sk-",
        ]
        
        bot_file = Path("bots/telegram_sommelier.py")
        if bot_file.exists():
            content = bot_file.read_text()
            import re
            
            issues_found = False
            for pattern in dangerous_patterns:
                matches = re.findall(pattern, content)
                if matches:
                    self.log(f"Potential hardcoded credential found", "warning")
                    issues_found = True
            
            if not issues_found:
                self.log("No hardcoded credentials detected", "success")
        
        # Check file permissions
        logs_dir = Path("logs")
        if logs_dir.exists():
            stat = logs_dir.stat()
            # Check if world-writable (too permissive)
            if stat.st_mode & 0o002:
                self.log("logs/ directory is world-writable", "warning")
            else:
                self.log("logs/ directory permissions OK", "success")
    
    def generate_report(self):
        """Generate test report"""
        self.log("TEST REPORT", "header")
        
        total = self.passed + self.failed + self.warnings
        
        print(f"\n{BOLD}Results Summary:{RESET}")
        print(f"{GREEN}✅ Passed: {self.passed}{RESET}")
        print(f"{RED}❌ Failed: {self.failed}{RESET}")
        print(f"{YELLOW}⚠️ Warnings: {self.warnings}{RESET}")
        print(f"{BLUE}ℹ️ Total: {total}{RESET}")
        
        if self.failed == 0:
            print(f"\n{GREEN}{BOLD}🎉 ALL CRITICAL TESTS PASSED! Ready for production.{RESET}")
        elif self.failed < 3:
            print(f"\n{YELLOW}{BOLD}⚠️ MOSTLY READY - Fix {self.failed} issues before production{RESET}")
        else:
            print(f"\n{RED}{BOLD}🚨 NOT READY - Fix {self.failed} critical issues first{RESET}")
        
        # Save report
        report_file = f"logs/production_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "results": self.results,
                "summary": {
                    "passed": self.passed,
                    "failed": self.failed,
                    "warnings": self.warnings,
                    "total": total
                }
            }, f, indent=2)
        
        self.log(f"Report saved to: {report_file}", "info")
        
        return self.failed == 0

def main():
    """Run all tests"""
    print(f"\n{'='*60}")
    print(f"🚀 Telegram Bot Production Readiness Tester")
    print(f"{'='*60}\n")
    
    tester = ProductionTester()
    
    # Run all test steps
    tester.test_step_1_environment()
    tester.test_step_2_configuration()
    tester.test_step_3_imports()
    tester.test_step_4_components()
    tester.test_step_5_security()
    
    # Generate report
    all_passed = tester.generate_report()
    
    sys.exit(0 if all_passed else 1)

if __name__ == "__main__":
    main()
