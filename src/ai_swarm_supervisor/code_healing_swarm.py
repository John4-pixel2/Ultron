"""
Code Healing Swarm - Multi-Agent System for Automated Code Repair

This system orchestrates multiple specialized agents to handle different types
of code issues efficiently, learning from each intervention to improve future fixes.
"""
import asyncio
import json
import logging
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from ..learning.fix_repository import FixRepository
from ..learning.pattern_analyzer import PatternAnalyzer
from .base_agent import BaseAgent
from .specialized_agents import (
    DocstringAgent,
    EncodingAgent,
    ImportAgent,
    IndentationAgent,
    StructuralAgent,
)


class ErrorType(Enum):
    """Classification of code errors for agent routing"""
    INDENTATION = 'indentation'
    ENCODING = 'encoding'
    STRUCTURAL = 'structural'
    IMPORT = 'import'
    DOCSTRING = 'docstring'
    SYNTAX = 'syntax'
    UNKNOWN = 'unknown'

@dataclass
class CodeIssue:
    """Represents a detected code issue"""
    filepath: str
    error_type: ErrorType
    error_message: str
    line_number: Optional[int]
    severity: str
    fix_attempts: int = 0
    complexity_score: float = 0.0

@dataclass
class FixResult:
    """Result of an agent's fix attempt"""
    success: bool
    agent_id: str
    fix_strategy: str
    time_taken: float
    confidence: float
    learned_patterns: List[str]

class CodeHealingSwarm:
    """
    Multi-agent system for automated code healing with learning capabilities.

    Features:
    - Specialized agents for different error types
    - Cascade routing between agents
    - Pattern learning and repository
    - Progressive escalation strategy
    - Confidence-based decision making
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.logger = logging.getLogger(__name__)
        self.agents = {ErrorType.INDENTATION: IndentationAgent(), ErrorType.ENCODING: EncodingAgent(), ErrorType.STRUCTURAL: StructuralAgent(), ErrorType.IMPORT: ImportAgent(), ErrorType.DOCSTRING: DocstringAgent(), ErrorType.SYNTAX: StructuralAgent(), ErrorType.UNKNOWN: StructuralAgent()}
        self.pattern_analyzer = PatternAnalyzer()
        self.fix_repository = FixRepository()
        self.max_cascade_depth = 3
        self.confidence_threshold = 0.7
        self.max_fix_attempts = 2
        self.metrics = {'issues_processed': 0, 'successful_fixes': 0, 'agent_success_rates': {}, 'patterns_learned': 0, 'cascade_depths': []}

    async def analyze_project(self) -> List[CodeIssue]:
        """
        Scan entire project for code issues and classify them.

        Returns:
            List of detected issues with classifications
        """
        issues = []
        for filepath in self.project_root.rglob('*.py'):
            if any((skip in str(filepath) for skip in ['.venv', '__pycache__', 'site-packages'])):
                continue
            file_issues = await self._analyze_file(filepath)
            issues.extend(file_issues)
        issues.sort(key=lambda x: (x.severity, x.complexity_score), reverse=True)
        self.logger.info(f'Found {len(issues)} issues across project')
        return issues

    async def _analyze_file(self, filepath: Path) -> List[CodeIssue]:
        """Analyze a single file for issues"""
        issues = []
        try:
            detected_issues = await self.pattern_analyzer.analyze_file(filepath)
            for issue_data in detected_issues:
                error_type = self._classify_error(issue_data['message'])
                issue = CodeIssue(filepath=str(filepath), error_type=error_type, error_message=issue_data['message'], line_number=issue_data.get('line'), severity=issue_data.get('severity', 'warning'), complexity_score=issue_data.get('complexity', 0.5))
                issues.append(issue)
        except Exception as e:
            self.logger.error(f'Error analyzing {filepath}: {e}')
        return issues

    def _classify_error(self, error_message: str) -> ErrorType:
        """Classify error type based on message content"""
        message_lower = error_message.lower()
        if 'indent' in message_lower:
            return ErrorType.INDENTATION
        elif 'unicode' in message_lower or 'encoding' in message_lower:
            return ErrorType.ENCODING
        elif 'def' in message_lower or 'class' in message_lower or 'except' in message_lower:
            return ErrorType.STRUCTURAL
        elif 'import' in message_lower:
            return ErrorType.IMPORT
        elif 'docstring' in message_lower or '"""' in message_lower:
            return ErrorType.DOCSTRING
        elif 'syntax' in message_lower:
            return ErrorType.SYNTAX
        else:
            return ErrorType.UNKNOWN

    async def heal_project(self, issues: Optional[List[CodeIssue]]=None) -> Dict:
        """
        Execute the healing cascade on project issues.

        Args:
            issues: List of issues to fix (if None, will analyze project)

        Returns:
            Healing results with metrics and learned patterns
        """
        if issues is None:
            issues = await self.analyze_project()
        self.logger.info(f'Starting healing cascade for {len(issues)} issues')
        results = {'total_issues': len(issues), 'fixed_issues': 0, 'failed_issues': 0, 'agent_performance': {}, 'learned_patterns': [], 'time_taken': 0}
        start_time = time.time()
        issue_batches = self._batch_issues_by_type(issues)
        for error_type, batch_issues in issue_batches.items():
            batch_results = await self._process_issue_batch(error_type, batch_issues)
            self._merge_batch_results(results, batch_results)
        results['time_taken'] = time.time() - start_time
        self._update_metrics(results)
        await self._store_learned_patterns(results['learned_patterns'])
        self.logger.info(f'Healing completed: {results['fixed_issues']}/{results['total_issues']} fixed')
        return results

    def _batch_issues_by_type(self, issues: List[CodeIssue]) -> Dict[ErrorType, List[CodeIssue]]:
        """Group issues by type for batch processing"""
        batches = {}
        for issue in issues:
            if issue.error_type not in batches:
                batches[issue.error_type] = []
            batches[issue.error_type].append(issue)
        return batches

    async def _process_issue_batch(self, error_type: ErrorType, issues: List[CodeIssue]) -> Dict:
        """Process a batch of issues with the appropriate agent"""
        agent = self.agents.get(error_type)
        if not agent:
            self.logger.warning(f'No agent available for error type: {error_type}')
            return {'fixed_issues': 0, 'failed_issues': len(issues), 'learned_patterns': []}
        results = {'agent_id': agent.agent_id, 'fixed_issues': 0, 'failed_issues': 0, 'learned_patterns': []}
        for issue in issues:
            if issue.fix_attempts >= self.max_fix_attempts:
                results['failed_issues'] += 1
                continue
            fix_result = await self._cascade_fix(issue, agent)
            if fix_result.success:
                results['fixed_issues'] += 1
                results['learned_patterns'].extend(fix_result.learned_patterns)
            else:
                results['failed_issues'] += 1
                fallback_result = await self._try_fallback_agent(issue)
                if fallback_result.success:
                    results['fixed_issues'] += 1
                    results['learned_patterns'].extend(fallback_result.learned_patterns)
        return results

    async def _cascade_fix(self, issue: CodeIssue, primary_agent: BaseAgent) -> FixResult:
        """Execute cascade fix with primary agent"""
        issue.fix_attempts += 1
        try:
            strategy = await self.fix_repository.get_best_strategy(issue.error_type, issue.error_message)
            start_time = time.time()
            success = await primary_agent.fix_issue(issue, strategy)
            time_taken = time.time() - start_time
            confidence = await primary_agent.calculate_confidence(issue, strategy)
            learned_patterns = []
            if success:
                patterns = await self.pattern_analyzer.extract_patterns(issue.filepath, strategy)
                learned_patterns.extend(patterns)
            return FixResult(success=success, agent_id=primary_agent.agent_id, fix_strategy=strategy, time_taken=time_taken, confidence=confidence, learned_patterns=learned_patterns)
        except Exception as e:
            self.logger.error(f'Cascade fix failed for {issue.filepath}: {e}')
            return FixResult(success=False, agent_id=primary_agent.agent_id, fix_strategy='none', time_taken=0, confidence=0.0, learned_patterns=[])

    async def _try_fallback_agent(self, issue: CodeIssue) -> FixResult:
        """Try fallback agent for stubborn issues"""
        fallback_agent = self.agents[ErrorType.STRUCTURAL]
        try:
            strategy = 'comprehensive_rewrite'
            success = await fallback_agent.fix_issue(issue, strategy)
            return FixResult(success=success, agent_id=fallback_agent.agent_id, fix_strategy=strategy, time_taken=0, confidence=0.5, learned_patterns=[])
        except Exception as e:
            self.logger.error(f'Fallback agent failed for {issue.filepath}: {e}')
            return FixResult(success=False, agent_id=fallback_agent.agent_id, fix_strategy='none', time_taken=0, confidence=0.0, learned_patterns=[])

    def _merge_batch_results(self, total_results: Dict, batch_results: Dict):
        """Merge batch results into total results"""
        total_results['fixed_issues'] += batch_results.get('fixed_issues', 0)
        total_results['failed_issues'] += batch_results.get('failed_issues', 0)
        total_results['learned_patterns'].extend(batch_results.get('learned_patterns', []))
        agent_id = batch_results.get('agent_id')
        if agent_id and agent_id not in total_results['agent_performance']:
            total_results['agent_performance'][agent_id] = {'fixed': 0, 'failed': 0}
        if agent_id:
            total_results['agent_performance'][agent_id]['fixed'] += batch_results.get('fixed_issues', 0)
            total_results['agent_performance'][agent_id]['failed'] += batch_results.get('failed_issues', 0)

    def _update_metrics(self, results: Dict):
        """Update swarm metrics"""
        self.metrics['issues_processed'] += results['total_issues']
        self.metrics['successful_fixes'] += results['fixed_issues']
        self.metrics['patterns_learned'] += len(results['learned_patterns'])
        for agent_id, performance in results['agent_performance'].items():
            total = performance['fixed'] + performance['failed']
            if total > 0:
                success_rate = performance['fixed'] / total
                if agent_id not in self.metrics['agent_success_rates']:
                    self.metrics['agent_success_rates'][agent_id] = []
                self.metrics['agent_success_rates'][agent_id].append(success_rate)

    async def _store_learned_patterns(self, patterns: List[str]):
        """Store learned patterns in repository"""
        for pattern in patterns:
            await self.fix_repository.store_pattern(pattern)

    def get_performance_report(self) -> Dict:
        """Generate comprehensive performance report"""
        report = {'overall_metrics': self.metrics, 'agent_effectiveness': {}, 'recommendations': []}
        for agent_id, success_rates in self.metrics['agent_success_rates'].items():
            if success_rates:
                avg_success_rate = sum(success_rates) / len(success_rates)
                report['agent_effectiveness'][agent_id] = {'average_success_rate': avg_success_rate, 'total_fixes': len(success_rates), 'trend': 'improving' if len(success_rates) > 1 and success_rates[-1] > success_rates[0] else 'stable'}
        if self.metrics['successful_fixes'] / max(self.metrics['issues_processed'], 1) < 0.8:
            report['recommendations'].append('Consider expanding agent capabilities or adding new specialized agents')
        for agent_id, effectiveness in report['agent_effectiveness'].items():
            if effectiveness['average_success_rate'] < 0.6:
                report['recommendations'].append(f'Agent {agent_id} needs improvement or replacement')
        return report

async def run_code_healing_swarm(project_root: str) -> Dict:
    """
    Main entry point for the code healing swarm system.

    Args:
        project_root: Path to the project root directory

    Returns:
        Healing results and performance metrics
    """
    swarm = CodeHealingSwarm(Path(project_root))
    results = await swarm.heal_project()
    performance = swarm.get_performance_report()
    return {'healing_results': results, 'performance_metrics': performance}
"""
