#!/usr/bin/env python3
"""
🧠 Learning by Doing - Project-Based Learning System

Core Philosophy:
1. The problem is never the AI - it's the approach
2. Tutorials don't teach, PROJECTS do
3. Agents don't replace thinking, they amplify it
4. Explain like I'm 5 (ELI5) when stuck
5. Build immediately upon understanding
6. Type AND think simultaneously
7. 3-C Rule: Create → Check (reflect) → Continue
8. Post-project: "How could I have written this better?"
"""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

try:
    from .knowledge_connector import KnowledgeSourceConnector, enhance_learning_with_sources
except ImportError:
    from knowledge_connector import KnowledgeSourceConnector, enhance_learning_with_sources


class LearningPhase(Enum):
    CLARIFY = "clarify"      # ELI5 - understand the problem
    CREATE = "create"        # Build immediately
    CHECK = "check"          # Reflect & verify (3-C Rule)
    CONTINUE = "continue"    # Optimize & extend
    RETROSPECT = "retrospect" # Post-project review


@dataclass
class KnowledgeGap:
    """Identifies what we don't know yet"""
    topic: str
    why_needed: str
    eli5_explanation: Optional[str] = None
    sources_checked: List[str] = field(default_factory=list)
    understood: bool = False


@dataclass
class ProjectSession:
    """A single learning/building session"""
    session_id: str
    goal: str
    phase: LearningPhase
    
    # Knowledge tracking
    knowledge_gaps: List[KnowledgeGap] = field(default_factory=list)
    clarifications_asked: List[Dict] = field(default_factory=list)
    
    # Build artifacts
    code_written: List[Dict] = field(default_factory=list)
    tests_created: List[Dict] = field(default_factory=list)
    
    # 3-C Rule tracking
    create_iterations: List[Dict] = field(default_factory=list)
    check_reflections: List[Dict] = field(default_factory=list)
    continue_optimizations: List[Dict] = field(default_factory=list)
    
    # Reflection
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    retrospective_notes: Optional[str] = None


class ProjectBasedLearningAgent:
    """
    🎯 Agent that learns by building projects, not reading tutorials
    
    Workflow:
    1. CLARIFY → Ask "Explain like I'm 5" until understood
    2. CREATE → Build immediately (no overthinking)
    3. CHECK → Reflect: "What did I miss? Edge cases? Improvements?"
    4. CONTINUE → Optimize and extend
    5. RETROSPECT → "How could I have written this better?"
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace_path = workspace_path or Path.cwd()
        self.sessions: List[ProjectSession] = []
        self.knowledge_base: Path = self.workspace_path / ".knowledge" / "learning_by_doing"
        self.knowledge_base.mkdir(parents=True, exist_ok=True)
    
    async def start_project(self, goal: str) -> ProjectSession:
        """Start a new learning/building session"""
        session_id = f"proj_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        session = ProjectSession(
            session_id=session_id,
            goal=goal,
            phase=LearningPhase.CLARIFY
        )
        self.sessions.append(session)
        
        print(f"\n🎯 NEW PROJECT: {goal}")
        print(f"   Session ID: {session_id}")
        print(f"   Starting with CLARIFY phase...")
        
        return session
    
    async def clarify(self, session: ProjectSession, 
                     unknown_concepts: List[str],
                     external_sources: List[str] = None) -> KnowledgeGap:
        """
        📚 CLARIFY Phase: "Explain like I'm 5"
        
        When stuck:
        1. Identify what we don't know
        2. Get ELI5 explanation
        3. Check YouTube/PDF/docs
        4. Confirm understanding
        5. Build immediately
        """
        print(f"\n🔍 CLARIFY: What don't we understand yet?")
        
        for concept in unknown_concepts:
            gap = KnowledgeGap(
                topic=concept,
                why_needed=f"Required for: {session.goal}"
            )
            
            # Simulate getting ELI5 explanation
            gap.eli5_explanation = await self._get_eli5_explanation(concept)
            gap.sources_checked = external_sources or ["internal_knowledge"]
            
            print(f"   📖 {concept}:")
            print(f"      ELI5: {gap.eli5_explanation[:100]}...")
            
            # Verify understanding
            gap.understood = await self._verify_understanding(concept, gap.eli5_explanation)
            
            if gap.understood:
                print(f"      ✅ Understood - ready to build!")
            else:
                print(f"      ❌ Need more clarification")
            
            session.knowledge_gaps.append(gap)
        
        session.phase = LearningPhase.CREATE
        return gap
    
    async def create(self, session: ProjectSession,
                    implementation_plan: List[str]) -> Dict:
        """
        🔨 CREATE Phase: Build immediately!
        
        Rules:
        - Don't overthink
        - Type AND think simultaneously  
        - First draft can be messy
        - Just get it working
        """
        print(f"\n🔨 CREATE: Building {session.goal}")
        print(f"   Plan: {len(implementation_plan)} steps")
        
        iteration = {
            "iteration_id": len(session.create_iterations) + 1,
            "plan": implementation_plan,
            "code_files": [],
            "start_time": datetime.now().isoformat(),
            "thinking_log": []
        }
        
        for step in implementation_plan:
            print(f"   ⚡ {step}")
            # Simulate: type AND think
            code = await self._type_and_think(step, session)
            iteration["code_files"].append(code)
            iteration["thinking_log"].append({
                "step": step,
                "approach": "built_immediately",
                "confidence": "high_if_understood"
            })
        
        iteration["end_time"] = datetime.now().isoformat()
        session.create_iterations.append(iteration)
        session.phase = LearningPhase.CHECK
        
        print(f"   ✅ Created {len(iteration['code_files'])} artifacts")
        return iteration
    
    async def check(self, session: ProjectSession) -> Dict:
        """
        🔍 CHECK Phase: 3-C Rule - Reflect!
        
        Ask:
        - What did I miss?
        - What edge cases exist?
        - How can this be improved?
        - Is there a better pattern?
        """
        print(f"\n🔍 CHECK: Reflecting on what we built...")
        
        reflection = {
            "reflection_id": len(session.check_reflections) + 1,
            "timestamp": datetime.now().isoformat(),
            "questions_asked": [],
            "improvements_found": [],
            "edge_cases_identified": [],
            "optimizations": []
        }
        
        # The 3-C Rule Questions
        questions = [
            "What did we miss in the first draft?",
            "What edge cases could break this?", 
            "Is there a more elegant solution?",
            "Would a different pattern work better?",
            "Can we simplify this?",
            "Are we handling errors gracefully?"
        ]
        
        for q in questions:
            print(f"   🤔 {q}")
            answer = await self._reflect_on_question(session, q)
            reflection["questions_asked"].append({"question": q, "answer": answer})
            
            if "improve" in answer.lower():
                reflection["improvements_found"].append(answer)
            if "edge case" in answer.lower():
                reflection["edge_cases_identified"].append(answer)
            if "optimize" in answer.lower():
                reflection["optimizations"].append(answer)
        
        session.check_reflections.append(reflection)
        session.phase = LearningPhase.CONTINUE
        
        print(f"   Found {len(reflection['improvements_found'])} improvements")
        print(f"   Found {len(reflection['edge_cases_identified'])} edge cases")
        print(f"   Found {len(reflection['optimizations'])} optimizations")
        
        return reflection
    
    async def continue_(self, session: ProjectSession,
                       improvements: List[str]) -> Dict:
        """
        🚀 CONTINUE Phase: Apply improvements
        
        Implement the findings from CHECK phase
        """
        print(f"\n🚀 CONTINUE: Applying improvements...")
        
        optimization = {
            "optimization_id": len(session.continue_optimizations) + 1,
            "improvements": improvements,
            "changes_made": [],
            "timestamp": datetime.now().isoformat()
        }
        
        for improvement in improvements:
            print(f"   ⚡ Applying: {improvement}")
            change = await self._implement_improvement(session, improvement)
            optimization["changes_made"].append(change)
        
        session.continue_optimizations.append(optimization)
        
        # Check if we need another cycle of 3-C
        if await self._needs_more_refining(session):
            print(f"   🔄 Another refinement cycle needed...")
            session.phase = LearningPhase.CHECK
        else:
            session.phase = LearningPhase.RETROSPECT
        
        return optimization
    
    async def retrospect(self, session: ProjectSession) -> str:
        """
        🪞 RETROSPECT: "How could I have written this better?"
        
        Post-project review to extract learnings
        """
        print(f"\n🪞 RETROSPECT: Final review...")
        
        review_questions = [
            "What patterns emerged that we could reuse?",
            "What took longer than expected?",
            "What would we do differently next time?",
            "What knowledge can we document for future agents?",
            "How has our understanding evolved?"
        ]
        
        notes = [f"Project: {session.goal}", f"Session: {session.session_id}", ""]
        
        for q in review_questions:
            answer = await self._reflect_on_question(session, q)
            notes.append(f"Q: {q}")
            notes.append(f"A: {answer}")
            notes.append("")
        
        session.retrospective_notes = "\n".join(notes)
        session.end_time = datetime.now()
        session.phase = None  # Completed
        
        # Save to knowledge base
        await self._save_session(session)
        
        print(f"   ✅ Project complete!")
        print(f"   📊 Duration: {session.end_time - session.start_time}")
        print(f"   🧠 Knowledge gaps closed: {sum(1 for g in session.knowledge_gaps if g.understood)}")
        print(f"   🔨 Build iterations: {len(session.create_iterations)}")
        print(f"   🔍 Reflection cycles: {len(session.check_reflections)}")
        
        return session.retrospective_notes
    
    # Helper methods
    async def _get_eli5_explanation(self, concept: str) -> str:
        """Get "Explain Like I'm 5" explanation from real knowledge sources"""
        connector = KnowledgeSourceConnector(cache_dir=self.workspace_path / ".knowledge" / "source_cache")
        
        # Get ELI5 from real sources (YouTube/PDF/Docs)
        result = await connector.get_eli5_explanation(concept)
        
        # Store sources checked for tracking
        sources_checked = [s['name'] for s in result.get('sources', [])]
        
        return result['eli5']
    
    async def _verify_understanding(self, concept: str, explanation: str) -> bool:
        """Verify we actually understood"""
        # Simulate self-check: can we explain it simply?
        return len(explanation) > 20  # Simple heuristic
    
    async def _type_and_think(self, step: str, session: ProjectSession) -> Dict:
        """Simulate typing code while thinking"""
        return {
            "step": step,
            "status": "implemented",
            "approach": "learn_by_building"
        }
    
    async def _reflect_on_question(self, session: ProjectSession, question: str) -> str:
        """Generate reflection answer"""
        reflections = {
            "What did we miss?": "Error handling for edge cases with special characters",
            "What edge cases?": "Commands with both $VAR and trailing backslash",
            "Better pattern?": "Centralized shell-to-python converter function",
        }
        return reflections.get(question, f"Reflection on: {question}")
    
    async def _implement_improvement(self, session: ProjectSession, improvement: str) -> Dict:
        """Apply an improvement"""
        return {
            "improvement": improvement,
            "status": "applied",
            "files_changed": 1
        }
    
    async def _needs_more_refining(self, session: ProjectSession) -> bool:
        """Check if we need another 3-C cycle"""
        # If we found significant issues, do another cycle
        last_reflection = session.check_reflections[-1] if session.check_reflections else None
        if last_reflection:
            return len(last_reflection.get("improvements_found", [])) > 2
        return False
    
    async def _save_session(self, session: ProjectSession):
        """Save session to knowledge base"""
        file_path = self.knowledge_base / f"{session.session_id}.json"
        with open(file_path, 'w') as f:
            json.dump({
                "session_id": session.session_id,
                "goal": session.goal,
                "start_time": session.start_time.isoformat(),
                "end_time": session.end_time.isoformat() if session.end_time else None,
                "knowledge_gaps": [
                    {
                        "topic": g.topic,
                        "understood": g.understood,
                        "eli5": g.eli5_explanation[:100] if g.eli5_explanation else None
                    }
                    for g in session.knowledge_gaps
                ],
                "build_iterations": len(session.create_iterations),
                "reflections": len(session.check_reflections),
                "retrospective": session.retrospective_notes[:500] if session.retrospective_notes else None
            }, f, indent=2)


# Convenience function for using the learning system
async def learn_by_doing(goal: str, unknowns: List[str]) -> ProjectSession:
    """
    🧠 Main entry point: Learn by building a project
    
    Example:
        session = await learn_by_doing(
            goal="Fix shell command escaping in ProposerAgent",
            unknowns=["regex escaping", "shell variables in Python"]
        )
    """
    agent = ProjectBasedLearningAgent()
    
    # Start
    session = await agent.start_project(goal)
    
    # CLARIFY
    await agent.clarify(session, unknowns, external_sources=["docs", "youtube"])
    
    # CREATE (simulate building)
    await agent.create(session, implementation_plan=[
        "Analyze current implementation",
        "Identify problematic patterns", 
        "Design converter function",
        "Write robust escaping logic",
        "Test with edge cases"
    ])
    
    # CHECK (3-C Rule)
    await agent.check(session)
    
    # CONTINUE (optimize)
    await agent.continue_(session, improvements=[
        "Add better docstring handling",
        "Handle edge case: $VAR + trailing backslash"
    ])
    
    # RETROSPECT
    await agent.retrospect(session)
    
    return session


if __name__ == "__main__":
    # Demo run
    async def demo():
        session = await learn_by_doing(
            goal="Build robust shell-to-python command converter",
            unknowns=["regex escaping", "shell variables in Python"]
        )
        print(f"\n✅ Learning complete: {session.session_id}")
    
    asyncio.run(demo())
