#!/usr/bin/env python3
"""
Validation Results Tracking System
Tracks and manages validation results across branches
"""

import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional


class ValidationTracker:
    def __init__(self, project_root: str = None):
        """Initialize validation tracker"""
        if project_root is None:
            self.project_root = Path.cwd()
        else:
            self.project_root = Path(project_root)

        self.results_file = self.project_root / "validation_results.json"
        self.ensure_results_file()

    def ensure_results_file(self):
        """Ensure results file exists with proper structure"""
        if not self.results_file.exists():
            initial_data = {
                "metadata": {
                    "created_at": datetime.now().isoformat(),
                    "version": "1.0.0",
                    "project_root": str(self.project_root),
                },
                "branches": {},
            }
            self.save_results(initial_data)

    def load_results(self) -> Dict[str, Any]:
        """Load validation results from file"""
        try:
            with open(self.results_file, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.ensure_results_file()
            return self.load_results()

    def save_results(self, data: Dict[str, Any]):
        """Save validation results to file"""
        with open(self.results_file, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def get_current_branch(self) -> str:
        """Get current git branch name"""
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=self.project_root,
                capture_output=True,
                text=True,
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError:
            return "unknown"

    def record_results(
        self, category: str, results: Dict[str, Any], branch: str = None
    ):
        """Record validation results for a specific category"""
        if branch is None:
            branch = self.get_current_branch()

        data = self.load_results()

        if "branches" not in data:
            data["branches"] = {}

        if branch not in data["branches"]:
            data["branches"][branch] = {}

        data["branches"][branch][category] = {
            **results,
            "timestamp": datetime.now().isoformat(),
            "branch": branch,
        }

        self.save_results(data)
        print(f"✅ Results recorded for branch '{branch}', category '{category}'")

    def record_schema_validation(
        self,
        tables_validated: int,
        indexes_created: int,
        rls_policies_updated: int,
        performance_improvement: float,
        status: str = "passed",
    ) -> Dict[str, Any]:
        """Record schema validation results"""
        results = {
            "type": "schema_validation",
            "status": status,
            "metrics": {
                "tables_validated": tables_validated,
                "indexes_created": indexes_created,
                "rls_policies_updated": rls_policies_updated,
                "performance_improvement_percent": performance_improvement,
            },
        }

        self.record_results("schema_validation", results)
        return results

    def record_ai_testing(
        self,
        experiments_run: int,
        successful_experiments: int,
        coverage_percentage: float,
        bugs_found: int = 0,
        status: str = "completed",
    ) -> Dict[str, Any]:
        """Record AI testing results"""
        results = {
            "type": "ai_testing",
            "status": status,
            "metrics": {
                "experiments_run": experiments_run,
                "successful_experiments": successful_experiments,
                "success_rate": (
                    successful_experiments / experiments_run
                    if experiments_run > 0
                    else 0
                ),
                "coverage_percentage": coverage_percentage,
                "bugs_found": bugs_found,
            },
        }

        self.record_results("ai_testing", results)
        return results

    def record_integration_test(
        self,
        tests_run: int,
        tests_passed: int,
        conflicts_resolved: int,
        integration_time_minutes: float,
        status: str = "passed",
    ) -> Dict[str, Any]:
        """Record integration test results"""
        results = {
            "type": "integration_test",
            "status": status,
            "metrics": {
                "tests_run": tests_run,
                "tests_passed": tests_passed,
                "success_rate": tests_passed / tests_run if tests_run > 0 else 0,
                "conflicts_resolved": conflicts_resolved,
                "integration_time_minutes": integration_time_minutes,
            },
        }

        self.record_results("integration_test", results)
        return results

    def generate_report(self, branch: str = None) -> Dict[str, Any]:
        """Generate validation report for specific branch or all branches"""
        data = self.load_results()

        if branch:
            return data["branches"].get(branch, {})

        return data["branches"]

    def get_branch_summary(self, branch: str) -> Dict[str, Any]:
        """Get summary of all validation results for a branch"""
        data = self.load_results()
        branch_data = data["branches"].get(branch, {})

        if not branch_data:
            return {"status": "no_results", "branch": branch}

        summary = {
            "branch": branch,
            "last_updated": max(
                result.get("timestamp", "") for result in branch_data.values()
            ),
            "categories": list(branch_data.keys()),
            "overall_status": "healthy",
        }

        # Check for any failed validations
        for category, results in branch_data.items():
            if results.get("status") == "failed":
                summary["overall_status"] = "failed"
                break
            elif results.get("status") == "warning":
                summary["overall_status"] = "warning"

        return summary

    def compare_branches(self, branch1: str, branch2: str) -> Dict[str, Any]:
        """Compare validation results between two branches"""
        data = self.load_results()

        b1_data = data["branches"].get(branch1, {})
        b2_data = data["branches"].get(branch2, {})

        comparison = {"branches": [branch1, branch2], "categories": {}, "summary": {}}

        # Compare common categories
        common_categories = set(b1_data.keys()) & set(b2_data.keys())

        for category in common_categories:
            b1_result = b1_data[category]
            b2_result = b2_data[category]

            comparison["categories"][category] = {
                branch1: b1_result.get("status", "unknown"),
                branch2: b2_result.get("status", "unknown"),
                "metrics_comparison": {},
            }

            # Compare metrics if available
            if "metrics" in b1_result and "metrics" in b2_result:
                for metric in b1_result["metrics"]:
                    if metric in b2_result["metrics"]:
                        comparison["categories"][category]["metrics_comparison"][
                            metric
                        ] = {
                            branch1: b1_result["metrics"][metric],
                            branch2: b2_result["metrics"][metric],
                        }

        return comparison

    def export_report(self, output_file: str = None, branch: str = None):
        """Export validation report to file"""
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"validation_report_{timestamp}.json"

        report_data = self.generate_report(branch)

        output_path = self.project_root / output_file
        with open(output_path, "w") as f:
            json.dump(report_data, f, indent=2, default=str)

        print(f"📊 Validation report exported to: {output_path}")
        return output_path


def main():
    """CLI interface for validation tracker"""
    import argparse

    parser = argparse.ArgumentParser(description="Validation Results Tracker")
    parser.add_argument("--branch", help="Specify branch name")
    parser.add_argument("--report", action="store_true", help="Generate report")
    parser.add_argument("--export", help="Export report to file")
    parser.add_argument("--summary", help="Get branch summary")
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("BRANCH1", "BRANCH2"),
        help="Compare two branches",
    )

    args = parser.parse_args()

    tracker = ValidationTracker()

    if args.report:
        report = tracker.generate_report(args.branch)
        print(json.dumps(report, indent=2, default=str))

    elif args.summary:
        summary = tracker.get_branch_summary(args.summary)
        print(json.dumps(summary, indent=2, default=str))

    elif args.compare:
        comparison = tracker.compare_branches(args.compare[0], args.compare[1])
        print(json.dumps(comparison, indent=2, default=str))

    elif args.export:
        tracker.export_report(args.export, args.branch)

    else:
        print("Validation Results Tracker")
        print(f"Current branch: {tracker.get_current_branch()}")
        print(f"Results file: {tracker.results_file}")
        print("\nAvailable commands:")
        print("  --report [branch]     Generate validation report")
        print("  --summary branch       Get branch summary")
        print("  --compare b1 b2        Compare two branches")
        print("  --export [file]        Export report to file")


if __name__ == "__main__":
    main()
