#!/usr/bin/env python3
"""
Simple Document Analyzer - Works without external libraries.

Fallback analyzer for when PDF libraries are not available.
"""

import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class SimpleDocumentAnalysis:
    """Represents simple analysis results for a document."""

    file_id: str
    file_name: str
    file_size: int
    file_type: str
    upload_time: str
    key_insights: List[str]
    risk_factors: List[str]
    recommendations: List[str]
    confidence_score: float
    analysis_time: datetime
    analysis_method: str


class SimpleDocumentAnalyzer:
    """Simple document analysis system that works without external libraries."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.analysis_results = (
            project_root / ".mission_data" / "simple_document_analysis.json"
        )

        self._initialize_system()

    def _initialize_system(self):
        """Initialize analysis system."""
        self.analysis_results.parent.mkdir(exist_ok=True)

        if not self.analysis_results.exists():
            initial_data = {
                "analyses": [],
                "total_analyzed": 0,
                "last_analysis": None,
                "created_at": datetime.now().isoformat(),
            }
            with open(self.analysis_results, "w") as f:
                json.dump(initial_data, f, indent=2)

    def analyze_from_metadata(
        self, file_id: str, file_info: Dict[str, Any]
    ) -> SimpleDocumentAnalysis:
        """Analyze document based on metadata and filename."""
        print(f"🔍 Analyzing document (metadata-based): {file_info['name']}")

        # Extract insights from filename and metadata
        insights = self._analyze_filename(file_info["name"])
        insights.extend(self._analyze_file_type(file_info["mime_type"]))
        insights.extend(self._analyze_file_size(file_info["size"]))

        # Identify risks based on file characteristics
        risks = self._identify_file_risks(file_info)

        # Generate recommendations
        recommendations = self._generate_file_recommendations(file_info, insights)

        # Calculate confidence based on available information
        confidence = self._calculate_metadata_confidence(file_info, insights)

        analysis = SimpleDocumentAnalysis(
            file_id=file_id,
            file_name=file_info["name"],
            file_size=file_info["size"],
            file_type=file_info["mime_type"],
            upload_time=file_info["upload_time"],
            key_insights=insights,
            risk_factors=risks,
            recommendations=recommendations,
            confidence_score=confidence,
            analysis_time=datetime.now(),
            analysis_method="Metadata Analysis",
        )

        self._save_analysis(analysis)
        return analysis

    def _analyze_filename(self, filename: str) -> List[str]:
        """Extract insights from filename."""
        insights = []
        filename_lower = filename.lower()

        # Technical indicators
        tech_keywords = [
            "api",
            "system",
            "architecture",
            "cloud",
            "engineer",
            "dev",
            "tech",
        ]
        for keyword in tech_keywords:
            if keyword in filename_lower:
                insights.append(
                    f"Filename suggests technical content: {keyword.title()}"
                )

        # Business indicators
        business_keywords = [
            "report",
            "analysis",
            "strategy",
            "plan",
            "proposal",
            "budget",
        ]
        for keyword in business_keywords:
            if keyword in filename_lower:
                insights.append(
                    f"Filename suggests business content: {keyword.title()}"
                )

        # Security indicators
        security_keywords = ["security", "risk", "audit", "compliance", "policy"]
        for keyword in security_keywords:
            if keyword in filename_lower:
                insights.append(
                    f"Filename suggests security content: {keyword.title()}"
                )

        # Date patterns
        date_pattern = r"\d{4}[-_]\d{1,2}[-_]\d{1,2}|\d{1,2}[-_]\d{1,2}[-_]\d{4}"
        if re.search(date_pattern, filename):
            insights.append("Filename contains date information")

        # Version patterns
        version_pattern = r"v\d+\.?\d*|version\d+|rev\d+"
        if re.search(version_pattern, filename_lower):
            insights.append("Filename appears to be versioned")

        return insights[:5]  # Limit insights

    def _analyze_file_type(self, mime_type: str) -> List[str]:
        """Extract insights from file type."""
        insights = []

        type_insights = {
            "application/pdf": "PDF document - likely formatted content",
            "text/plain": "Plain text - raw content",
            "application/json": "JSON data - structured information",
            "text/csv": "CSV data - tabular information",
            "application/vnd.ms-excel": "Excel spreadsheet - data analysis",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "Modern Excel - advanced data",
        }

        if mime_type in type_insights:
            insights.append(type_insights[mime_type])

        return insights

    def _analyze_file_size(self, size: int) -> List[str]:
        """Extract insights from file size."""
        insights = []
        size_kb = size / 1024
        size_mb = size_kb / 1024

        if size_mb > 10:
            insights.append(
                f"Large file ({size_mb:.1f}MB) - contains substantial content"
            )
        elif size_mb > 1:
            insights.append(f"Medium file ({size_mb:.1f}MB) - moderate content")
        elif size_kb > 100:
            insights.append(f"Small file ({size_kb:.0f}KB) - focused content")
        else:
            insights.append(f"Very small file ({size_kb:.0f}KB) - minimal content")

        return insights

    def _identify_file_risks(self, file_info: Dict[str, Any]) -> List[str]:
        """Identify potential risks based on file characteristics."""
        risks = []

        # Size-related risks
        if file_info["size"] > 50 * 1024 * 1024:  # 50MB
            risks.append("Large file size may impact processing performance")

        # Type-related risks
        if file_info["mime_type"] == "application/pdf":
            risks.append(
                "PDF content extraction may be incomplete without specialized libraries"
            )

        # Filename risks
        filename_lower = file_info["name"].lower()
        risk_keywords = ["confidential", "secret", "private", "internal", "sensitive"]
        for keyword in risk_keywords:
            if keyword in filename_lower:
                risks.append(f"Filename suggests sensitive content: {keyword.title()}")
                break

        return risks[:3]  # Limit risks

    def _generate_file_recommendations(
        self, file_info: Dict[str, Any], insights: List[str]
    ) -> List[str]:
        """Generate recommendations based on file analysis."""
        recommendations = []

        # General recommendations
        recommendations.append("Store file securely with proper access controls")
        recommendations.append("Consider content extraction for detailed analysis")

        # Size-based recommendations
        if file_info["size"] > 10 * 1024 * 1024:  # 10MB
            recommendations.append(
                "Consider splitting large files for easier processing"
            )

        # Type-based recommendations
        if file_info["mime_type"] == "application/pdf":
            recommendations.append("Install PDF libraries for content extraction")
        elif file_info["mime_type"] in ["text/csv", "application/vnd.ms-excel"]:
            recommendations.append("Use data analysis tools for spreadsheet content")

        # Insight-based recommendations
        if any("technical" in insight.lower() for insight in insights):
            recommendations.append("Forward to technical team for review")

        if any("business" in insight.lower() for insight in insights):
            recommendations.append("Include in business strategy discussions")

        if any("security" in insight.lower() for insight in insights):
            recommendations.append("Review with security team")

        return recommendations[:5]  # Limit recommendations

    def _calculate_metadata_confidence(
        self, file_info: Dict[str, Any], insights: List[str]
    ) -> float:
        """Calculate confidence score based on metadata analysis."""
        confidence = 0.5  # Base confidence for metadata analysis

        # Boost confidence based on insights
        if len(insights) >= 3:
            confidence += 0.2
        elif len(insights) >= 1:
            confidence += 0.1

        # Boost confidence based on file size (larger files provide more data)
        if file_info["size"] > 1024 * 1024:  # 1MB
            confidence += 0.1

        # Boost confidence for known file types
        if file_info["mime_type"] in [
            "application/pdf",
            "text/plain",
            "application/json",
        ]:
            confidence += 0.1

        return min(confidence, 1.0)

    def _save_analysis(self, analysis: SimpleDocumentAnalysis):
        """Save analysis results."""
        # Load existing data
        with open(self.analysis_results, "r") as f:
            data = json.load(f)

        # Add new analysis
        analysis_record = {
            "file_id": analysis.file_id,
            "file_name": analysis.file_name,
            "file_size": analysis.file_size,
            "file_type": analysis.file_type,
            "upload_time": analysis.upload_time,
            "key_insights": analysis.key_insights,
            "risk_factors": analysis.risk_factors,
            "recommendations": analysis.recommendations,
            "confidence_score": analysis.confidence_score,
            "analysis_time": analysis.analysis_time.isoformat(),
            "analysis_method": analysis.analysis_method,
        }

        data["analyses"].append(analysis_record)
        data["total_analyzed"] += 1
        data["last_analysis"] = analysis.analysis_time.isoformat()

        # Save updated data
        with open(self.analysis_results, "w") as f:
            json.dump(data, f, indent=2)

    def get_analysis(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get analysis results for a file."""
        with open(self.analysis_results, "r") as f:
            data = json.load(f)

        for analysis in data["analyses"]:
            if analysis["file_id"] == file_id:
                return analysis
        return None


# Simple Manager Assistant
class SimpleManagerAssistant:
    """Simple Manager Assistant that works with metadata analysis."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.analyzer = SimpleDocumentAnalyzer(project_root)

    def process_uploaded_document(self, file_id: str) -> Dict[str, Any]:
        """Process a newly uploaded document."""
        # Get file info from upload system
        from file_upload_system import FileUploadSystem

        upload_system = FileUploadSystem(self.project_root)
        file_info = upload_system.get_file_info(file_id)

        if not file_info:
            raise ValueError(f"File {file_id} not found")

        # Analyze document
        analysis = self.analyzer.analyze_from_metadata(file_id, file_info)

        # Generate manager summary
        manager_summary = self._generate_manager_summary(analysis)

        return {
            "file_info": file_info,
            "analysis": analysis,
            "manager_summary": manager_summary,
            "next_actions": self._suggest_next_actions(analysis),
        }

    def _generate_manager_summary(self, analysis: SimpleDocumentAnalysis) -> str:
        """Generate executive summary for manager."""
        summary = f"📊 Document Analysis Summary\n\n"
        summary += f"**File:** {analysis.file_name}\n"
        summary += f"**Type:** {analysis.file_type}\n"
        summary += f"**Size:** {analysis.file_size / 1024:.1f} KB\n"
        summary += f"**Confidence:** {analysis.confidence_score:.1%}\n"
        summary += f"**Method:** {analysis.analysis_method}\n"
        summary += (
            f"**Analyzed:** {analysis.analysis_time.strftime('%Y-%m-%d %H:%M')}\n\n"
        )

        if analysis.key_insights:
            summary += f"**Key Insights:**\n"
            for insight in analysis.key_insights:
                summary += f"• {insight}\n"
            summary += "\n"

        if analysis.risk_factors:
            summary += f"**Risk Factors:**\n"
            for risk in analysis.risk_factors:
                summary += f"⚠️ {risk}\n"
            summary += "\n"

        return summary

    def _suggest_next_actions(self, analysis: SimpleDocumentAnalysis) -> List[str]:
        """Suggest next actions for the manager."""
        actions = []

        if analysis.risk_factors:
            actions.append("🔍 Review risk factors and mitigation strategies")

        if "technical" in str(analysis.key_insights).lower():
            actions.append("👥 Forward to technical team for evaluation")

        if "business" in str(analysis.key_insights).lower():
            actions.append("📊 Include in business planning discussions")

        if "security" in str(analysis.key_insights).lower():
            actions.append("🔐 Consult security team for review")

        actions.append("📋 Store analysis in project knowledge base")
        actions.append("🔄 Schedule follow-up if detailed content analysis needed")

        return actions
