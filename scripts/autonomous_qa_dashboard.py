#!/usr/bin/env python3
"""
Autonomous QA Testing System for Dashboard
Implements psychology-based user experience testing as per QA Tech patterns
"""

import asyncio
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import requests


class AutonomousQATester:
    """Autonomous QA system for dashboard testing"""

    def __init__(self, base_url: str = "http://localhost:5174"):
        self.base_url = base_url
        self.test_results = []
        self.issues_found = []

    async def run_comprehensive_tests(self) -> Dict[str, Any]:
        """Run complete QA test suite"""
        print("🚀 Starting Autonomous QA Testing...")

        test_suites = [
            self.test_dashboard_load,
            self.test_system_pages_uniqueness,
            self.test_navigation_flow,
            self.test_data_differentiation,
            self.test_user_experience_patterns,
            self.test_performance_metrics,
            self.test_error_handling,
        ]

        results = {}
        for test_suite in test_suites:
            try:
                result = await test_suite()
                results[test_suite.__name__] = result
                print(f"✅ {test_suite.__name__}: {result['status']}")
            except Exception as e:
                results[test_suite.__name__] = {
                    "status": "FAILED",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat(),
                }
                print(f"❌ {test_suite.__name__}: {str(e)}")

        return await self.generate_qa_report(results)

    async def test_dashboard_load(self) -> Dict[str, Any]:
        """Test main dashboard loading and content"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)

            issues = []

            # Check basic HTTP status
            if response.status_code != 200:
                issues.append(f"HTTP {response.status_code} error")

            # Check for essential elements
            content = response.text

            required_elements = [
                "System Overview",
                "AI Systems",
                "Performance Analytics",
                "Recent Activity",
            ]

            for element in required_elements:
                if element not in content:
                    issues.append(f"Missing element: {element}")

            # Check for dynamic data indicators
            if "AI Systems 5" in content and "Active Tasks 12" in content:
                issues.append("Static mock data detected - needs dynamic content")

            return {
                "status": "PASS" if len(issues) == 0 else "FAIL",
                "issues": issues,
                "response_time": response.elapsed.total_seconds(),
                "content_length": len(content),
            }

        except Exception as e:
            return {"status": "ERROR", "error": str(e)}

    async def test_system_pages_uniqueness(self) -> Dict[str, Any]:
        """Test that system pages have unique content"""
        systems = [
            "dynamic_learning",
            "enhanced_memory",
            "research_lab",
            "autonomous_qa",
            "security",
        ]
        page_contents = {}
        uniqueness_issues = []

        for system_id in systems:
            try:
                response = requests.get(
                    f"{self.base_url}/systems/{system_id}/", timeout=10
                )
                if response.status_code == 200:
                    page_contents[system_id] = response.text
                else:
                    uniqueness_issues.append(
                        f"Page {system_id}: HTTP {response.status_code}"
                    )
            except Exception as e:
                uniqueness_issues.append(f"Page {system_id}: {str(e)}")

        # Check for duplicate content
        if len(page_contents) > 1:
            contents_list = list(page_contents.values())
            for i, content1 in enumerate(contents_list):
                for j, content2 in enumerate(contents_list[i + 1 :], i + 1):
                    similarity = self.calculate_similarity(content1, content2)
                    if similarity > 0.8:  # 80% similarity threshold
                        system1 = list(page_contents.keys())[i]
                        system2 = list(page_contents.keys())[j]
                        uniqueness_issues.append(
                            f"High similarity between {system1} and {system2}: {similarity:.2%}"
                        )

        return {
            "status": "PASS" if len(uniqueness_issues) == 0 else "FAIL",
            "issues": uniqueness_issues,
            "pages_tested": len(page_contents),
        }

    async def test_navigation_flow(self) -> Dict[str, Any]:
        """Test navigation between pages"""
        navigation_tests = [
            ("/", "Dashboard"),
            ("/systems", "AI Systems"),
            ("/systems/dynamic_learning", "Dynamic Learning Details"),
        ]

        nav_issues = []

        for path, expected_content in navigation_tests:
            try:
                response = requests.get(f"{self.base_url}{path}", timeout=10)
                if response.status_code != 200:
                    nav_issues.append(
                        f"Navigation to {path}: HTTP {response.status_code}"
                    )
                elif expected_content not in response.text:
                    nav_issues.append(
                        f"Navigation to {path}: Missing expected content '{expected_content}'"
                    )
            except Exception as e:
                nav_issues.append(f"Navigation to {path}: {str(e)}")

        return {
            "status": "PASS" if len(nav_issues) == 0 else "FAIL",
            "issues": nav_issues,
            "routes_tested": len(navigation_tests),
        }

    async def test_data_differentiation(self) -> Dict[str, Any]:
        """Test that different systems show different data"""
        try:
            # Test main dashboard
            dashboard_response = requests.get(f"{self.base_url}/", timeout=10)
            dashboard_content = dashboard_response.text

            data_issues = []

            # Look for patterns that indicate identical data
            if dashboard_content.count("Adaptive learning loops") > 1:
                data_issues.append("Duplicate system descriptions detected")

            if (
                dashboard_content.count("94%") > 2
            ):  # Success rate appearing too many times
                data_issues.append("Identical performance metrics across systems")

            # Check for system-specific identifiers
            system_identifiers = [
                "Dynamic Learning",
                "Enhanced Memory",
                "Research Lab",
                "Autonomous QA",
                "Security Agent",
            ]

            for identifier in system_identifiers:
                if identifier not in dashboard_content:
                    data_issues.append(f"Missing system identifier: {identifier}")

            return {
                "status": "PASS" if len(data_issues) == 0 else "FAIL",
                "issues": data_issues,
            }

        except Exception as e:
            return {"status": "ERROR", "error": str(e)}

    async def test_user_experience_patterns(self) -> Dict[str, Any]:
        """Test UX patterns based on psychology principles"""
        ux_issues = []

        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            content = response.text

            # Check for interactive elements
            interactive_elements = ["button", "onclick", "href=", "Details →"]

            missing_interactions = []
            for element in interactive_elements:
                if element not in content:
                    missing_interactions.append(element)

            if missing_interactions:
                ux_issues.append(
                    f"Missing interactive elements: {missing_interactions}"
                )

            # Check for visual hierarchy
            if 'class="text-3xl' not in content and 'class="text-2xl' not in content:
                ux_issues.append("Poor visual hierarchy - missing heading styles")

            # Check for status indicators
            if "bg-green-100" not in content:
                ux_issues.append("Missing status indicators for user feedback")

            return {
                "status": "PASS" if len(ux_issues) == 0 else "FAIL",
                "issues": ux_issues,
                "psychology_score": max(0, 100 - len(ux_issues) * 10),
            }

        except Exception as e:
            return {"status": "ERROR", "error": str(e)}

    async def test_performance_metrics(self) -> Dict[str, Any]:
        """Test performance and loading times"""
        performance_issues = []

        pages_to_test = ["/", "/systems", "/systems/dynamic_learning/"]
        load_times = []

        for page in pages_to_test:
            try:
                start_time = time.time()
                response = requests.get(f"{self.base_url}{page}", timeout=10)
                load_time = time.time() - start_time
                load_times.append(load_time)

                if load_time > 3.0:  # 3 second threshold
                    performance_issues.append(
                        f"Slow load time for {page}: {load_time:.2f}s"
                    )

                if response.status_code != 200:
                    performance_issues.append(
                        f"Failed to load {page}: HTTP {response.status_code}"
                    )

            except Exception as e:
                performance_issues.append(
                    f"Performance test failed for {page}: {str(e)}"
                )

        avg_load_time = sum(load_times) / len(load_times) if load_times else 0

        return {
            "status": "PASS" if len(performance_issues) == 0 else "FAIL",
            "issues": performance_issues,
            "average_load_time": avg_load_time,
            "pages_tested": len(pages_to_test),
        }

    async def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling and edge cases"""
        error_handling_issues = []

        # Test 404 handling
        try:
            response = requests.get(f"{self.base_url}/nonexistent-page", timeout=10)
            if response.status_code == 404:
                if (
                    "404" not in response.text
                    and "not found" not in response.text.lower()
                ):
                    error_handling_issues.append("Poor 404 error handling")
            else:
                error_handling_issues.append(
                    f"Unexpected status for 404 test: {response.status_code}"
                )
        except Exception as e:
            error_handling_issues.append(f"404 test error: {str(e)}")

        # Test invalid system ID
        try:
            response = requests.get(
                f"{self.base_url}/systems/invalid_system/", timeout=10
            )
            if response.status_code == 200:
                if "System Not Found" not in response.text:
                    error_handling_issues.append(
                        "Missing error message for invalid system"
                    )
        except Exception as e:
            error_handling_issues.append(f"Invalid system test error: {str(e)}")

        return {
            "status": "PASS" if len(error_handling_issues) == 0 else "FAIL",
            "issues": error_handling_issues,
        }

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two text contents"""
        # Simple similarity based on common words
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union) if union else 0

    async def generate_qa_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive QA report with recommendations"""

        total_tests = len(results)
        passed_tests = sum(1 for r in results.values() if r.get("status") == "PASS")
        failed_tests = total_tests - passed_tests

        all_issues = []
        for test_name, result in results.items():
            if "issues" in result:
                for issue in result["issues"]:
                    all_issues.append(
                        {
                            "test": test_name,
                            "issue": issue,
                            "severity": self.assess_severity(issue),
                        }
                    )

        # Sort issues by severity
        all_issues.sort(key=lambda x: x["severity"], reverse=True)

        recommendations = self.generate_recommendations(all_issues)

        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "success_rate": (
                    (passed_tests / total_tests) * 100 if total_tests > 0 else 0
                ),
            },
            "test_results": results,
            "issues_found": all_issues,
            "recommendations": recommendations,
            "psychology_score": self.calculate_psychology_score(results),
            "production_readiness": self.assess_production_readiness(
                passed_tests, total_tests
            ),
        }

        # Save report
        await self.save_qa_report(report)

        return report

    def assess_severity(self, issue: str) -> int:
        """Assess issue severity (1-5, 5 being highest)"""
        issue_lower = issue.lower()

        if any(
            keyword in issue_lower
            for keyword in ["http 5", "error", "failed", "missing"]
        ):
            return 5  # Critical
        elif any(
            keyword in issue_lower for keyword in ["duplicate", "identical", "static"]
        ):
            return 4  # High
        elif any(keyword in issue_lower for keyword in ["slow", "timeout"]):
            return 3  # Medium
        elif any(keyword in issue_lower for keyword in ["missing element", "poor"]):
            return 2  # Low
        else:
            return 1  # Info

    def generate_recommendations(self, issues: List[Dict]) -> List[str]:
        """Generate specific recommendations based on issues found"""
        recommendations = []

        if any("static" in issue["issue"].lower() for issue in issues):
            recommendations.append(
                "🔧 CRITICAL: Replace static mock data with dynamic API calls"
            )
            recommendations.append("📊 Implement real-time data fetching from backend")

        if any("duplicate" in issue["issue"].lower() for issue in issues):
            recommendations.append("🎨 UI/UX: Create unique content for each AI system")
            recommendations.append(
                "📝 Add system-specific descriptions and capabilities"
            )

        if any("navigation" in issue["issue"].lower() for issue in issues):
            recommendations.append(
                "🧭 Fix routing issues and ensure all pages load correctly"
            )

        if any("interactive" in issue["issue"].lower() for issue in issues):
            recommendations.append(
                "🖱️ Add proper click handlers and interactive elements"
            )

        if any("slow" in issue["issue"].lower() for issue in issues):
            recommendations.append(
                "⚡ Optimize page load times and implement lazy loading"
            )

        return recommendations

    def calculate_psychology_score(self, results: Dict[str, Any]) -> int:
        """Calculate user experience psychology score"""
        if "test_user_experience_patterns" in results:
            return results["test_user_experience_patterns"].get("psychology_score", 0)
        return 0

    def assess_production_readiness(self, passed: int, total: int) -> str:
        """Assess if system is ready for production"""
        success_rate = (passed / total) * 100 if total > 0 else 0

        if success_rate >= 90:
            return "PRODUCTION READY"
        elif success_rate >= 75:
            return "NEEDS MINOR FIXES"
        elif success_rate >= 50:
            return "NEEDS MAJOR FIXES"
        else:
            return "NOT READY"

    async def save_qa_report(self, report: Dict[str, Any]):
        """Save QA report to file"""
        report_path = Path("qa_reports")
        report_path.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"qa_report_{timestamp}.json"

        with open(report_path / filename, "w") as f:
            json.dump(report, f, indent=2)

        print(f"📄 QA Report saved: {report_path / filename}")


async def main():
    """Run autonomous QA testing"""
    tester = AutonomousQATester()

    print("🤖 Autonomous QA Testing System")
    print("=" * 50)

    report = await tester.run_comprehensive_tests()

    print("\n" + "=" * 50)
    print("📊 QA TEST SUMMARY")
    print("=" * 50)
    print(f"Tests Passed: {report['summary']['passed']}/{report['summary']['total']}")
    print(f"Success Rate: {report['summary']['success_rate']:.1f}%")
    print(f"Psychology Score: {report['psychology_score']}/100")
    print(f"Production Readiness: {report['production_readiness']}")

    if report["issues_found"]:
        print(f"\n🚨 ISSUES FOUND ({len(report['issues_found'])}):")
        for issue in report["issues_found"][:5]:  # Show top 5
            print(f"  • {issue['issue']}")

    print(f"\n💡 RECOMMENDATIONS:")
    for rec in report["recommendations"][:5]:  # Show top 5
        print(f"  {rec}")

    return report


if __name__ == "__main__":
    asyncio.run(main())
