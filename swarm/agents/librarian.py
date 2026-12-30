#!/usr/bin/env python3
"""
📚 Librarian Agent - Self-Improving Swarm
Documents improvements, updates knowledge base, enables compound learning
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List

from swarm.types import (
    ExecutionResult, ImprovementProposal, FrameworkDecisionOutcome
)
from src.core.decision_framework import get_decision_framework, DecisionRecord


class LibrarianAgent:
    """
    📚 Librarian - Das institutionelle Gedächtnis
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.kb_path = self.workspace_path / ".knowledge" / "swarm_improvements"
        self.kb_path.mkdir(parents=True, exist_ok=True)
        self.skills_path = self.workspace_path / "sandbox" / "learned_skills.json"
    
    async def document_improvement(self, execution: ExecutionResult, proposal: ImprovementProposal):
        """Record improvement for institutional memory"""
        if not execution.success:
            return
        
        # 1. Store in knowledge base
        entry = {
            "id": f"improvement_{uuid.uuid4().hex[:8]}",
            "title": proposal.title,
            "problem": proposal.analysis_reference.pattern.description if proposal.analysis_reference else "Unknown",
            "solution": {
                "changes": [
                    {"file": c.file_path, "action": c.action}
                    for c in proposal.changes
                ],
                "tests": proposal.tests
            },
            "impact": {
                "expected_roi_minutes": proposal.expected_roi,
                "deployed_at": datetime.now().isoformat()
            },
            "confidence": proposal.analysis_reference.pattern.confidence if proposal.analysis_reference else 0.5,
            "tags": ["automation", "self_improvement"]
        }
        
        kb_file = self.kb_path / f"{entry['id']}.json"
        with open(kb_file, 'w') as f:
            json.dump(entry, f, indent=2)
        
        # 2. Update skill registry
        await self._update_skill_registry(proposal)
        
        # 3. Log decision
        framework = get_decision_framework(self.workspace_path)
        framework.record_decision(DecisionRecord(
            question=f"Document improvement: {proposal.title}",
            criteria_weights={"learning": 0.5, "completeness": 0.3, "utility": 0.2},
            options=["document", "skip"],
            chosen_option="document",
            test_plan="Knowledge base updated",
            success_metric="Improvement documented and indexed",
            outcome=FrameworkDecisionOutcome.ADOPT,
            lessons=[f"Documented '{proposal.title}' for future reference"]
        ))
    
    async def _update_skill_registry(self, proposal: ImprovementProposal):
        """Update learned skills registry"""
        if not proposal.analysis_reference:
            return
        
        skill_type = proposal.analysis_reference.pattern.pattern_type.value
        
        skills = {}
        if self.skills_path.exists():
            try:
                with open(self.skills_path, 'r') as f:
                    skills = json.load(f)
            except:
                pass
        
        if "swarm_improvements" not in skills:
            skills["swarm_improvements"] = []
        
        skills["swarm_improvements"].append({
            "skill": f"automation_{skill_type}",
            "evidence": proposal.title,
            "deployed_at": datetime.now().isoformat(),
            "confidence_gain": 0.1
        })
        
        with open(self.skills_path, 'w') as f:
            json.dump(skills, f, indent=2)
    
    def get_improvement_history(self) -> List[Dict[str, Any]]:
        """Get history of all improvements"""
        history = []
        for kb_file in self.kb_path.glob("*.json"):
            try:
                with open(kb_file, 'r') as f:
                    history.append(json.load(f))
            except:
                pass
        return sorted(history, key=lambda x: x.get("impact", {}).get("deployed_at", ""), reverse=True)
    
    def get_compound_learning_insights(self) -> Dict[str, Any]:
        """Generate insights from multiple improvements"""
        history = self.get_improvement_history()
        
        if not history:
            return {"message": "No improvements recorded yet"}
        
        # Count by pattern type
        by_type = {}
        for h in history:
            # Infer type from title or problem
            problem = h.get("problem", "").lower()
            if "command" in problem:
                by_type["repetitive_command"] = by_type.get("repetitive_command", 0) + 1
            elif "latency" in problem or "slow" in problem:
                by_type["high_latency"] = by_type.get("high_latency", 0) + 1
            elif "error" in problem or "fail" in problem:
                by_type["error_prone"] = by_type.get("error_prone", 0) + 1
        
        # Calculate total ROI
        total_roi = sum(
            h.get("impact", {}).get("expected_roi_minutes", 0)
            for h in history
        )
        
        return {
            "total_improvements": len(history),
            "by_type": by_type,
            "total_roi_minutes": total_roi,
            "compound_patterns": self._identify_compound_patterns(history)
        }
    
    def _identify_compound_patterns(self, history: List[Dict]) -> List[str]:
        """Identify patterns that could benefit from compound improvements"""
        insights = []
        
        # If many repetitive commands, suggest command library
        command_count = sum(1 for h in history if "command" in h.get("problem", "").lower())
        if command_count >= 3:
            insights.append("Consider creating unified command library (3+ command automations detected)")
        
        # If multiple performance optimizations, suggest caching infrastructure
        perf_count = sum(1 for h in history if "latency" in h.get("problem", "").lower())
        if perf_count >= 2:
            insights.append("Consider shared caching layer (2+ latency optimizations detected)")
        
        return insights
