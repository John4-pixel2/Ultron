#!/usr/bin/env python3
"""
🧠 Analyst Agent - Self-Improving Swarm
Analyzes automation opportunities for root causes and improvement potential
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from swarm.types import (
    AutomationPattern, AnalysisResult, RootCause, Impact, 
    Feasibility, Risk, Recommendation, PatternType, RecommendationAction
)


class AnalystAgent:
    """
    🧠 Analyst - Das Gehirn des Systems
    
    Analyzes automation opportunities:
    - Root cause identification
    - Impact estimation
    - Feasibility assessment
    - Risk evaluation
    - Generates actionable recommendations
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
    
    async def analyze_opportunity(self, pattern: AutomationPattern) -> AnalysisResult:
        """
        Deep-dive analysis of a single automation candidate
        
        Returns AnalysisResult with root cause, impact, feasibility, risks, and recommendation
        """
        # 1. Root cause analysis
        root_cause = await self._identify_root_cause(pattern)
        
        # 2. Impact estimation
        impact = await self._estimate_impact(pattern, root_cause)
        
        # 3. Feasibility assessment
        feasibility = await self._assess_feasibility(pattern, root_cause)
        
        # 4. Risk evaluation
        risks = await self._evaluate_risks(pattern, root_cause, feasibility)
        
        # 5. Generate recommendation
        recommendation = self._generate_recommendation(impact, feasibility, risks, pattern)
        
        return AnalysisResult(
            pattern=pattern,
            root_cause=root_cause,
            impact=impact,
            feasibility=feasibility,
            risks=risks,
            recommendation=recommendation
        )
    
    async def analyze_all(self, patterns: List[AutomationPattern]) -> List[AnalysisResult]:
        """
        Analyze multiple opportunities in parallel
        """
        tasks = [self.analyze_opportunity(p) for p in patterns]
        return await asyncio.gather(*tasks)
    
    async def _identify_root_cause(self, pattern: AutomationPattern) -> RootCause:
        """
        Identify root cause of the automation opportunity
        """
        # Pattern-specific root cause analysis
        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            return RootCause(
                primary_cause="Manual execution of repetitive task without automation script",
                contributing_factors=[
                    "No script/wrapper for common command sequence",
                    "Command history shows pattern but no action taken",
                    "Lack of automation tooling for this workflow"
                ],
                system_boundary="internal"
            )
        
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            return RootCause(
                primary_cause="Inefficient implementation or lack of caching",
                contributing_factors=[
                    "Synchronous processing where async would work",
                    "No caching layer for repeated operations",
                    "Potential database query inefficiency",
                    "Network latency in external calls"
                ],
                system_boundary="internal"
            )
        
        elif pattern.pattern_type == PatternType.ERROR_PRONE:
            return RootCause(
                primary_cause="Manual process lacks validation and guardrails",
                contributing_factors=[
                    "Human error in manual data entry",
                    "No input validation on manual steps",
                    "Complex procedure with many steps",
                    "Lack of automated checks"
                ],
                system_boundary="internal"
            )
        
        elif pattern.pattern_type == PatternType.RESOURCE_WASTE:
            return RootCause(
                primary_cause="Lack of automated resource management policies",
                contributing_factors=[
                    "No retention policy for logs/backups",
                    "Missing automated cleanup jobs",
                    "Unoptimized storage usage"
                ],
                system_boundary="internal"
            )
        
        elif pattern.pattern_type == PatternType.USER_FRICTION:
            return RootCause(
                primary_cause="Workflow requires too many manual interventions",
                contributing_factors=[
                    "Too many decision points requiring human input",
                    "Fragmented session management",
                    "Lack of smart defaults"
                ],
                system_boundary="user_interface"
            )
        
        else:
            return RootCause(
                primary_cause="Unoptimized workflow or missing automation",
                contributing_factors=["Pattern detected but specific cause unclear"],
                system_boundary="unknown"
            )
    
    async def _estimate_impact(self, pattern: AutomationPattern, root_cause: RootCause) -> Impact:
        """
        Estimate the impact of addressing this opportunity
        """
        # Base time savings from pattern
        base_time_saved = pattern.estimated_time_saved_minutes
        
        # Adjust based on pattern type
        frequency_per_day = 1.0
        affected_users = 1
        
        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            # Get count from metadata
            count = pattern.metadata.get('count', 3)
            frequency_per_day = max(1, count / 7)  # Assume week of data
            base_time_saved = count * 1.5  # 1.5 min per execution (more realistic than 2)
            affected_users = 1  # Likely single developer
            
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            # Get latency from metadata
            avg_latency = pattern.metadata.get('avg_latency', 5.0)
            frequency_per_day = 10  # Assume frequent operation
            base_time_saved = (avg_latency - 1.0) / 60 * frequency_per_day  # Save difference
            affected_users = 5  # Multiple users affected
            
        elif pattern.pattern_type == PatternType.ERROR_PRONE:
            # Get error rate from metadata
            error_rate = pattern.metadata.get('error_rate', 0.1)
            attempts = pattern.metadata.get('attempts', 10)
            base_time_saved = attempts * error_rate * 4  # 4 min per error fix
            frequency_per_day = attempts / 7
            affected_users = 3
            
        elif pattern.pattern_type == PatternType.RESOURCE_WASTE:
            # Waste patterns save operational time
            base_time_saved = pattern.metadata.get('wasted_minutes', 5)
            frequency_per_day = 1
            affected_users = 1
            
        elif pattern.pattern_type == PatternType.USER_FRICTION:
            friction = pattern.metadata.get('friction_minutes', 5)
            base_time_saved = friction
            frequency_per_day = 3
            affected_users = 2
        
        # Calculate extended impact
        weekly_time_saved = base_time_saved * frequency_per_day * 5  # 5 work days
        monthly_time_saved = weekly_time_saved * 4
        
        # Quality improvement (higher for error-prone patterns)
        if pattern.pattern_type == PatternType.ERROR_PRONE:
            quality_improvement = 0.8
            cost_reduction = 0.3
            satisfaction_delta = 0.4
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            quality_improvement = 0.5
            cost_reduction = 0.1
            satisfaction_delta = 0.5
        elif pattern.pattern_type == PatternType.USER_FRICTION:
            quality_improvement = 0.6
            cost_reduction = 0.05
            satisfaction_delta = 0.6
        else:
            quality_improvement = 0.4
            cost_reduction = 0.1
            satisfaction_delta = 0.3
        
        return Impact(
            time_saved_minutes=monthly_time_saved,
            cost_reduction_percent=cost_reduction * 100,
            quality_improvement_score=quality_improvement,
            user_satisfaction_delta=satisfaction_delta,
            affected_users=affected_users,
            frequency_per_day=frequency_per_day
        )
    
    async def _assess_feasibility(self, pattern: AutomationPattern, root_cause: RootCause) -> Feasibility:
        """
        Assess feasibility of implementing the automation
        """
        # Base scores by pattern type
        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            base_score = 0.9
            complexity = "low"
            blockers = []
            prerequisites = ["Create shell script or Python wrapper"]
            
        elif pattern.pattern_type == PatternType.HIGH_LATENCY:
            # Depends on where the latency is
            if "database" in pattern.description.lower():
                base_score = 0.6
                complexity = "high"
                blockers = ["Requires database optimization expertise"]
                prerequisites = ["Database query analysis", "Index optimization"]
            elif "network" in pattern.description.lower() or "external" in pattern.description.lower():
                base_score = 0.5
                complexity = "medium"
                blockers = ["Limited control over external services"]
                prerequisites = ["Implement caching layer", "Add circuit breakers"]
            else:
                base_score = 0.75
                complexity = "medium"
                blockers = []
                prerequisites = ["Code profiling", "Async implementation"]
                
        elif pattern.pattern_type == PatternType.ERROR_PRONE:
            base_score = 0.8
            complexity = "medium"
            blockers = []
            prerequisites = ["Input validation", "Automated checks", "Error handling"]
            
        elif pattern.pattern_type == PatternType.RESOURCE_WASTE:
            base_score = 0.85
            complexity = "low"
            blockers = []
            prerequisites = ["Log rotation policy", "Backup retention script"]
            
        elif pattern.pattern_type == PatternType.USER_FRICTION:
            base_score = 0.7
            complexity = "medium"
            blockers = ["May require UX changes"]
            prerequisites = ["Smart defaults", "Session consolidation"]
            
        else:
            base_score = 0.6
            complexity = "medium"
            blockers = []
            prerequisites = []
        
        # Adjust score based on confidence
        adjusted_score = base_score * (0.5 + pattern.confidence * 0.5)
        
        return Feasibility(
            score=min(0.95, adjusted_score),
            technical_complexity=complexity,
            resource_requirements={
                "developer_hours": 2 if complexity == "low" else (4 if complexity == "medium" else 8),
                "infrastructure_changes": complexity == "high",
                "external_dependencies": any(b for b in blockers if "external" in b.lower())
            },
            blockers=blockers,
            prerequisites=prerequisites
        )
    
    async def _evaluate_risks(self, pattern: AutomationPattern, root_cause: RootCause, feasibility: Feasibility) -> List[Risk]:
        """
        Evaluate risks of implementing the automation
        """
        risks = []
        
        # Risk: Implementation complexity
        if feasibility.technical_complexity == "high":
            risks.append(Risk(
                description="High technical complexity may lead to extended implementation time",
                severity="medium",
                probability=0.4,
                mitigation="Break into smaller tasks, prototype first"
            ))
        
        # Risk: Automation replacing human judgment
        if pattern.pattern_type == PatternType.ERROR_PRONE:
            risks.append(Risk(
                description="Automated validation may miss edge cases that humans would catch",
                severity="medium",
                probability=0.3,
                mitigation="Keep human review for edge cases, add override mechanisms"
            ))
        
        # Risk: Breaking existing workflows
        if pattern.pattern_type == PatternType.REPETITIVE_COMMAND:
            risks.append(Risk(
                description="New automation script may have different behavior than manual execution",
                severity="low",
                probability=0.2,
                mitigation="Thorough testing, maintain manual fallback"
            ))
        
        # Risk: Performance optimization side effects
        if pattern.pattern_type == PatternType.HIGH_LATENCY:
            risks.append(Risk(
                description="Caching may lead to stale data",
                severity="medium" if "database" in pattern.description.lower() else "low",
                probability=0.25,
                mitigation="Implement cache invalidation, TTL policies"
            ))
        
        # Risk: Resource management disruption
        if pattern.pattern_type == PatternType.RESOURCE_WASTE:
            risks.append(Risk(
                description="Automated cleanup may delete important data",
                severity="medium",
                probability=0.15,
                mitigation="Test retention policies thoroughly, implement soft-delete first"
            ))
        
        # Risk: User friction - over-automation
        if pattern.pattern_type == PatternType.USER_FRICTION:
            risks.append(Risk(
                description="Over-automation may reduce user control and satisfaction",
                severity="low",
                probability=0.3,
                mitigation="Provide opt-out mechanisms, gather user feedback"
            ))
        
        # Default risk if none identified
        if not risks:
            risks.append(Risk(
                description="Unknown risks from unanticipated side effects",
                severity="low",
                probability=0.1,
                mitigation="Implement monitoring and rollback capability"
            ))
        
        return risks
    
    def _generate_recommendation(self, impact: Impact, feasibility: Feasibility, risks: List[Risk], pattern: AutomationPattern) -> Recommendation:
        """
        Generate actionable recommendation based on analysis
        """
        # Calculate risk score
        critical_risks = sum(1 for r in risks if r.severity == "critical")
        high_risks = sum(1 for r in risks if r.severity == "high")
        risk_score = critical_risks * 0.5 + high_risks * 0.25
        
        # Calculate value score
        value_score = (
            impact.time_saved_minutes / 100 * 0.4 +  # Normalize to ~0-1
            impact.quality_improvement_score * 0.3 +
            impact.user_satisfaction_delta * 0.2 +
            min(1.0, impact.affected_users / 10) * 0.1
        )
        
        # Calculate confidence-adjusted feasibility
        adjusted_feasibility = feasibility.score * pattern.confidence
        
        # Decision logic
        if adjusted_feasibility >= 0.8 and value_score >= 0.5 and risk_score < 0.3:
            action = RecommendationAction.IMPLEMENT
            priority = "high" if value_score > 0.7 else "medium"
            effort = 2 if feasibility.technical_complexity == "low" else 4
            roi = impact.time_saved_minutes * 0.5  # Conservative 50% realization
            justification = f"High feasibility ({adjusted_feasibility:.1%}), good value ({value_score:.2f}), low risk"
            
        elif adjusted_feasibility >= 0.5 and value_score >= 0.3:
            action = RecommendationAction.PROTOTYPE
            priority = "medium"
            effort = 4 if feasibility.technical_complexity == "medium" else 6
            roi = impact.time_saved_minutes * 0.3  # Prototype may not achieve full value
            justification = f"Moderate feasibility ({adjusted_feasibility:.1%}), needs validation"
            
        elif value_score >= 0.3:
            action = RecommendationAction.MONITOR
            priority = "low"
            effort = 0
            roi = 0
            justification = f"Interesting opportunity but needs more data (feasibility: {adjusted_feasibility:.1%})"
            
        else:
            action = RecommendationAction.ABANDON
            priority = "low"
            effort = 0
            roi = 0
            justification = f"Low value ({value_score:.2f}) or feasibility ({adjusted_feasibility:.1%})"
        
        return Recommendation(
            action=action,
            priority=priority,
            effort_estimate_hours=effort,
            expected_roi=roi,
            justification=justification
        )
    
    async def get_analysis_summary(self, results: List[AnalysisResult]) -> Dict[str, Any]:
        """
        Get summary of all analyses
        """
        if not results:
            return {"message": "No analyses performed yet"}
        
        # Count by recommendation action
        by_action = {}
        for r in results:
            action = r.recommendation.action.value
            by_action[action] = by_action.get(action, 0) + 1
        
        # Top opportunities by ROI
        top_by_roi = sorted(results, key=lambda x: x.recommendation.expected_roi, reverse=True)[:5]
        
        # Risk summary
        total_risks = sum(len(r.risks) for r in results)
        high_risks = sum(1 for r in results for risk in r.risks if risk.severity == "high")
        
        # Total potential impact
        total_time_saved = sum(r.impact.time_saved_minutes for r in results)
        
        return {
            "total_analyzed": len(results),
            "by_recommendation": by_action,
            "top_opportunities": [
                {
                    "pattern": r.pattern.description[:60] + "...",
                    "roi": r.recommendation.expected_roi,
                    "action": r.recommendation.action.value,
                    "priority": r.recommendation.priority
                }
                for r in top_by_roi
            ],
            "risk_summary": {
                "total_risks_identified": total_risks,
                "high_severity": high_risks
            },
            "total_potential_monthly_savings_minutes": total_time_saved
        }


# Convenience function for testing
async def test_analyst():
    """Test the AnalystAgent"""
    from swarm.agents.observer import ObserverAgent
    
    observer = ObserverAgent(
        metrics_endpoint="http://localhost:8000/metrics",
        log_path=Path("logs"),
        workspace_path=Path.cwd()
    )
    
    print("👁️ Scanning for opportunities...")
    opportunities = await observer.scan_for_opportunities(time_window_hours=24)
    
    if not opportunities:
        print("No opportunities found to analyze")
        return
    
    analyst = AnalystAgent(workspace_path=Path.cwd())
    
    print(f"\n🧠 Analyzing top {min(3, len(opportunities))} opportunities...")
    analyses = []
    for opp in opportunities[:3]:
        print(f"\nAnalyzing: {opp.description[:50]}...")
        analysis = await analyst.analyze_opportunity(opp)
        analyses.append(analysis)
        print(f"  📊 ROI: {analysis.recommendation.expected_roi:.1f} minutes/month")
        print(f"  🎯 Action: {analysis.recommendation.action.value} ({analysis.recommendation.priority} priority)")
        print(f"  ⚠️  Risks: {len(analysis.risks)}")
    
    summary = await analyst.get_analysis_summary(analyses)
    print(f"\n📈 Analysis Summary:")
    print(f"  Total analyzed: {summary['total_analyzed']}")
    print(f"  Recommendations: {summary['by_recommendation']}")
    print(f"  Total potential savings: {summary['total_potential_monthly_savings_minutes']:.1f} minutes/month")


if __name__ == "__main__":
    asyncio.run(test_analyst())
