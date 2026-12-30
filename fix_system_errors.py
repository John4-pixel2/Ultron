#!/usr/bin/env python3
"""
System Health Check & Error Fixer
Analyziert das CrewAI Harvester System und behebt alle发现的错误
"""

import asyncio
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


class SystemHealthChecker:
    """System Health Analyzer & Error Fixer"""

    def __init__(self):
        self.issues = []
        self.fixes = []
        self.warnings = []

    async def analyze_system(self) -> Dict[str, Any]:
        """Vollständige System-Analyse"""
        print("🔍 SYSTEM HEALTH ANALYSIS & ERROR FIXER")
        print("=" * 60)

        results = {
            "total_issues": 0,
            "critical_issues": 0,
            "warnings": 0,
            "fixes_applied": 0,
            "system_status": "unknown",
        }

        # 1. Prüfe Import-Probleme
        await self._check_imports()

        # 2. Prüfe Konfigurations-Probleme
        await self._check_configurations()

        # 3. Prüfe Async-Probleme
        await self._check_async_issues()

        # 4. Prüfe Contract-Kompatibilität
        await self._check_contract_compliance()

        # 5. Prüfe Performance-Probleme
        await self._check_performance_issues()

        # 6. Automatische Fixes anwenden
        await self._apply_automatic_fixes()

        # Ergebnisse zusammenfassen
        results["total_issues"] = len(self.issues)
        results["critical_issues"] = len(
            [i for i in self.issues if i["severity"] == "critical"]
        )
        results["warnings"] = len(self.warnings)
        results["fixes_applied"] = len(self.fixes)

        if results["critical_issues"] == 0:
            results["system_status"] = "healthy"
        elif results["critical_issues"] <= 2:
            results["system_status"] = "degraded"
        else:
            results["system_status"] = "unhealthy"

        return results

    async def _check_imports(self):
        """Prüfe alle Import-Probleme"""
        print("\n🔍 CHECKING IMPORTS...")

        import_checks = [
            ("crewai", "CrewAI Framework"),
            ("groq", "Groq API Client"),
            ("aiohttp", "Async HTTP Client"),
            ("streamlit", "Dashboard"),
            ("dotenv", "Environment Variables"),
        ]

        for module, description in import_checks:
            try:
                __import__(module)
                print(f"   ✅ {module}: OK")
            except ImportError as e:
                issue = {
                    "type": "import_error",
                    "module": module,
                    "description": description,
                    "error": str(e),
                    "severity": "critical",
                    "fix": f"Install with: pip install {module}",
                }
                self.issues.append(issue)
                print(f"   ❌ {module}: {e}")

    async def _check_configurations(self):
        """Prüfe Konfigurations-Probleme"""
        print("\n🔍 CHECKING CONFIGURATIONS...")

        # Prüfe .env Datei
        env_file = PROJECT_ROOT / ".env"
        if not env_file.exists():
            issue = {
                "type": "config_missing",
                "file": ".env",
                "severity": "warning",
                "fix": "Create .env file with API keys",
            }
            self.issues.append(issue)
            print(f"   ⚠️  .env file missing")
        else:
            print(f"   ✅ .env file exists")

            # Prüfe API Keys
            with open(env_file, "r") as f:
                content = f.read()

            if "GROQ_API_KEY=" not in content or "your_groq_api_key_here" in content:
                issue = {
                    "type": "config_incomplete",
                    "item": "GROQ_API_KEY",
                    "severity": "critical",
                    "fix": "Add valid Groq API key to .env",
                }
                self.issues.append(issue)
                print(f"   ❌ GROQ_API_KEY not configured")
            else:
                print(f"   ✅ GROQ_API_KEY configured")

    async def _check_async_issues(self):
        """Prüfe Async-Probleme"""
        print("\n🔍 CHECKING ASYNC ISSUES...")

        # Prüfe CrewAI Harvester Phasen
        phases = [
            "src/ai/crewai_parallel_harvester_phase1.py",
            "src/ai/crewai_parallel_harvester_phase2.py",
            "src/ai/crewai_parallel_harvester_phase3.py",
            "src/ai/crewai_parallel_harvester_phase4.py",
        ]

        for phase_file in phases:
            phase_path = PROJECT_ROOT / phase_file
            if phase_path.exists():
                # Prüfe auf async Probleme
                with open(phase_path, "r") as f:
                    content = f.read()

                # Prüfe auf asyncio.gather ohne error handling
                if (
                    "asyncio.gather(" in content
                    and "return_exceptions=True" not in content
                ):
                    issue = {
                        "type": "async_error_handling",
                        "file": phase_file,
                        "severity": "critical",
                        "fix": "Add return_exceptions=True to asyncio.gather()",
                    }
                    self.issues.append(issue)
                    print(
                        f"   ❌ {phase_file}: Missing error handling in asyncio.gather"
                    )
                else:
                    print(f"   ✅ {phase_file}: Async OK")
            else:
                print(f"   ⚠️  {phase_file}: Not found")

    async def _check_contract_compliance(self):
        """Prüfe Contract-Kompatibilität"""
        print("\n🔍 CHECKING CONTRACT COMPLIANCE...")

        # Prüfe ProductionConfig
        try:
            from src.ai.crewai_parallel_harvester_phase4 import ProductionConfig

            # Erstelle Test-Config
            config = ProductionConfig()

            # Prüfe Contract-Validierung
            if hasattr(config, "validate"):
                is_valid = config.validate()
                if is_valid:
                    print(f"   ✅ ProductionConfig: Contract compliant")
                else:
                    issue = {
                        "type": "contract_violation",
                        "component": "ProductionConfig",
                        "severity": "critical",
                        "fix": "Fix ProductionConfig contract violations",
                    }
                    self.issues.append(issue)
                    print(f"   ❌ ProductionConfig: Contract violations")

        except Exception as e:
            issue = {
                "type": "contract_error",
                "component": "ProductionConfig",
                "error": str(e),
                "severity": "critical",
                "fix": "Fix ProductionConfig import/validation",
            }
            self.issues.append(issue)
            print(f"   ❌ ProductionConfig: {e}")

    async def _check_performance_issues(self):
        """Prüfe Performance-Probleme"""
        print("\n🔍 CHECKING PERFORMANCE ISSUES...")

        # Prüfe auf häufige Performance-Probleme
        performance_files = [
            "src/ai/crewai_parallel_harvester_phase1.py",
            "src/ai/crewai_parallel_harvester_phase3.py",
            "src/ai/crewai_parallel_harvester_phase4.py",
        ]

        for file_path in performance_files:
            full_path = PROJECT_ROOT / file_path
            if full_path.exists():
                with open(full_path, "r") as f:
                    content = f.read()

                # Prüfe auf blocking calls in async context
                if "requests.get(" in content and "await" not in content:
                    issue = {
                        "type": "blocking_call",
                        "file": file_path,
                        "severity": "critical",
                        "fix": "Replace requests.get with aiohttp or add await",
                    }
                    self.issues.append(issue)
                    print(f"   ❌ {file_path}: Blocking calls in async context")
                else:
                    print(f"   ✅ {file_path}: No blocking calls")

    async def _apply_automatic_fixes(self):
        """Wende automatische Fixes an"""
        print("\n🔧 APPLYING AUTOMATIC FIXES...")

        for issue in self.issues:
            if issue["type"] == "config_missing":
                # Erstelle .env Datei
                env_file = PROJECT_ROOT / ".env"
                env_content = """# CrewAI Parallel Harvester - Environment Variables

# Groq API Key (required for AI analysis)
# Get your key from: https://console.groq.com/keys
GROQ_API_KEY=your_groq_api_key_here

# Optional: OpenAI API Key (alternative AI provider)
OPENAI_API_KEY=your_openai_api_key_here

# Logging level
LOG_LEVEL=INFO

# Cache settings
CACHE_SIZE=1000
CACHE_TTL=3600

# Performance settings
MAX_CONCURRENT_BATCHES=3
BATCH_SIZE=5
"""
                with open(env_file, "w") as f:
                    f.write(env_content)

                self.fixes.append(f"Created .env file with template")
                print(f"   ✅ Created .env file")

            elif issue["type"] == "async_error_handling":
                # Fix asyncio.gather error handling
                file_path = PROJECT_ROOT / issue["file"]
                if file_path.exists():
                    with open(file_path, "r") as f:
                        content = f.read()

                    # Add return_exceptions=True
                    fixed_content = content.replace(
                        "asyncio.gather(", "asyncio.gather(return_exceptions=True,"
                    )

                    with open(file_path, "w") as f:
                        f.write(fixed_content)

                    self.fixes.append(f"Fixed async error handling in {issue['file']}")
                    print(f"   ✅ Fixed async error handling in {issue['file']}")

    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generiere detaillierten Report"""
        report = f"""
🎯 SYSTEM HEALTH REPORT
=====================

📊 SUMMARY:
   Total Issues: {results['total_issues']}
   Critical Issues: {results['critical_issues']}
   Warnings: {results['warnings']}
   Fixes Applied: {results['fixes_applied']}
   System Status: {results['system_status'].upper()}

🔍 ISSUES FOUND:
"""

        for i, issue in enumerate(self.issues, 1):
            report += f"""
{i}. {issue['type'].upper()} - {issue.get('severity', 'unknown').upper()}
   File/Component: {issue.get('file', issue.get('module', issue.get('component', 'unknown')))}
   Description: {issue.get('description', issue.get('error', 'N/A'))}
   Fix: {issue['fix']}
"""

        report += f"""
🔧 FIXES APPLIED:
"""
        for i, fix in enumerate(self.fixes, 1):
            report += f"""
{i}. {fix}
"""

        if results["system_status"] == "healthy":
            report += """
✅ SYSTEM STATUS: HEALTHY
   All critical issues resolved!
   Ready for production deployment.
"""
        elif results["system_status"] == "degraded":
            report += """
⚠️  SYSTEM STATUS: DEGRADED
   Some issues remain but system is functional.
   Monitor remaining issues.
"""
        else:
            report += """
❌ SYSTEM STATUS: UNHEALTHY
   Critical issues require immediate attention.
   Do not deploy to production.
"""

        return report


async def main():
    """Haupt-Funktion"""
    checker = SystemHealthChecker()

    # System-Analyse
    results = await checker.analyze_system()

    # Report generieren
    report = checker.generate_report(results)
    print(report)

    # Report speichern
    report_file = PROJECT_ROOT / "system_health_report.md"
    with open(report_file, "w") as f:
        f.write(report)

    print(f"\n📄 Detailed report saved to: {report_file}")

    return results["system_status"] == "healthy"


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
