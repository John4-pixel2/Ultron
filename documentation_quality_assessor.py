#!/usr/bin/env python3
"""
Comprehensive Documentation Quality Assessment System.

Analyzes all documentation and READMEs for quality, accuracy, and up-to-date status.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple


class DocumentationQualityAssessor:
    """Assesses documentation quality and up-to-date status."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.assessment_results = {}

    def assess_all_documentation(self) -> Dict[str, Any]:
        """Comprehensive assessment of all documentation."""
        print("📚 COMPREHENSIVE DOCUMENTATION QUALITY ASSESSMENT")
        print("=" * 80)
        print("Analyzing all READMEs and documentation for quality and accuracy")
        print()

        # Find all documentation files
        doc_files = self._find_documentation_files()

        # Assess each document
        assessments = {}
        for doc_file in doc_files:
            assessment = self._assess_document(doc_file)
            assessments[doc_file.name] = assessment

        # Analyze overall quality
        overall_quality = self._analyze_overall_quality(assessments)

        # Check accuracy against actual framework
        accuracy_analysis = self._check_accuracy_against_framework(assessments)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            assessments, overall_quality, accuracy_analysis
        )

        # Compile comprehensive report
        comprehensive_report = {
            "assessment_date": datetime.now().isoformat(),
            "total_documents": len(assessments),
            "overall_quality": overall_quality,
            "accuracy_analysis": accuracy_analysis,
            "individual_assessments": assessments,
            "recommendations": recommendations,
        }

        # Save report
        report_file = self.project_root / "documentation_quality_assessment.json"
        with open(report_file, "w") as f:
            json.dump(comprehensive_report, f, indent=2)

        print(f"📄 Assessment report saved: {report_file}")
        return comprehensive_report

    def _find_documentation_files(self) -> List[Path]:
        """Find all documentation files."""
        doc_files = []

        # README files
        readme_patterns = ["README*", "readme*"]
        for pattern in readme_patterns:
            doc_files.extend(self.project_root.glob(pattern))

        # Documentation directory
        docs_dir = self.project_root / "docs"
        if docs_dir.exists():
            doc_files.extend(docs_dir.rglob("*.md"))

        # Root level markdown files
        doc_files.extend(self.project_root.glob("*.md"))

        # Key documentation files
        key_docs = [
            "PROJECT_OVERVIEW.md",
            "ARCHITECTURE.md",
            "AI_MANAGER_DIRECTIVES.md",
            "ROADMAP.md",
            "CONTRIBUTING.md",
        ]

        for doc in key_docs:
            doc_file = self.project_root / doc
            if doc_file.exists():
                doc_files.append(doc_file)

        return sorted(list(set(doc_files)))

    def _assess_document(self, doc_file: Path) -> Dict[str, Any]:
        """Assess individual document quality."""
        content = doc_file.read_text()

        assessment = {
            "file_path": str(doc_file),
            "file_size": len(content),
            "line_count": len(content.splitlines()),
            "last_modified": datetime.fromtimestamp(
                doc_file.stat().st_mtime
            ).isoformat(),
            "quality_metrics": self._assess_quality_metrics(content),
            "content_analysis": self._analyze_content(content),
            "accuracy_issues": self._check_accuracy_issues(content, doc_file.name),
            "up_to_date_status": self._check_up_to_date_status(content, doc_file),
            "overall_score": 0,  # Will be calculated
        }

        # Calculate overall score
        assessment["overall_score"] = self._calculate_document_score(assessment)

        return assessment

    def _assess_quality_metrics(self, content: str) -> Dict[str, Any]:
        """Assess document quality metrics."""
        metrics = {
            "has_title": bool(re.search(r"^# ", content, re.MULTILINE)),
            "has_table_of_contents": bool(
                re.search(
                    r"## (Table of Contents|Contents|TOC)", content, re.IGNORECASE
                )
            ),
            "has_installation_instructions": bool(
                re.search(
                    r"(## Installation|## Getting Started|## Quick Start)",
                    content,
                    re.IGNORECASE,
                )
            ),
            "has_usage_examples": bool(
                re.search(r"(## Usage|## Examples|### Usage)", content, re.IGNORECASE)
            ),
            "has_api_documentation": bool(
                re.search(
                    r"(## API|## Documentation|## Reference)", content, re.IGNORECASE
                )
            ),
            "has_contributing_guidelines": bool(
                re.search(r"(## Contributing|## Development)", content, re.IGNORECASE)
            ),
            "has_license": bool(
                re.search(r"(## License|## Licensing)", content, re.IGNORECASE)
            ),
            "has_contact_info": bool(
                re.search(r"(## Contact|## Support|## Help)", content, re.IGNORECASE)
            ),
            "has_badges": bool(re.search(r"\[!\[.*?\]\]", content)),
            "code_blocks_count": len(re.findall(r"```", content)) // 2,
            "link_count": len(re.findall(r"\[.*?\]\(.*?\)", content)),
            "section_count": len(re.findall(r"^#+ ", content, re.MULTILINE)),
        }

        return metrics

    def _analyze_content(self, content: str) -> Dict[str, Any]:
        """Analyze document content."""
        analysis = {
            "primary_language": self._detect_language(content),
            "technical_depth": self._assess_technical_depth(content),
            "completeness": self._assess_completeness(content),
            "clarity": self._assess_clarity(content),
            "structure": self._assess_structure(content),
        }

        return analysis

    def _detect_language(self, content: str) -> str:
        """Detect primary language of documentation."""
        if any(
            word in content.lower()
            for word in [
                "die",
                "der",
                "das",
                "und",
                "ist",
                "mit",
                "für",
                "von",
                "auf",
                "an",
            ]
        ):
            return "German"
        elif any(
            word in content.lower()
            for word in ["el", "la", "los", "las", "de", "en", "con", "para", "por"]
        ):
            return "Spanish"
        elif any(
            word in content.lower()
            for word in ["и", "в", "на", "с", "по", "для", "от", "к", "у"]
        ):
            return "Russian"
        else:
            return "English"

    def _assess_technical_depth(self, content: str) -> str:
        """Assess technical depth of content."""
        technical_indicators = [
            "API",
            "endpoint",
            "authentication",
            "database",
            "framework",
            "architecture",
            "deployment",
            "configuration",
            "integration",
        ]

        technical_count = sum(
            1
            for indicator in technical_indicators
            if indicator.lower() in content.lower()
        )

        if technical_count >= 8:
            return "High"
        elif technical_count >= 4:
            return "Medium"
        else:
            return "Low"

    def _assess_completeness(self, content: str) -> str:
        """Assess completeness of documentation."""
        completeness_indicators = [
            "installation",
            "usage",
            "examples",
            "api",
            "contributing",
            "license",
            "contact",
            "troubleshooting",
            "faq",
        ]

        complete_count = sum(
            1
            for indicator in completeness_indicators
            if indicator.lower() in content.lower()
        )

        if complete_count >= 7:
            return "Complete"
        elif complete_count >= 4:
            return "Partial"
        else:
            return "Incomplete"

    def _assess_clarity(self, content: str) -> str:
        """Assess clarity of documentation."""
        # Simple clarity assessment based on structure
        has_clear_structure = bool(re.search(r"^#+ ", content, re.MULTILINE))
        has_examples = bool(re.search(r"```", content))
        has_links = bool(re.search(r"\[.*?\]\(.*?\)", content))

        clarity_score = sum([has_clear_structure, has_examples, has_links])

        if clarity_score >= 2:
            return "Clear"
        elif clarity_score >= 1:
            return "Moderate"
        else:
            return "Unclear"

    def _assess_structure(self, content: str) -> str:
        """Assess document structure."""
        headings = re.findall(r"^#+ ", content, re.MULTILINE)

        if len(headings) >= 10:
            return "Well-structured"
        elif len(headings) >= 5:
            return "Moderately structured"
        else:
            return "Poorly structured"

    def _check_accuracy_issues(self, content: str, filename: str) -> List[str]:
        """Check for accuracy issues in documentation."""
        issues = []

        # Check for outdated references
        if "localhost:8000" in content and filename == "README.md":
            issues.append(
                "Outdated port reference - should be updated to current dashboard port"
            )

        if "FastAPI" in content and "mission control" in content.lower():
            issues.append(
                "Mismatched technology description - describes FastAPI but project uses Streamlit"
            )

        # Check for placeholder content
        if "[Your Name]" in content or "your.email@example.com" in content:
            issues.append("Contains placeholder content that needs to be updated")

        if "<repository-url>" in content:
            issues.append("Contains placeholder repository URL")

        # Check for inconsistent naming
        if "Mission Control System" in content and "AI Manager System" in content:
            issues.append("Inconsistent system naming - should be unified")

        return issues

    def _check_up_to_date_status(self, content: str, doc_file: Path) -> Dict[str, Any]:
        """Check if documentation is up to date."""
        # Check file modification date
        mod_time = datetime.fromtimestamp(doc_file.stat().st_mtime)
        days_since_modified = (datetime.now() - mod_time).days

        # Check for version indicators
        has_version_info = bool(
            re.search(r"(version|v\d+\.\d+|last updated)", content, re.IGNORECASE)
        )

        # Check for recent features mentioned
        recent_features = [
            "swarm intelligence",
            "orchestrator brain",
            "strategic advisor",
            "neo swarm",
            "ai memory system",
            "supervisor redesign",
        ]

        mentions_recent_features = any(
            feature in content.lower() for feature in recent_features
        )

        status = {
            "days_since_modified": days_since_modified,
            "has_version_info": has_version_info,
            "mentions_recent_features": mentions_recent_features,
            "status": self._determine_up_to_date_status(
                days_since_modified, mentions_recent_features
            ),
        }

        return status

    def _determine_up_to_date_status(
        self, days_since_modified: int, mentions_recent_features: bool
    ) -> str:
        """Determine if documentation is up to date."""
        if days_since_modified <= 7 and mentions_recent_features:
            return "Current"
        elif days_since_modified <= 30:
            return "Recently updated"
        elif mentions_recent_features:
            return "Content current, file old"
        else:
            return "Outdated"

    def _calculate_document_score(self, assessment: Dict[str, Any]) -> float:
        """Calculate overall document quality score."""
        score = 0.0

        # Quality metrics (40%)
        metrics = assessment["quality_metrics"]
        metric_score = sum(
            [
                metrics["has_title"] * 10,
                metrics["has_table_of_contents"] * 10,
                metrics["has_installation_instructions"] * 15,
                metrics["has_usage_examples"] * 15,
                metrics["has_api_documentation"] * 10,
                metrics["has_contributing_guidelines"] * 5,
                metrics["has_license"] * 5,
                metrics["has_contact_info"] * 5,
                metrics["has_badges"] * 5,
                min(metrics["code_blocks_count"] * 2, 10),
                min(metrics["link_count"], 10),
                min(metrics["section_count"], 10),
            ]
        )
        score += metric_score * 0.4

        # Content analysis (30%)
        content = assessment["content_analysis"]
        content_score = sum(
            [
                content["technical_depth"] == "High" * 20,
                content["technical_depth"] == "Medium" * 10,
                content["completeness"] == "Complete" * 20,
                content["completeness"] == "Partial" * 10,
                content["clarity"] == "Clear" * 15,
                content["clarity"] == "Moderate" * 5,
                content["structure"] == "Well-structured" * 15,
                content["structure"] == "Moderately structured" * 5,
            ]
        )
        score += content_score * 0.3

        # Accuracy and up-to-date (30%)
        accuracy_issues = len(assessment["accuracy_issues"])
        up_to_date = assessment["up_to_date_status"]["status"]

        accuracy_score = max(0, 30 - accuracy_issues * 5)
        if up_to_date == "Current":
            accuracy_score += 10
        elif up_to_date == "Recently updated":
            accuracy_score += 5

        score += accuracy_score * 0.3

        return min(score, 100)

    def _analyze_overall_quality(self, assessments: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze overall documentation quality."""
        scores = [assessment["overall_score"] for assessment in assessments.values()]

        overall_quality = {
            "average_score": sum(scores) / len(scores),
            "highest_score": max(scores),
            "lowest_score": min(scores),
            "total_documents": len(assessments),
            "quality_distribution": {
                "excellent": len([s for s in scores if s >= 90]),
                "good": len([s for s in scores if 80 <= s < 90]),
                "fair": len([s for s in scores if 70 <= s < 80]),
                "poor": len([s for s in scores if s < 70]),
            },
        }

        return overall_quality

    def _check_accuracy_against_framework(
        self, assessments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check documentation accuracy against actual framework."""
        accuracy_analysis = {
            "technology_mismatches": [],
            "missing_components": [],
            "outdated_information": [],
            "inconsistent_naming": [],
            "overall_accuracy_score": 0,
        }

        # Check for technology mismatches
        for filename, assessment in assessments.items():
            content = Path(assessment["file_path"]).read_text()

            if "FastAPI" in content and filename == "README.md":
                accuracy_analysis["technology_mismatches"].append(
                    {
                        "file": filename,
                        "issue": "Describes FastAPI but project uses Streamlit",
                        "severity": "High",
                    }
                )

            if "mission control" in content.lower() and "AI Manager" not in content:
                accuracy_analysis["inconsistent_naming"].append(
                    {
                        "file": filename,
                        "issue": "Uses old 'Mission Control' naming",
                        "severity": "Medium",
                    }
                )

        # Calculate overall accuracy score
        total_issues = (
            len(accuracy_analysis["technology_mismatches"]) * 3
            + len(accuracy_analysis["missing_components"]) * 2
            + len(accuracy_analysis["outdated_information"]) * 1
            + len(accuracy_analysis["inconsistent_naming"]) * 1
        )

        max_possible_issues = len(assessments) * 5
        accuracy_analysis["overall_accuracy_score"] = max(
            0, 100 - (total_issues / max_possible_issues * 100)
        )

        return accuracy_analysis

    def _generate_recommendations(
        self,
        assessments: Dict[str, Any],
        overall_quality: Dict[str, Any],
        accuracy_analysis: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Generate improvement recommendations."""
        recommendations = []

        # Overall recommendations
        if overall_quality["average_score"] < 80:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "Overall Quality",
                    "recommendation": "Improve overall documentation quality",
                    "details": f"Average score is {overall_quality['average_score']:.1f}/100. Focus on improving structure, completeness, and clarity.",
                }
            )

        # Accuracy recommendations
        if accuracy_analysis["overall_accuracy_score"] < 90:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "Accuracy",
                    "recommendation": "Fix accuracy issues in documentation",
                    "details": f"Accuracy score is {accuracy_analysis['overall_accuracy_score']:.1f}/100. Address technology mismatches and outdated information.",
                }
            )

        # Specific file recommendations
        for filename, assessment in assessments.items():
            if assessment["overall_score"] < 70:
                recommendations.append(
                    {
                        "priority": "MEDIUM",
                        "category": "Individual File",
                        "recommendation": f"Improve {filename}",
                        "details": f"Score: {assessment['overall_score']:.1f}/100. Focus on: {', '.join(self._get_improvement_areas(assessment))}",
                    }
                )

        # Content recommendations
        outdated_files = [
            f
            for f, a in assessments.items()
            if a["up_to_date_status"]["status"] == "Outdated"
        ]
        if outdated_files:
            recommendations.append(
                {
                    "priority": "MEDIUM",
                    "category": "Content Updates",
                    "recommendation": "Update outdated documentation",
                    "details": f"Files needing updates: {', '.join(outdated_files)}",
                }
            )

        return recommendations

    def _get_improvement_areas(self, assessment: Dict[str, Any]) -> List[str]:
        """Get specific improvement areas for a document."""
        areas = []

        metrics = assessment["quality_metrics"]
        if not metrics["has_installation_instructions"]:
            areas.append("add installation instructions")
        if not metrics["has_usage_examples"]:
            areas.append("add usage examples")
        if not metrics["has_api_documentation"]:
            areas.append("add API documentation")

        content = assessment["content_analysis"]
        if content["technical_depth"] == "Low":
            areas.append("increase technical depth")
        if content["completeness"] == "Incomplete":
            areas.append("improve completeness")
        if content["clarity"] == "Unclear":
            areas.append("improve clarity")

        return areas


def main():
    """Main assessment function."""
    print("📚 DOCUMENTATION QUALITY ASSESSMENT")
    print("=" * 80)
    print("Analyzing all documentation for quality and accuracy")
    print()

    assessor = DocumentationQualityAssessor(Path(__file__).parent)
    report = assessor.assess_all_documentation()

    print(f"\n📊 ASSESSMENT SUMMARY:")
    print(f"   📁 Total Documents: {report['total_documents']}")
    print(
        f"   📈 Average Quality Score: {report['overall_quality']['average_score']:.1f}/100"
    )
    print(
        f"   🎯 Accuracy Score: {report['accuracy_analysis']['overall_accuracy_score']:.1f}/100"
    )
    print(f"   📋 Quality Distribution:")
    print(
        f"      Excellent (90+): {report['overall_quality']['quality_distribution']['excellent']}"
    )
    print(
        f"      Good (80-89): {report['overall_quality']['quality_distribution']['good']}"
    )
    print(
        f"      Fair (70-79): {report['overall_quality']['quality_distribution']['fair']}"
    )
    print(
        f"      Poor (<70): {report['overall_quality']['quality_distribution']['poor']}"
    )

    print(f"\n🔍 KEY FINDINGS:")

    # Show top issues
    if report["accuracy_analysis"]["technology_mismatches"]:
        print(
            f"   ⚠️  Technology Mismatches: {len(report['accuracy_analysis']['technology_mismatches'])}"
        )

    if report["accuracy_analysis"]["inconsistent_naming"]:
        print(
            f"   📝 Inconsistent Naming: {len(report['accuracy_analysis']['inconsistent_naming'])}"
        )

    print(f"\n📋 TOP RECOMMENDATIONS:")
    for i, rec in enumerate(report["recommendations"][:3], 1):
        print(f"   {i}. {rec['recommendation']} ({rec['priority']})")

    print(f"\n✅ ASSESSMENT COMPLETE!")
    print(f"📄 Detailed report saved to: documentation_quality_assessment.json")


if __name__ == "__main__":
    main()
