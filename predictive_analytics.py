#!/usr/bin/env python3
"""
Predictive Analytics for Bug Prevention
Learns from historical QA data to predict future issues and optimize testing.

Features:
- Pattern recognition from historical data
- Risk-based testing prioritization
- Proactive issue prevention
- Continuous learning and improvement
"""

import asyncio
import json
import os
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Try to import advanced ML libraries, fallback to simple statistics
try:
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics import accuracy_score, classification_report
    from sklearn.model_selection import train_test_split

    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

# Import our core systems
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from runtime.windsurf_core import MemoryScope, WindsurfCore


@dataclass
class IssuePattern:
    """Represents a recurring issue pattern."""

    pattern_type: str
    description: str
    frequency: int
    severity: str
    files_affected: List[str]
    fix_suggestions: List[str]
    confidence: float = 0.0


@dataclass
class RiskAssessment:
    """Risk assessment for a file or component."""

    file_path: str
    risk_score: float
    risk_factors: List[str]
    predicted_issues: List[str]
    recommended_actions: List[str]
    confidence: float = 0.0


@dataclass
class PredictionResult:
    """Result of predictive analysis."""

    predictions: List[Dict[str, Any]]
    risk_assessments: List[RiskAssessment]
    patterns_found: List[IssuePattern]
    recommendations: List[str]
    confidence_score: float
    timestamp: datetime = field(default_factory=datetime.now)


class PredictiveAnalytics:
    """
    Predictive analytics system for bug prevention.

    Learns from historical QA data to predict future issues,
    prioritize testing efforts, and provide proactive recommendations.
    """

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.windsurf_core = WindsurfCore(str(project_path))

        # Data storage
        self.historical_data_path = self.project_path / ".predictive_data.json"
        self.patterns_path = self.project_path / ".issue_patterns.json"
        self.models_path = self.project_path / ".prediction_models.json"

        # Initialize ML components
        self.vectorizer = TfidfVectorizer(max_features=1000) if ML_AVAILABLE else None
        self.classifier = (
            RandomForestClassifier(n_estimators=100) if ML_AVAILABLE else None
        )

        # Load historical data
        self.historical_data = self._load_historical_data()
        self.patterns = self._load_patterns()

        # Risk factors and weights
        self.risk_factors = {
            "file_size": 0.2,
            "complexity": 0.3,
            "change_frequency": 0.25,
            "issue_history": 0.15,
            "dependencies": 0.1,
        }

        print("🔮 Predictive Analytics initialized")
        print(f"   Historical records: {len(self.historical_data)}")
        print(f"   Known patterns: {len(self.patterns)}")
        print(f"   ML Available: {ML_AVAILABLE}")

    def _load_historical_data(self) -> List[Dict[str, Any]]:
        """Load historical QA and testing data."""
        if self.historical_data_path.exists():
            try:
                with open(self.historical_data_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading historical data: {e}")

        # Initialize with empty structure
        return []

    def _load_patterns(self) -> List[Dict[str, Any]]:
        """Load known issue patterns."""
        if self.patterns_path.exists():
            try:
                with open(self.patterns_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading patterns: {e}")

        # Initialize with common patterns
        return [
            {
                "pattern_type": "missing_error_handling",
                "description": "Functions without proper error handling",
                "regex": r"def\s+\w+\s*\([^)]*\):\s*[^#]*?return|[^#]*?print",
                "severity": "medium",
                "fix_suggestions": [
                    "Add try-except blocks",
                    "Use proper error handling",
                ],
            },
            {
                "pattern_type": "hardcoded_paths",
                "description": "Hardcoded file paths or URLs",
                "regex": r'["\']\/Users\/|["\']C:\\\\|http://localhost',
                "severity": "high",
                "fix_suggestions": [
                    "Use configuration files",
                    "Use environment variables",
                ],
            },
            {
                "pattern_type": "debug_statements",
                "description": "Debug print statements in production code",
                "regex": r"print\s*\(",
                "severity": "low",
                "fix_suggestions": ["Use logging framework", "Remove debug statements"],
            },
        ]

    def _save_historical_data(self):
        """Save historical data."""
        with open(self.historical_data_path, "w") as f:
            json.dump(self.historical_data, f, indent=2, default=str)

    def _save_patterns(self):
        """Save issue patterns."""
        with open(self.patterns_path, "w") as f:
            json.dump(self.patterns, f, indent=2)

    async def record_qa_results(self, qa_results: Dict[str, Any]):
        """
        Record QA results for learning.

        Args:
            qa_results: Results from autonomous QA system
        """
        record = {
            "timestamp": datetime.now().isoformat(),
            "total_issues": qa_results.get("summary", {}).get("total_issues", 0),
            "ux_issues": qa_results.get("summary", {}).get("ux_issues_count", 0),
            "environment_issues": qa_results.get("summary", {}).get(
                "environment_issues_count", 0
            ),
            "functional_issues": qa_results.get("summary", {}).get(
                "functional_issues_count", 0
            ),
            "files_tested": qa_results.get("files_tested", []),
            "issues_by_file": qa_results.get("issues_by_file", {}),
            "patterns_detected": qa_results.get("patterns_detected", []),
        }

        self.historical_data.append(record)
        self._save_historical_data()

        # Update patterns
        await self._update_patterns_from_results(qa_results)

        print(f"📊 Recorded QA results: {record['total_issues']} issues")

    async def _update_patterns_from_results(self, qa_results: Dict[str, Any]):
        """Update issue patterns from new results."""
        issues_by_file = qa_results.get("issues_by_file", {})

        for file_path, file_issues in issues_by_file.items():
            for issue in file_issues:
                # Check if issue matches known patterns
                pattern_matches = self._match_issue_to_patterns(issue)

                for pattern_match in pattern_matches:
                    # Update pattern frequency
                    pattern_type = pattern_match["pattern_type"]

                    # Find and update pattern
                    for pattern in self.patterns:
                        if pattern["pattern_type"] == pattern_type:
                            pattern["frequency"] = pattern.get("frequency", 0) + 1
                            if file_path not in pattern.get("files_affected", []):
                                pattern.setdefault("files_affected", []).append(
                                    file_path
                                )
                            break

        self._save_patterns()

    def _match_issue_to_patterns(self, issue: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Match an issue to known patterns."""
        matches = []
        issue_desc = issue.get("description", "").lower()

        for pattern in self.patterns:
            regex = pattern.get("regex")
            if regex and re.search(regex, issue_desc, re.IGNORECASE):
                matches.append(pattern)

        return matches

    async def analyze_file_risk(self, file_path: str) -> RiskAssessment:
        """
        Analyze risk for a specific file.

        Args:
            file_path: Path to file to analyze

        Returns:
            Risk assessment with score and recommendations
        """
        full_path = self.project_path / file_path

        if not full_path.exists():
            return RiskAssessment(
                file_path=file_path,
                risk_score=0.0,
                risk_factors=["File not found"],
                predicted_issues=[],
                recommended_actions=["Check file path"],
                confidence=0.0,
            )

        # Calculate risk factors
        risk_factors = []
        risk_score = 0.0

        try:
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()

            # File size risk
            file_size = len(content)
            if file_size > 10000:  # Large file
                risk_score += self.risk_factors["file_size"]
                risk_factors.append("Large file size")

            # Complexity risk (simplified)
            complexity = self._calculate_complexity(content)
            if complexity > 50:  # High complexity
                risk_score += self.risk_factors["complexity"]
                risk_factors.append("High complexity")

            # Change frequency risk (from historical data)
            change_freq = self._get_change_frequency(file_path)
            if change_freq > 5:  # Frequently changed
                risk_score += self.risk_factors["change_frequency"]
                risk_factors.append("High change frequency")

            # Issue history risk
            issue_history = self._get_issue_history(file_path)
            if issue_history > 3:  # Many past issues
                risk_score += self.risk_factors["issue_history"]
                risk_factors.append("History of issues")

            # Pattern matching risk
            pattern_matches = self._match_content_to_patterns(content)
            if pattern_matches:
                risk_score += self.risk_factors["dependencies"] * len(pattern_matches)
                risk_factors.extend(
                    [f"Pattern: {match['pattern_type']}" for match in pattern_matches]
                )

            # Predict specific issues
            predicted_issues = [match["description"] for match in pattern_matches]

            # Generate recommendations
            recommended_actions = self._generate_risk_recommendations(
                risk_factors, pattern_matches, file_path
            )

            # Calculate confidence
            confidence = min(
                1.0, (len(risk_factors) * 0.2) + (len(pattern_matches) * 0.3)
            )

        except Exception as e:
            return RiskAssessment(
                file_path=file_path,
                risk_score=0.0,
                risk_factors=[f"Analysis error: {e}"],
                predicted_issues=[],
                recommended_actions=["Fix file reading issues"],
                confidence=0.0,
            )

        return RiskAssessment(
            file_path=file_path,
            risk_score=risk_score,
            risk_factors=risk_factors,
            predicted_issues=predicted_issues,
            recommended_actions=recommended_actions,
            confidence=confidence,
        )

    def _calculate_complexity(self, content: str) -> int:
        """Calculate complexity score for content."""
        # Simple complexity metrics
        lines = content.split("\n")
        complexity = 0

        for line in lines:
            line = line.strip()
            if line.startswith("def ") or line.startswith("class "):
                complexity += 5
            elif (
                line.startswith("if ")
                or line.startswith("for ")
                or line.startswith("while ")
            ):
                complexity += 3
            elif line.startswith("try:") or line.startswith("except"):
                complexity += 2
            elif "import " in line or "from " in line:
                complexity += 1

        return complexity

    def _get_change_frequency(self, file_path: str) -> int:
        """Get change frequency from historical data."""
        count = 0
        for record in self.historical_data:
            if file_path in record.get("files_tested", []):
                count += 1
        return count

    def _get_issue_history(self, file_path: str) -> int:
        """Get issue count from historical data."""
        count = 0
        for record in self.historical_data:
            file_issues = record.get("issues_by_file", {})
            if file_path in file_issues:
                count += len(file_issues[file_path])
        return count

    def _match_content_to_patterns(self, content: str) -> List[Dict[str, Any]]:
        """Match content to known patterns."""
        matches = []

        for pattern in self.patterns:
            regex = pattern.get("regex")
            if regex and re.search(regex, content, re.IGNORECASE):
                matches.append(pattern)

        return matches

    def _generate_risk_recommendations(
        self,
        risk_factors: List[str],
        pattern_matches: List[Dict[str, Any]],
        file_path: str,
    ) -> List[str]:
        """Generate recommendations based on risk factors."""
        recommendations = []

        # Based on risk factors
        if "Large file size" in risk_factors:
            recommendations.append("Consider splitting large file into smaller modules")

        if "High complexity" in risk_factors:
            recommendations.append(
                "Refactor complex functions for better maintainability"
            )

        if "High change frequency" in risk_factors:
            recommendations.append(
                "Add comprehensive tests for frequently changed code"
            )

        if "History of issues" in risk_factors:
            recommendations.append("Review and refactor problematic areas")

        # Based on pattern matches
        for pattern in pattern_matches:
            recommendations.extend(pattern.get("fix_suggestions", []))

        # General recommendations
        if len(risk_factors) > 3:
            recommendations.append("Consider code review for this file")

        return recommendations

    async def predict_issues_for_changes(
        self, changed_files: List[str]
    ) -> PredictionResult:
        """
        Predict issues for a set of changed files.

        Args:
            changed_files: List of changed file paths

        Returns:
            Comprehensive prediction result
        """
        print(f"🔮 Predicting issues for {len(changed_files)} changed files")

        # Analyze each file
        risk_assessments = []
        for file_path in changed_files:
            risk = await self.analyze_file_risk(file_path)
            risk_assessments.append(risk)

        # Find patterns in changes
        patterns_found = []
        for risk in risk_assessments:
            for factor in risk.risk_factors:
                if factor.startswith("Pattern:"):
                    pattern_type = factor.replace("Pattern: ", "")
                    # Find corresponding pattern
                    for pattern in self.patterns:
                        if pattern["pattern_type"] == pattern_type:
                            patterns_found.append(
                                IssuePattern(
                                    pattern_type=pattern["pattern_type"],
                                    description=pattern["description"],
                                    frequency=pattern.get("frequency", 1),
                                    severity=pattern["severity"],
                                    files_affected=[risk.file_path],
                                    fix_suggestions=pattern["fix_suggestions"],
                                )
                            )
                            break

        # Generate predictions
        predictions = []
        for risk in risk_assessments:
            if risk.risk_score > 0.5:  # High risk threshold
                predictions.append(
                    {
                        "file": risk.file_path,
                        "risk_score": risk.risk_score,
                        "predicted_issues": risk.predicted_issues,
                        "confidence": risk.confidence,
                    }
                )

        # Generate overall recommendations
        recommendations = self._generate_overall_recommendations(
            risk_assessments, patterns_found
        )

        # Calculate overall confidence
        avg_confidence = (
            statistics.mean([r.confidence for r in risk_assessments])
            if risk_assessments
            else 0.0
        )

        return PredictionResult(
            predictions=predictions,
            risk_assessments=risk_assessments,
            patterns_found=patterns_found,
            recommendations=recommendations,
            confidence_score=avg_confidence,
        )

    def _generate_overall_recommendations(
        self, risk_assessments: List[RiskAssessment], patterns_found: List[IssuePattern]
    ) -> List[str]:
        """Generate overall recommendations from analysis."""
        recommendations = []

        # High-risk files
        high_risk_files = [r for r in risk_assessments if r.risk_score > 0.7]
        if high_risk_files:
            recommendations.append(
                f"🚨 Focus testing on {len(high_risk_files)} high-risk files"
            )

        # Common patterns
        pattern_counts = Counter([p.pattern_type for p in patterns_found])
        if pattern_counts:
            most_common = pattern_counts.most_common(1)[0]
            recommendations.append(
                f"🔍 Address most common pattern: {most_common[0]} (found {most_common[1]} times)"
            )

        # Risk factors
        all_risk_factors = []
        for risk in risk_assessments:
            all_risk_factors.extend(risk.risk_factors)

        factor_counts = Counter(all_risk_factors)
        if factor_counts:
            most_common_factor = factor_counts.most_common(1)[0]
            recommendations.append(
                f"⚠️  Address common risk factor: {most_common_factor[0]}"
            )

        # Testing recommendations
        total_predicted_issues = sum(len(r.predicted_issues) for r in risk_assessments)
        if total_predicted_issues > 5:
            recommendations.append("🧪 Run comprehensive tests before deployment")

        return recommendations

    async def train_prediction_model(self):
        """Train ML model on historical data."""
        if not ML_AVAILABLE or len(self.historical_data) < 10:
            print("⚠️  Insufficient data or ML libraries not available for training")
            return

        print("🧠 Training prediction model...")

        # Prepare training data
        X = []  # Features
        y = []  # Labels (issue count)

        for record in self.historical_data:
            # Extract features from record
            features = [
                len(record.get("files_tested", [])),  # Number of files
                record.get("total_issues", 0),  # Total issues
                record.get("ux_issues", 0),  # UX issues
                record.get("environment_issues", 0),  # Environment issues
                record.get("functional_issues", 0),  # Functional issues
            ]

            X.append(features)
            y.append(
                1 if record.get("total_issues", 0) > 5 else 0
            )  # Binary classification

        if len(X) < 5:
            print("⚠️  Insufficient training data")
            return

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Train model
        self.classifier.fit(X_train, y_train)

        # Evaluate
        y_pred = self.classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"✅ Model trained with accuracy: {accuracy:.2f}")

        # Save model state
        model_state = {
            "trained": True,
            "accuracy": accuracy,
            "training_data_size": len(X),
            "timestamp": datetime.now().isoformat(),
        }

        with open(self.models_path, "w") as f:
            json.dump(model_state, f, indent=2)

    def get_predictive_insights(self) -> Dict[str, Any]:
        """Get comprehensive predictive insights."""
        return {
            "historical_records": len(self.historical_data),
            "known_patterns": len(self.patterns),
            "model_trained": self.models_path.exists(),
            "risk_factors_configured": len(self.risk_factors),
            "recent_trends": self._analyze_recent_trends(),
            "high_risk_patterns": self._get_high_risk_patterns(),
            "recommendations": self._get_system_recommendations(),
        }

    def _analyze_recent_trends(self) -> Dict[str, Any]:
        """Analyze recent trends in issues."""
        if len(self.historical_data) < 5:
            return {"message": "Insufficient data for trend analysis"}

        recent = self.historical_data[-10:]  # Last 10 records
        older = self.historical_data[-20:-10] if len(self.historical_data) >= 20 else []

        recent_avg = statistics.mean([r.get("total_issues", 0) for r in recent])
        older_avg = (
            statistics.mean([r.get("total_issues", 0) for r in older])
            if older
            else recent_avg
        )

        trend = (
            "increasing"
            if recent_avg > older_avg
            else "decreasing" if recent_avg < older_avg else "stable"
        )

        return {
            "trend": trend,
            "recent_average": recent_avg,
            "older_average": older_avg,
            "change_percentage": (
                ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
            ),
        }

    def _get_high_risk_patterns(self) -> List[Dict[str, Any]]:
        """Get patterns with highest risk."""
        high_risk = []

        for pattern in self.patterns:
            if pattern.get("severity") == "high" or pattern.get("frequency", 0) > 5:
                high_risk.append(pattern)

        return sorted(high_risk, key=lambda x: x.get("frequency", 0), reverse=True)

    def _get_system_recommendations(self) -> List[str]:
        """Get system-level recommendations."""
        recommendations = []

        if len(self.historical_data) < 10:
            recommendations.append(
                "📊 Collect more historical data for better predictions"
            )

        if not self.models_path.exists():
            recommendations.append("🧠 Train prediction model with historical data")

        high_risk_patterns = self._get_high_risk_patterns()
        if len(high_risk_patterns) > 3:
            recommendations.append("🔍 Focus on addressing high-risk patterns")

        return recommendations


# Usage example
if __name__ == "__main__":

    async def demo():
        # Initialize predictive analytics
        predictor = PredictiveAnalytics(
            "/Users/johanneschreiber/PycharmProjects/PythonProject10"
        )

        print("🔮 Predictive Analytics Demo")
        print("=" * 40)

        # Show insights
        insights = predictor.get_predictive_insights()
        print(f"📊 System Insights:")
        for key, value in insights.items():
            print(f"   {key}: {value}")

        # Predict issues for changed files
        changed_files = [
            "autonomous_qa_system.py",
            "user_psychology_simulator.py",
            "runtime/windsurf_core.py",
        ]

        prediction = await predictor.predict_issues_for_changes(changed_files)
        print(f"\n🎯 Predictions for {len(changed_files)} files:")
        print(f"   Files analyzed: {len(prediction.risk_assessments)}")
        print(f"   High-risk predictions: {len(prediction.predictions)}")
        print(f"   Patterns found: {len(prediction.patterns_found)}")
        print(f"   Overall confidence: {prediction.confidence_score:.2f}")

        # Show top risk assessments
        top_risks = sorted(
            prediction.risk_assessments, key=lambda x: x.risk_score, reverse=True
        )[:3]
        print(f"\n🚨 Top Risk Assessments:")
        for risk in top_risks:
            print(f"   {risk.file_path}: {risk.risk_score:.2f}")
            print(f"      Factors: {', '.join(risk.risk_factors[:3])}")

        # Show recommendations
        print(f"\n💡 Recommendations:")
        for rec in prediction.recommendations:
            print(f"   {rec}")

        # Train model if enough data
        if len(predictor.historical_data) >= 10:
            await predictor.train_prediction_model()

    asyncio.run(demo())
