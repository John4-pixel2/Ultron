#!/usr/bin/env python3
"""
Document Analyzer for AI Banking Supervisor.

Analyzes uploaded files using AI agents and provides insights.
"""

import json
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class DocumentAnalysis:
    """Represents analysis results for a document."""

    file_id: str
    file_name: str
    content_summary: str
    key_insights: List[str]
    risk_factors: List[str]
    recommendations: List[str]
    confidence_score: float
    analysis_time: datetime
    agent_used: str


class DocumentAnalyzer:
    """AI-powered document analysis system."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.analysis_results = (
            project_root / ".mission_data" / "document_analysis.json"
        )
        self.upload_dir = project_root / "uploads"

        self._initialize_system()

    def _initialize_system(self):
        """Initialize analysis system."""
        self.analysis_results.parent.mkdir(exist_ok=True)

        if not self.analysis_results.exists():
            initial_data = {
                "analyses": [],
                "total_analyzed": 0,
                "last_analysis": None,
                "supported_formats": ["pdf", "txt", "json", "csv"],
                "created_at": datetime.now().isoformat(),
            }
            with open(self.analysis_results, "w") as f:
                json.dump(initial_data, f, indent=2)

    def _extract_pdf_content(self, file_path: Path) -> Tuple[str, float]:
        """Extract text content from PDF using multiple methods."""
        content = ""
        confidence = 0.0

        # Method 1: Try PyPDF2 (most common)
        try:
            import PyPDF2

            with open(file_path, "rb") as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    content += page.extract_text() + "\n"
            confidence = 0.8 if content.strip() else 0.0
        except ImportError:
            pass
        except Exception as e:
            print(f"PyPDF2 failed: {e}")

        # Method 2: Try pdfplumber (better quality)
        if confidence < 0.5:
            try:
                import pdfplumber

                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            content += page_text + "\n"
                confidence = 0.9 if content.strip() else 0.0
            except ImportError:
                pass
            except Exception as e:
                print(f"pdfplumber failed: {e}")

        # Method 3: Try OCR with pytesseract (last resort)
        if confidence < 0.3:
            try:
                import pdf2image
                import pytesseract
                from PIL import Image

                images = pdf2image.convert_from_path(file_path)
                for image in images:
                    text = pytesseract.image_to_string(image)
                    content += text + "\n"
                confidence = 0.7 if content.strip() else 0.0
            except ImportError:
                pass
            except Exception as e:
                print(f"OCR failed: {e}")

        return content.strip(), confidence

    def _extract_text_content(self, file_path: Path) -> Tuple[str, float]:
        """Extract content from text files."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return content, 1.0
        except UnicodeDecodeError:
            try:
                with open(file_path, "r", encoding="latin-1") as f:
                    content = f.read()
                return content, 0.9
            except Exception as e:
                return f"Error reading file: {e}", 0.0

    def _extract_json_content(self, file_path: Path) -> Tuple[str, float]:
        """Extract and format JSON content."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            content = json.dumps(data, indent=2)
            return content, 1.0
        except Exception as e:
            return f"Invalid JSON: {e}", 0.0

    def _extract_csv_content(self, file_path: Path) -> Tuple[str, float]:
        """Extract and analyze CSV content."""
        try:
            import pandas as pd

            df = pd.read_csv(file_path)

            # Basic analysis
            analysis = f"CSV Analysis:\n"
            analysis += f"- Rows: {len(df)}\n"
            analysis += f"- Columns: {len(df.columns)}\n"
            analysis += f"- Column names: {', '.join(df.columns)}\n\n"

            # Sample data
            analysis += "Sample data (first 5 rows):\n"
            analysis += df.head().to_string()

            return analysis, 1.0
        except ImportError:
            # Fallback without pandas
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            analysis = f"CSV File (no pandas):\n"
            analysis += f"- Lines: {len(lines)}\n"
            analysis += f"- First line: {lines[0] if lines else 'Empty'}\n"
            return analysis, 0.7
        except Exception as e:
            return f"Error reading CSV: {e}", 0.0

    def _extract_content(self, file_path: Path, mime_type: str) -> Tuple[str, float]:
        """Extract content based on file type."""
        if mime_type == "application/pdf":
            return self._extract_pdf_content(file_path)
        elif mime_type.startswith("text/"):
            return self._extract_text_content(file_path)
        elif mime_type == "application/json":
            return self._extract_json_content(file_path)
        elif mime_type in [
            "text/csv",
            "application/vnd.ms-excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ]:
            return self._extract_csv_content(file_path)
        else:
            return f"Unsupported file type: {mime_type}", 0.0

    def _analyze_content_with_ai(self, content: str, file_name: str) -> Dict[str, Any]:
        """Analyze content using AI agents."""
        # Simulated AI analysis (in production, use real AI client)
        analysis = {
            "summary": self._generate_summary(content),
            "key_insights": self._extract_insights(content),
            "risk_factors": self._identify_risks(content, file_name),
            "recommendations": self._generate_recommendations(content, file_name),
            "confidence": min(len(content) / 1000, 1.0),  # Simple confidence metric
            "processing_time": datetime.now().isoformat(),
        }
        return analysis

    def _generate_summary(self, content: str) -> str:
        """Generate content summary."""
        if not content.strip():
            return "No content available for analysis."

        # Simple summary extraction
        sentences = re.split(r"[.!?]+", content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) <= 3:
            summary = " ".join(sentences)
        else:
            # Take first and last sentences, plus a middle one
            summary = (
                f"{sentences[0]}. {sentences[len(sentences)//2]}. {sentences[-1]}."
            )

        # Limit summary length
        if len(summary) > 500:
            summary = summary[:497] + "..."

        return summary

    def _extract_insights(self, content: str) -> List[str]:
        """Extract key insights from content."""
        insights = []

        # Look for patterns that indicate important information
        patterns = {
            "financial": [
                r"\$\s*\d+",
                r"\d+\s*%",
                r"budget",
                "cost",
                "revenue",
                "profit",
            ],
            "technical": [r"API", "database", "system", "architecture", "framework"],
            "security": [
                r"security",
                "risk",
                "vulnerability",
                "encryption",
                "authentication",
            ],
            "compliance": [r"compliance", "regulation", "audit", "policy", "standard"],
        }

        for category, keywords in patterns.items():
            matches = []
            for keyword in keywords:
                if re.search(keyword, content, re.IGNORECASE):
                    matches.append(keyword)

            if matches:
                insights.append(
                    f"Contains {category} information: {', '.join(matches[:3])}"
                )

        # Add general insights
        if len(content) > 10000:
            insights.append("Large document with detailed information")
        elif "table" in content.lower() or "data" in content.lower():
            insights.append("Contains structured data or tables")

        return insights[:5]  # Limit to 5 insights

    def _identify_risks(self, content: str, file_name: str) -> List[str]:
        """Identify potential risk factors."""
        risks = []

        # Risk keywords
        risk_keywords = [
            "error",
            "failure",
            "critical",
            "warning",
            "vulnerability",
            "outdated",
            "deprecated",
            "unsupported",
            "security breach",
            "data loss",
            "downtime",
            "performance issue",
        ]

        content_lower = content.lower()
        for keyword in risk_keywords:
            if keyword in content_lower:
                risks.append(f"Document mentions '{keyword}' - may indicate risk")

        # File-specific risks
        if file_name.lower().endswith(".pdf") and len(content) < 100:
            risks.append("PDF extraction may be incomplete - low content extracted")

        return risks[:3]  # Limit to 3 risks

    def _generate_recommendations(self, content: str, file_name: str) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        # Content-based recommendations
        if "security" in content.lower():
            recommendations.append("Review security measures mentioned in document")

        if "api" in content.lower() or "system" in content.lower():
            recommendations.append("Consider technical implementation requirements")

        if len(content) > 5000:
            recommendations.append(
                "Document is large - consider breaking into sections"
            )

        # General recommendations
        recommendations.append("Store analysis results for future reference")
        recommendations.append("Consider sharing insights with relevant team members")

        return recommendations[:4]  # Limit to 4 recommendations

    def analyze_document(
        self, file_id: str, file_name: str, file_path: Path, mime_type: str
    ) -> DocumentAnalysis:
        """Analyze a document and return results."""
        print(f"🔍 Analyzing document: {file_name}")

        # Extract content
        content, extraction_confidence = self._extract_content(file_path, mime_type)

        if not content or extraction_confidence < 0.3:
            raise ValueError(f"Could not extract content from {file_name}")

        # AI Analysis
        ai_analysis = self._analyze_content_with_ai(content, file_name)

        # Create analysis result
        analysis = DocumentAnalysis(
            file_id=file_id,
            file_name=file_name,
            content_summary=ai_analysis["summary"],
            key_insights=ai_analysis["key_insights"],
            risk_factors=ai_analysis["risk_factors"],
            recommendations=ai_analysis["recommendations"],
            confidence_score=min(extraction_confidence, ai_analysis["confidence"]),
            analysis_time=datetime.now(),
            agent_used="DocumentAnalyzer v1.0",
        )

        # Save analysis
        self._save_analysis(analysis)

        return analysis

    def _save_analysis(self, analysis: DocumentAnalysis):
        """Save analysis results."""
        # Load existing data
        with open(self.analysis_results, "r") as f:
            data = json.load(f)

        # Add new analysis
        analysis_record = {
            "file_id": analysis.file_id,
            "file_name": analysis.file_name,
            "content_summary": analysis.content_summary,
            "key_insights": analysis.key_insights,
            "risk_factors": analysis.risk_factors,
            "recommendations": analysis.recommendations,
            "confidence_score": analysis.confidence_score,
            "analysis_time": analysis.analysis_time.isoformat(),
            "agent_used": analysis.agent_used,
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

    def get_all_analyses(self) -> List[Dict[str, Any]]:
        """Get all analysis results."""
        with open(self.analysis_results, "r") as f:
            data = json.load(f)
        return data["analyses"]

    def get_system_stats(self) -> Dict[str, Any]:
        """Get analysis system statistics."""
        with open(self.analysis_results, "r") as f:
            data = json.load(f)

        return {
            "total_analyzed": data["total_analyzed"],
            "last_analysis": data["last_analysis"],
            "supported_formats": data["supported_formats"],
            "average_confidence": self._calculate_average_confidence(data["analyses"]),
        }

    def _calculate_average_confidence(self, analyses: List[Dict[str, Any]]) -> float:
        """Calculate average confidence score."""
        if not analyses:
            return 0.0

        total_confidence = sum(a["confidence_score"] for a in analyses)
        return round(total_confidence / len(analyses), 2)


# Manager Assistant Workflow
class ManagerAssistant:
    """Manager Assistant for document analysis workflow."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.analyzer = DocumentAnalyzer(project_root)

    def process_uploaded_document(self, file_id: str) -> Dict[str, Any]:
        """Process a newly uploaded document."""
        # Get file info from upload system
        from file_upload_system import FileUploadSystem

        upload_system = FileUploadSystem(self.project_root)
        file_info = upload_system.get_file_info(file_id)

        if not file_info:
            raise ValueError(f"File {file_id} not found")

        # Analyze document
        analysis = self.analyzer.analyze_document(
            file_id,
            file_info["name"],
            Path(file_info["file_path"]),
            file_info["mime_type"],
        )

        # Generate manager summary
        manager_summary = self._generate_manager_summary(analysis)

        return {
            "file_info": file_info,
            "analysis": analysis,
            "manager_summary": manager_summary,
            "next_actions": self._suggest_next_actions(analysis),
        }

    def _generate_manager_summary(self, analysis: DocumentAnalysis) -> str:
        """Generate executive summary for manager."""
        summary = f"📊 Document Analysis Summary\n\n"
        summary += f"**File:** {analysis.file_name}\n"
        summary += f"**Confidence:** {analysis.confidence_score:.1%}\n"
        summary += (
            f"**Analyzed:** {analysis.analysis_time.strftime('%Y-%m-%d %H:%M')}\n\n"
        )

        summary += f"**Content Overview:**\n{analysis.content_summary}\n\n"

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

    def _suggest_next_actions(self, analysis: DocumentAnalysis) -> List[str]:
        """Suggest next actions for the manager."""
        actions = []

        if analysis.risk_factors:
            actions.append("🔍 Review risk factors and mitigation strategies")

        if "security" in analysis.content_summary.lower():
            actions.append("🔐 Consult security team for implementation")

        if (
            "api" in analysis.content_summary.lower()
            or "technical" in analysis.content_summary.lower()
        ):
            actions.append("👥 Forward to technical team for evaluation")

        actions.append("📋 Store analysis in project knowledge base")
        actions.append("🔄 Schedule follow-up review if needed")

        return actions
