#!/usr/bin/env python3
"""
Comprehensive System Validation Check
Validates all developed components work as expected
"""

import sys
import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, List, Tuple
import json

# Load environment variables
load_dotenv(".env")
load_dotenv(".env.development")

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

class SystemValidator:
    """Validates system components"""
    
    def __init__(self):
        self.results = {}
        self.project_root = Path(__file__).parent
    
    def validate_syntax(self, file_path: Path) -> Tuple[bool, str]:
        """Validate Python syntax"""
        try:
            result = subprocess.run(
                ["python3", "-m", "py_compile", str(file_path)],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0, result.stderr
        except Exception as e:
            return False, str(e)
    
    def validate_import(self, module_path: str) -> Tuple[bool, str]:
        """Validate module can be imported"""
        try:
            __import__(module_path)
            return True, "Import successful"
        except Exception as e:
            return False, str(e)
    
    def check_llm_system(self) -> Dict:
        """Check LLM system components"""
        print("🔍 Checking LLM System...")
        results = {
            "unified_llm_client": self.validate_import("src.ai.unified_llm_client"),
            "simple_groq_client": self.validate_import("src.ai.simple_groq_client"),
            "grok_interface_clean": self.validate_import("src.ai.grok_interface_clean"),
            "ai_chat": self.validate_import("src.ai.ai_chat"),
            "intelligent_chat_agent": self.validate_import("src.ai.intelligent_chat_agent")
        }
        
        # Test actual functionality
        try:
            from src.ai.unified_llm_client import UnifiedLLMClient
            client = UnifiedLLMClient()
            response = client.get_text_response("Test", "Hello")
            results["unified_llm_client_functionality"] = (
                response['success'],
                f"Provider: {response.get('provider', 'unknown')}"
            )
        except Exception as e:
            results["unified_llm_client_functionality"] = (False, str(e))
        
        return results
    
    def check_freellmapi(self) -> Dict:
        """Check FreeLLMAPI integration"""
        print("🔍 Checking FreeLLMAPI...")
        results = {}
        
        # Check configuration
        results["freellmapi_config"] = (
            bool(os.getenv("FREE_LLM_API_URL")) and bool(os.getenv("FREE_LLM_API_KEY")),
            "Environment variables set" if os.getenv("FREE_LLM_API_URL") else "Missing config"
        )
        
        # Check if server is running
        try:
            import requests
            response = requests.get(
                f"{os.getenv('FREE_LLM_API_URL', 'http://localhost:3001/v1').replace('/v1', '')}/models",
                timeout=5
            )
            results["freellmapi_server"] = (
                response.status_code == 200,
                f"Server responding (status: {response.status_code})"
            )
        except Exception as e:
            results["freellmapi_server"] = (False, str(e))
        
        return results
    
    def check_core_systems(self) -> Dict:
        """Check core system components"""
        print("🔍 Checking Core Systems...")
        results = {
            "agent_router": self.validate_import("src.core.agent_router"),
            "database": self.validate_import("src.core.db"),
            "solution_database": self.validate_import("src.core.solution_database")
        }
        
        # Test agent router specifically (was broken before)
        try:
            from src.core.agent_router import AgentRouter
            router = AgentRouter(Path("."))
            results["agent_router_functionality"] = (True, "AgentRouter initialized successfully")
        except Exception as e:
            results["agent_router_functionality"] = (False, str(e))
        
        return results
    
    def check_evolution_system(self) -> Dict:
        """Check Evolution Lab components"""
        print("🔍 Checking Evolution System...")
        results = {
            "evolutionary_lab": self.validate_import("swarm.agents.evolutionary_lab"),
            "demo_evolution": self.validate_syntax(self.project_root / "swarm/agents/demo_evolution.py"),
            "evolution_monitor": self.validate_import("src.ai.evolution_monitor")
        }
        
        return results
    
    def check_monitoring_system(self) -> Dict:
        """Check Monitoring components"""
        print("🔍 Checking Monitoring System...")
        results = {
            "monitoring_dashboard": self.validate_syntax(
                self.project_root / "src/monitoring/monitoring_dashboard.py"
            ),
            "performance_dashboard": self.validate_import("src.monitoring.performance_dashboard"),
            "feedback_monitor": self.validate_import("src.monitoring.feedback_monitor"),
            "dashboard_monitor": self.validate_import("src.monitoring.dashboard_monitor")
        }
        
        return results
    
    def check_master_sommelier(self) -> Dict:
        """Check Master Sommelier components"""
        print("🔍 Checking Master Sommelier...")
        results = {
            "master_sommelier_orchestrator": self.validate_import("src.ai.master_sommelier_orchestrator"),
            "sommelier_intelligence": self.validate_import("src.ai.sommelier_intelligence"),
            "sommelier_recommendations": self.validate_import("src.ai.sommelier_recommendations"),
            "airllm_sommelier": self.validate_import("src.ai.airllm_sommelier")
        }
        
        return results
    
    def check_documentation(self) -> Dict:
        """Check documentation files"""
        print("🔍 Checking Documentation...")
        docs_to_check = [
            "docs/FREELLMAPI_SETUP.md",
            "MONITORING_GUIDE.md"
        ]
        
        results = {}
        for doc in docs_to_check:
            doc_path = self.project_root / doc
            results[doc] = (
                doc_path.exists(),
                f"File exists ({doc_path.stat().st_size} bytes)" if doc_path.exists() else "File missing"
            )
        
        return results
    
    def generate_report(self) -> Dict:
        """Generate comprehensive validation report"""
        print("=" * 70)
        print("🔍 COMPREHENSIVE SYSTEM VALIDATION")
        print("=" * 70)
        print()
        
        all_results = {
            "llm_system": self.check_llm_system(),
            "freellmapi": self.check_freellmapi(),
            "core_systems": self.check_core_systems(),
            "evolution_system": self.check_evolution_system(),
            "monitoring_system": self.check_monitoring_system(),
            "master_sommelier": self.check_master_sommelier(),
            "documentation": self.check_documentation()
        }
        
        # Calculate statistics
        total_checks = 0
        passed_checks = 0
        
        for category, checks in all_results.items():
            for check_name, (passed, message) in checks.items():
                total_checks += 1
                if passed:
                    passed_checks += 1
        
        success_rate = (passed_checks / total_checks * 100) if total_checks > 0 else 0
        
        # Print summary
        print("\n" + "=" * 70)
        print("📊 VALIDATION SUMMARY")
        print("=" * 70)
        print(f"Total Checks: {total_checks}")
        print(f"Passed: {passed_checks}")
        print(f"Failed: {total_checks - passed_checks}")
        print(f"Success Rate: {success_rate:.1f}%")
        print()
        
        # Print category summaries
        for category, checks in all_results.items():
            category_passed = sum(1 for _, (passed, _) in checks.items() if passed)
            category_total = len(checks)
            status = "✅" if category_passed == category_total else "⚠️"
            print(f"{status} {category}: {category_passed}/{category_total}")
        
        # Print detailed failures
        failures = []
        for category, checks in all_results.items():
            for check_name, (passed, message) in checks.items():
                if not passed:
                    failures.append(f"{category}.{check_name}: {message}")
        
        if failures:
            print("\n" + "=" * 70)
            print("❌ FAILED CHECKS")
            print("=" * 70)
            for failure in failures:
                print(f"   - {failure}")
        
        # Save report
        report_file = self.project_root / "validation_report.json"
        with open(report_file, 'w') as f:
            json.dump({
                "timestamp": str(Path(__file__).stat().st_mtime),
                "total_checks": total_checks,
                "passed_checks": passed_checks,
                "success_rate": success_rate,
                "results": all_results,
                "failures": failures
            }, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: {report_file}")
        
        return {
            "total_checks": total_checks,
            "passed_checks": passed_checks,
            "success_rate": success_rate,
            "results": all_results,
            "failures": failures
        }

if __name__ == "__main__":
    validator = SystemValidator()
    report = validator.generate_report()
    
    # Exit with appropriate code
    sys.exit(0 if report["success_rate"] >= 80 else 1)
