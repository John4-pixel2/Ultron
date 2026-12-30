"""
🔧 CI Pattern Analyzer

Analyzes GitHub Actions workflows for optimization opportunities.
Detects anti-patterns and suggests improvements based on knowledge base.
"""

import re
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class CIPattern:
    """Represents a CI anti-pattern or optimization opportunity"""
    pattern_type: str  # 'memory', 'speed', 'security', 'best_practice'
    severity: str  # 'high', 'medium', 'low'
    description: str
    file_path: str
    line_number: int
    current_code: str
    suggested_fix: str
    confidence: float  # 0.0 - 1.0
    knowledge_reference: Optional[str] = None  # Link to knowledge base entry


@dataclass
class CIAnalysisResult:
    """Complete analysis result for a workflow file"""
    file_path: str
    patterns_found: List[CIPattern]
    optimizations_applied: List[str]
    recommendations: List[str]
    knowledge_used: List[str]


class CIPatternAnalyzer:
    """
    Analyzes GitHub Actions workflows for CI/CD optimizations.
    
    Capabilities:
    - Detect memory-heavy test patterns
    - Identify redundant dependency installations
    - Suggest caching strategies
    - Apply learned patterns from knowledge base
    """
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.workflows_dir = self.project_root / ".github" / "workflows"
        
        # Known anti-patterns and their fixes
        self.patterns = {
            "memory_heavy_test": {
                "regex": r"pytest\s+tests/\s+--cov",
                "type": "memory",
                "severity": "high",
                "description": "Running all tests at once can exhaust CI memory (7GB limit)",
                "suggestion": "Use Go-loop pattern: for test_file in tests/*.py; do pytest $test_file; done",
                "confidence": 0.9,
            },
            "no_pip_cache": {
                "regex": r"pip\s+install\s+(?!.*--cache-dir)",
                "type": "speed",
                "severity": "medium",
                "description": "No pip caching configured - slow builds",
                "suggestion": "Add actions/cache step for ~/.cache/pip",
                "confidence": 0.85,
            },
            "outdated_actions": {
                "regex": r"uses:\s+actions/(checkout|setup-python|cache)@v[12]",
                "type": "best_practice",
                "severity": "low",
                "description": "Using older action versions",
                "suggestion": "Update to v4/v5 for latest features and security",
                "confidence": 0.7,
            },
            "heavy_ai_deps": {
                "regex": r"pip\s+install.*(torch|airllm|transformers|accelerate)",
                "type": "memory",
                "severity": "high",
                "description": "AI/ML packages are heavy (~4GB total)",
                "suggestion": "Install only core deps for unit tests, skip AI packages",
                "confidence": 0.95,
            },
            "no_fail_fast": {
                "regex": r"strategy:\s*\n\s+matrix:",
                "type": "speed",
                "severity": "medium", 
                "description": "No fail-fast: false - all matrix jobs cancel on first failure",
                "suggestion": "Add fail-fast: false to continue other matrix jobs",
                "confidence": 0.8,
            },
        }
        
        logger.info("🔧 CI Pattern Analyzer initialized")
    
    def analyze_workflow(self, workflow_file: str) -> CIAnalysisResult:
        """
        Analyze a single workflow file for optimization opportunities.
        
        Args:
            workflow_file: Path to .yml workflow file (relative to .github/workflows)
            
        Returns:
            CIAnalysisResult with all findings
        """
        workflow_path = self.workflows_dir / workflow_file
        
        if not workflow_path.exists():
            raise FileNotFoundError(f"Workflow file not found: {workflow_path}")
        
        logger.info(f"🔍 Analyzing workflow: {workflow_file}")
        
        # Read workflow content
        content = workflow_path.read_text()
        lines = content.split('\n')
        
        patterns_found = []
        knowledge_used = []
        
        # Check each pattern
        for pattern_name, pattern_config in self.patterns.items():
            matches = list(re.finditer(pattern_config["regex"], content, re.MULTILINE))
            
            for match in matches:
                # Find line number
                line_num = content[:match.start()].count('\n') + 1
                current_code = lines[line_num - 1].strip() if line_num <= len(lines) else ""
                
                pattern = CIPattern(
                    pattern_type=pattern_config["type"],
                    severity=pattern_config["severity"],
                    description=pattern_config["description"],
                    file_path=str(workflow_path),
                    line_number=line_num,
                    current_code=current_code,
                    suggested_fix=pattern_config["suggestion"],
                    confidence=pattern_config["confidence"],
                    knowledge_reference=None,
                )
                patterns_found.append(pattern)
                
                logger.info(f"   🚨 Found {pattern_name} at line {line_num}")
        
        # Try to load knowledge base for additional context
        try:
            knowledge = self._load_relevant_knowledge()
            if knowledge:
                knowledge_used.extend([k.get("id", "unknown") for k in knowledge])
                # Enhance patterns with knowledge
                patterns_found = self._enhance_with_knowledge(patterns_found, knowledge)
        except Exception as e:
            logger.warning(f"Could not load knowledge base: {e}")
        
        result = CIAnalysisResult(
            file_path=str(workflow_path),
            patterns_found=patterns_found,
            optimizations_applied=[],
            recommendations=self._generate_recommendations(patterns_found),
            knowledge_used=knowledge_used,
        )
        
        logger.info(f"✅ Analysis complete: {len(patterns_found)} patterns found")
        return result
    
    def analyze_all_workflows(self) -> List[CIAnalysisResult]:
        """Analyze all workflow files in .github/workflows/"""
        results = []
        
        if not self.workflows_dir.exists():
            logger.warning("No .github/workflows directory found")
            return results
        
        for workflow_file in self.workflows_dir.glob("*.yml"):
            try:
                result = self.analyze_workflow(workflow_file.name)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to analyze {workflow_file}: {e}")
        
        return results
    
    def _load_relevant_knowledge(self) -> List[Dict]:
        """Load CI-related knowledge from knowledge base"""
        try:
            import sys
            sys.path.insert(0, str(self.project_root / "src"))
            from core.knowledge.centralized_manager import knowledge_manager
            
            # Search for CI-related knowledge
            results = knowledge_manager.search("ci", category="ci", limit=10)
            
            return [asdict(r) if hasattr(r, '__dataclass_fields__') else r for r in results]
        except Exception as e:
            logger.debug(f"Knowledge base not available: {e}")
            return []
    
    def _enhance_with_knowledge(
        self, patterns: List[CIPattern], knowledge: List[Dict]
    ) -> List[CIPattern]:
        """Enhance detected patterns with knowledge base context"""
        enhanced = []
        
        for pattern in patterns:
            # Find relevant knowledge
            for k in knowledge:
                content = str(k.get("content", {}))
                if pattern.pattern_type in content.lower():
                    pattern.knowledge_reference = k.get("id")
                    # Boost confidence if knowledge supports it
                    if k.get("confidence", 0) > 0.8:
                        pattern.confidence = min(1.0, pattern.confidence + 0.1)
            enhanced.append(pattern)
        
        return enhanced
    
    def _generate_recommendations(self, patterns: List[CIPattern]) -> List[str]:
        """Generate actionable recommendations from patterns"""
        recommendations = []
        
        # Group by type
        by_type = {}
        for p in patterns:
            by_type.setdefault(p.pattern_type, []).append(p)
        
        if "memory" in by_type:
            recommendations.append(
                "💡 Memory optimization: Consider splitting tests into smaller batches"
            )
        
        if "speed" in by_type:
            recommendations.append(
                "💡 Speed optimization: Add caching for dependencies"
            )
        
        if "best_practice" in by_type:
            recommendations.append(
                "💡 Best practice: Update action versions for security"
            )
        
        return recommendations
    
    def print_report(self, result: CIAnalysisResult):
        """Print a human-readable analysis report"""
        print(f"\n{'='*60}")
        print(f"📊 CI Analysis Report: {Path(result.file_path).name}")
        print(f"{'='*60}")
        
        if not result.patterns_found:
            print("✅ No issues found - workflow looks good!")
            return
        
        print(f"\n🚨 Patterns Found: {len(result.patterns_found)}")
        print("-" * 60)
        
        for i, pattern in enumerate(result.patterns_found, 1):
            severity_emoji = {
                "high": "🔴",
                "medium": "🟡", 
                "low": "🟢"
            }.get(pattern.severity, "⚪")
            
            print(f"\n{i}. {severity_emoji} {pattern.pattern_type.upper()} - {pattern.severity}")
            print(f"   📍 Line {pattern.line_number}: {pattern.current_code[:50]}...")
            print(f"   📝 {pattern.description}")
            print(f"   💡 {pattern.suggested_fix}")
            print(f"   🎯 Confidence: {pattern.confidence:.0%}")
            if pattern.knowledge_reference:
                print(f"   📚 Knowledge: {pattern.knowledge_reference}")
        
        if result.recommendations:
            print(f"\n💡 Recommendations:")
            for rec in result.recommendations:
                print(f"   {rec}")
        
        if result.knowledge_used:
            print(f"\n📚 Knowledge References: {', '.join(result.knowledge_used)}")
        
        print(f"\n{'='*60}\n")


# CLI Interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="CI Pattern Analyzer")
    parser.add_argument(
        "--workflow", 
        help="Specific workflow file to analyze (default: all)"
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root directory (default: current)"
    )
    
    args = parser.parse_args()
    
    analyzer = CIPatternAnalyzer(Path(args.project_root))
    
    if args.workflow:
        result = analyzer.analyze_workflow(args.workflow)
        analyzer.print_report(result)
    else:
        results = analyzer.analyze_all_workflows()
        for result in results:
            analyzer.print_report(result)
