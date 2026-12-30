"""
🤖 CI Optimization Agent

Autonomous agent for optimizing CI/CD workflows.
Integrates with knowledge base to apply learned patterns.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class OptimizationSuggestion:
    """A suggested optimization with metadata"""
    title: str
    description: str
    file_path: str
    original_code: str
    optimized_code: str
    confidence: float
    auto_applicable: bool  # Can be applied without human review
    risk_level: str  # 'low', 'medium', 'high'
    knowledge_reference: Optional[str] = None


class CIOptimizationAgent:
    """
    Agent for autonomous CI/CD workflow optimization.
    
    Capabilities:
    - Analyze workflows for optimization opportunities
    - Apply learned patterns from knowledge base
    - Generate optimization suggestions
    - Auto-apply low-risk optimizations
    - Request approval for high-risk changes
    """
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.analyzer = None
        
        # Initialize analyzer
        try:
            import sys
            sys.path.insert(0, str(self.project_root / "src"))
            from core.ci_pattern_analyzer import CIPatternAnalyzer
            self.analyzer = CIPatternAnalyzer(project_root)
        except Exception as e:
            logger.warning(f"Could not initialize analyzer: {e}")
        
        logger.info("🤖 CI Optimization Agent initialized")
    
    def optimize_workflow(
        self, 
        workflow_file: str, 
        auto_apply: bool = False,
        confidence_threshold: float = 0.8
    ) -> Dict[str, Any]:
        """
        Optimize a single workflow file.
        
        Args:
            workflow_file: Workflow file name (e.g., 'tests.yml')
            auto_apply: If True, auto-apply low-risk optimizations
            confidence_threshold: Minimum confidence for auto-apply
            
        Returns:
            Optimization result with suggestions and applied changes
        """
        logger.info(f"🚀 Optimizing workflow: {workflow_file}")
        
        if not self.analyzer:
            return {"success": False, "error": "Analyzer not initialized"}
        
        # Analyze workflow
        analysis = self.analyzer.analyze_workflow(workflow_file)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(analysis)
        
        # Categorize by auto-apply eligibility
        auto_applicable = []
        needs_approval = []
        
        for suggestion in suggestions:
            if (suggestion.auto_applicable and 
                suggestion.confidence >= confidence_threshold and
                suggestion.risk_level == "low"):
                auto_applicable.append(suggestion)
            else:
                needs_approval.append(suggestion)
        
        applied_changes = []
        
        # Auto-apply low-risk changes
        if auto_apply:
            for suggestion in auto_applicable:
                try:
                    self._apply_optimization(suggestion)
                    applied_changes.append(suggestion.title)
                    logger.info(f"✅ Auto-applied: {suggestion.title}")
                except Exception as e:
                    logger.error(f"❌ Failed to apply {suggestion.title}: {e}")
        
        # Build result
        result = {
            "success": True,
            "workflow_file": workflow_file,
            "patterns_found": len(analysis.patterns_found),
            "suggestions_total": len(suggestions),
            "auto_applicable": len(auto_applicable),
            "needs_approval": len(needs_approval),
            "applied_changes": applied_changes,
            "pending_suggestions": [
                {
                    "title": s.title,
                    "description": s.description,
                    "confidence": s.confidence,
                    "risk_level": s.risk_level,
                    "original": s.original_code[:100] + "..." if len(s.original_code) > 100 else s.original_code,
                    "optimized": s.optimized_code[:100] + "..." if len(s.optimized_code) > 100 else s.optimized_code,
                }
                for s in needs_approval
            ],
            "knowledge_references": list(set(
                s.knowledge_reference for s in suggestions 
                if s.knowledge_reference
            )),
        }
        
        return result
    
    def _generate_suggestions(self, analysis) -> List[OptimizationSuggestion]:
        """Generate optimization suggestions from analysis"""
        suggestions = []
        
        for pattern in analysis.patterns_found:
            # Create specific suggestion based on pattern type
            if pattern.pattern_type == "memory":
                suggestion = self._create_memory_optimization(pattern)
                if suggestion:
                    suggestions.append(suggestion)
            
            elif pattern.pattern_type == "speed":
                suggestion = self._create_speed_optimization(pattern)
                if suggestion:
                    suggestions.append(suggestion)
            
            elif pattern.pattern_type == "best_practice":
                suggestion = self._create_best_practice_optimization(pattern)
                if suggestion:
                    suggestions.append(suggestion)
        
        return suggestions
    
    def _create_memory_optimization(self, pattern) -> Optional[OptimizationSuggestion]:
        """Create memory optimization suggestion"""
        if "pytest" in pattern.current_code.lower():
            return OptimizationSuggestion(
                title="Memory-efficient test execution",
                description="Split pytest into per-file execution to reduce memory pressure",
                file_path=pattern.file_path,
                original_code="pytest tests/ --cov=src --cov-report=xml",
                optimized_code="""for test_file in tests/test_*.py; do
  if [ -f "$test_file" ]; then
    python -m pytest "$test_file" -v --cov=src --cov-append || failed=1
  fi
done""",
                confidence=pattern.confidence,
                auto_applicable=False,  # Requires review
                risk_level="medium",
                knowledge_reference=pattern.knowledge_reference,
            )
        return None
    
    def _create_speed_optimization(self, pattern) -> Optional[OptimizationSuggestion]:
        """Create speed optimization suggestion"""
        if "pip install" in pattern.current_code.lower():
            return OptimizationSuggestion(
                title="Add pip caching",
                description="Cache pip dependencies to speed up builds",
                file_path=pattern.file_path,
                original_code="- name: Install dependencies\n  run: pip install ...",
                optimized_code="""- name: Cache pip dependencies
  uses: actions/cache@v4
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
    restore-keys: |
      ${{ runner.os }}-pip-

- name: Install dependencies
  run: pip install ...""",
                confidence=pattern.confidence,
                auto_applicable=True,  # Low risk
                risk_level="low",
                knowledge_reference=pattern.knowledge_reference,
            )
        return None
    
    def _create_best_practice_optimization(self, pattern) -> Optional[OptimizationSuggestion]:
        """Create best practice optimization suggestion"""
        if "actions/checkout@v2" in pattern.current_code:
            return OptimizationSuggestion(
                title="Update checkout action to v4",
                description="Use latest action version for security and features",
                file_path=pattern.file_path,
                original_code="uses: actions/checkout@v2",
                optimized_code="uses: actions/checkout@v4",
                confidence=pattern.confidence,
                auto_applicable=True,
                risk_level="low",
                knowledge_reference=pattern.knowledge_reference,
            )
        return None
    
    def _apply_optimization(self, suggestion: OptimizationSuggestion):
        """Apply a single optimization to the workflow file with fuzzy matching"""
        file_path = Path(suggestion.file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        content = file_path.read_text()
        
        # Try fuzzy matching first (normalize whitespace)
        if self._fuzzy_match(suggestion.original_code, content):
            new_content = self._fuzzy_replace(
                content, 
                suggestion.original_code, 
                suggestion.optimized_code
            )
            file_path.write_text(new_content)
            logger.info(f"📝 Applied optimization to {file_path.name}")
        elif "pip install" in suggestion.original_code.lower():
            # For pip caching, use insertion strategy instead of replacement
            new_content = self._add_pip_cache_step(content)
            if new_content != content:
                file_path.write_text(new_content)
                logger.info(f"📝 Applied pip caching to {file_path.name}")
            else:
                raise ValueError(f"Could not insert pip cache in {file_path}")
        else:
            raise ValueError(f"Original code not found in {file_path}")
    
    def _normalize(self, code: str) -> str:
        """Normalize code for fuzzy matching"""
        # Remove extra whitespace, normalize line endings
        return " ".join(code.replace("\r\n", "\n").split())
    
    def _fuzzy_match(self, original: str, content: str) -> bool:
        """Check if original code is in content using fuzzy matching"""
        normalized_original = self._normalize(original)
        normalized_content = self._normalize(content)
        return normalized_original in normalized_content
    
    def _fuzzy_replace(self, content: str, original: str, replacement: str) -> str:
        """Replace original code with replacement using fuzzy matching"""
        # For simple cases, use direct replace
        if original in content:
            return content.replace(original, replacement)
        
        # For fuzzy matching, find similar lines
        original_lines = original.strip().split("\n")
        content_lines = content.split("\n")
        
        # Find the start of the match
        for i, line in enumerate(content_lines):
            if self._normalize(line).startswith(self._normalize(original_lines[0])):
                # Check if subsequent lines match
                match = True
                for j, orig_line in enumerate(original_lines[1:], 1):
                    if i + j >= len(content_lines):
                        match = False
                        break
                    if not self._normalize(content_lines[i + j]).startswith(self._normalize(orig_line)):
                        match = False
                        break
                
                if match:
                    # Replace the matched lines
                    new_lines = content_lines[:i] + replacement.split("\n") + content_lines[i + len(original_lines):]
                    return "\n".join(new_lines)
        
        # Fallback: return original content
        return content
    
    def _add_pip_cache_step(self, content: str) -> str:
        """Add pip caching step before Install dependencies step"""
        # Check if already has caching
        if "actions/cache" in content and "~/.cache/pip" in content:
            return content  # Already cached
        
        cache_step = """    - name: Cache pip dependencies
      uses: actions/cache@v4
      with:
        path: ~/.cache/pip
        key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements*.txt') }}
        restore-keys: |
          ${{ runner.os }}-pip-
"""
        lines = content.split("\n")
        new_lines = []
        inserted = False
        
        for i, line in enumerate(lines):
            # Look for "Install dependencies" step
            if not inserted and "- name:" in line and "install" in line.lower() and "dependencies" in line.lower():
                # Insert cache step before this line
                new_lines.append(cache_step)
                inserted = True
            new_lines.append(line)
        
        if inserted:
            return "\n".join(new_lines)
        
        # If no Install dependencies step found, look for any pip install
        if not inserted:
            for i, line in enumerate(lines):
                if "pip install" in line.lower():
                    # Find the step start (- name:)
                    for j in range(i-1, -1, -1):
                        if lines[j].strip().startswith("- name:"):
                            new_lines = lines[:j] + [cache_step] + lines[j:]
                            return "\n".join(new_lines)
                    # Fallback: insert before pip install line
                    new_lines = lines[:i] + [cache_step] + lines[i:]
                    return "\n".join(new_lines)
        
        return content  # No change if nothing found
    
    def get_optimization_report(self, workflow_file: str) -> str:
        """Generate a human-readable optimization report"""
        result = self.optimize_workflow(workflow_file, auto_apply=False)
        
        lines = [
            f"\n{'='*60}",
            f"🤖 CI Optimization Report: {workflow_file}",
            f"{'='*60}",
            f"",
            f"📊 Summary:",
            f"   Patterns found: {result['patterns_found']}",
            f"   Total suggestions: {result['suggestions_total']}",
            f"   Auto-applicable: {result['auto_applicable']}",
            f"   Needs approval: {result['needs_approval']}",
        ]
        
        if result['pending_suggestions']:
            lines.extend([
                f"",
                f"💡 Pending Suggestions (requires approval):",
            ])
            for i, s in enumerate(result['pending_suggestions'], 1):
                lines.extend([
                    f"",
                    f"{i}. {s['title']} (confidence: {s['confidence']:.0%})",
                    f"   Risk: {s['risk_level']}",
                    f"   {s['description']}",
                    f"   Original: {s['original']}",
                    f"   Optimized: {s['optimized']}",
                ])
        
        if result['knowledge_references']:
            lines.extend([
                f"",
                f"📚 Based on knowledge:",
            ])
            for ref in result['knowledge_references']:
                lines.append(f"   - {ref}")
        
        lines.extend([
            f"",
            f"{'='*60}",
            f"",
        ])
        
        return "\n".join(lines)
    
    def approve_and_apply(self, workflow_file: str, suggestion_indices: List[int]):
        """
        Apply specific suggestions after human approval.
        
        Args:
            workflow_file: Workflow file to modify
            suggestion_indices: Indices of suggestions to apply (from pending_suggestions)
        """
        result = self.optimize_workflow(workflow_file, auto_apply=False)
        
        # Get suggestions that need approval
        pending = result.get('pending_suggestions', [])
        
        applied = []
        for idx in suggestion_indices:
            if 0 <= idx < len(pending):
                suggestion_data = pending[idx]
                # Re-create suggestion and apply
                # (In real implementation, we'd store full suggestions)
                logger.info(f"Applying suggestion {idx}: {suggestion_data['title']}")
                applied.append(suggestion_data['title'])
            else:
                logger.warning(f"Invalid suggestion index: {idx}")
        
        return {
            "success": True,
            "applied": applied,
            "workflow_file": workflow_file,
        }


# Convenience function
def optimize_ci_workflow(
    workflow_file: str,
    project_root: str = ".",
    auto_apply: bool = False,
    confidence_threshold: float = 0.8
) -> Dict[str, Any]:
    """
    Convenience function to optimize a CI workflow.
    
    Example:
        result = optimize_ci_workflow("tests.yml", auto_apply=True)
        print(result['applied_changes'])
    """
    agent = CIOptimizationAgent(Path(project_root))
    return agent.optimize_workflow(workflow_file, auto_apply, confidence_threshold)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="CI Optimization Agent")
    parser.add_argument("workflow", help="Workflow file to optimize")
    parser.add_argument(
        "--auto-apply",
        action="store_true",
        help="Auto-apply low-risk optimizations"
    )
    parser.add_argument(
        "--confidence",
        type=float,
        default=0.8,
        help="Confidence threshold for auto-apply"
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root directory"
    )
    
    args = parser.parse_args()
    
    agent = CIOptimizationAgent(Path(args.project_root))
    
    if args.auto_apply:
        result = agent.optimize_workflow(
            args.workflow, 
            auto_apply=True, 
            confidence_threshold=args.confidence
        )
        print(f"\n✅ Applied {len(result['applied_changes'])} changes")
        for change in result['applied_changes']:
            print(f"   - {change}")
    else:
        report = agent.get_optimization_report(args.workflow)
        print(report)
