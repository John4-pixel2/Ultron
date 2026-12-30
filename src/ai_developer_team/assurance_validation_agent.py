#!/usr/bin/env python3
"""
Assurance and Validation Agent

This agent systematically scans the entire codebase to validate the health,
quality, and readiness of all components, using the MasterSomalierSystem's
analytical capabilities.
"""

import asyncio
import json

# Ensure the script can find the master_somalier_system
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

# Add the project root to the Python path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.append(str(project_root))

from master_somalier_system import MasterSomalierSystem


class AssuranceValidationAgent:
    """
    An agent that performs a full-system analysis to ensure quality and readiness.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.somalier_system = MasterSomalierSystem(project_root)
        self.report_path = self.project_root / ".mission_data" / "assurance_report.json"

    def _discover_files_to_validate(self) -> List[Path]:
        """
        Discovers all relevant source files (.py, .md) in the project,
        excluding virtual environments and git directories.
        """
        print("🔍 Discovering files to validate...")
        relevant_extensions = {".py", ".md", ".json", ".toml"}
        excluded_dirs = {
            ".git",
            ".venv",
            "node_modules",
            ".idea",
            "__pycache__",
            ".mission_data",
            "ai_command_center_frontend",
        }

        files_to_validate = []
        for path in self.project_root.rglob("*"):
            if path.is_file() and path.suffix in relevant_extensions:
                if not any(
                    excluded_dir in path.parts for excluded_dir in excluded_dirs
                ):
                    files_to_validate.append(path)

        print(f"✅ Found {len(files_to_validate)} relevant files for validation.")
        return files_to_validate

    async def run_validation_sweep(self):
        """
        Orchestrates the entire validation process across the codebase.
        """
        print("\n" + "=" * 60)
        print("🤖 Assurance and Validation Agent: Starting Full System Sweep")
        print("=" * 60)

        files = self._discover_files_to_validate()
        validation_results = []

        for i, file_path in enumerate(files):
            relative_path = file_path.relative_to(self.project_root)
            print(f"\n🔬 Validating file ({i+1}/{len(files)}): {relative_path}")

            # Formulate a request for the Somalier system
            request = f"Analyze the code quality, documentation, and potential risks for the file: {relative_path}"

            try:
                # Use the MasterSomalierSystem to analyze the file
                # We pass 'developer' as the role to get a technical analysis
                response = await self.somalier_system.process_user_request(
                    request, user_role="developer"
                )

                file_report = {
                    "file": str(relative_path),
                    "status": "success",
                    "confidence": response.confidence,
                    "summary": response.response,
                    "actions": response.action_items,
                }
                validation_results.append(file_report)
                print(
                    f"✔️  Validation successful (Confidence: {response.confidence:.1%})"
                )

            except Exception as e:
                error_report = {
                    "file": str(relative_path),
                    "status": "failed",
                    "error": str(e),
                }
                validation_results.append(error_report)
                print(f"❌ Validation failed: {e}")

        self._generate_report(validation_results)
        print("\n" + "=" * 60)
        print("🎉 Assurance sweep complete!")
        print(f"📄 Full report saved to: {self.report_path}")
        print("=" * 60)

    def _generate_report(self, results: List[Dict[str, Any]]):
        """Generates and saves the final validation report."""
        total_files = len(results)
        successful_validations = sum(1 for r in results if r["status"] == "success")
        failed_validations = total_files - successful_validations
        average_confidence = (
            sum(r.get("confidence", 0) for r in results) / successful_validations
            if successful_validations > 0
            else 0
        )

        report = {
            "report_id": f"assurance_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "summary": {
                "total_files_scanned": total_files,
                "successful_validations": successful_validations,
                "failed_validations": failed_validations,
                "average_confidence": f"{average_confidence:.2%}",
            },
            "results": results,
        }

        with open(self.report_path, "w") as f:
            json.dump(report, f, indent=2)


async def main():
    """Main entry point for the agent."""
    agent = AssuranceValidationAgent(project_root)
    await agent.run_validation_sweep()


if __name__ == "__main__":
    asyncio.run(main())
