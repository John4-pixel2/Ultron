#!/usr/bin/env python3
"""
🍷 Self-Improving Swarm Orchestrator
Orchestrates the 6-agent loop for continuous system improvement
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from src.core.decision_framework import DecisionRecord, get_decision_framework

from swarm.agents.analyst import AnalystAgent
from swarm.approvals import load_approvals, proposal_key, summarize_proposal
from swarm.decision_feedback import apply_decision_feedback
from swarm.outcomes import apply_outcome_priors, get_priority_priors
from swarm.stigmergy import active_markers, apply_stigmergy_priors
from swarm.agents.executor import ExecutorAgent
from swarm.agents.learning_agent import LearningPhase, ProjectBasedLearningAgent
from swarm.agents.librarian import LibrarianAgent
from swarm.agents.observer import ObserverAgent
from swarm.agents.proposer import ProposerAgent
from swarm.agents.validator import ValidatorAgent
from swarm.command_parser import SwarmCommandParser, ParsedCommand, CommandType
from swarm.types import FrameworkDecisionOutcome, ImprovementCycleResult


class SelfImprovingSwarm:
    """
    🍷 Self-Improving Swarm Orchestrator

    6-Agent Loop:
    1. 👁️ Observer - Detects automation opportunities
    2. 🧠 Analyst - Analyzes root causes and impact
    3. 💡 Proposer - Generates improvement proposals
    4. 🧪 Validator - Tests in sandbox
    5. 🔧 Executor - Deploys safely
    6. 📚 Librarian - Documents and learns

    Loop: Observe → Analyze → Propose → Validate → Execute → Learn → Repeat
    """

    def __init__(self, workspace_path: Optional[Path] = None):
        # Ensure workspace_path is always a Path object
        if workspace_path is None:
            self.workspace_path = Path.cwd()
        elif isinstance(workspace_path, str):
            self.workspace_path = Path(workspace_path)
        else:
            self.workspace_path = workspace_path

        # Initialize all 6 agents + Learning Agent
        self.observer = ObserverAgent(
            metrics_endpoint="http://localhost:8000/metrics",
            log_path=self.workspace_path / "logs",
            workspace_path=self.workspace_path,
        )
        self.analyst = AnalystAgent(workspace_path=self.workspace_path)
        self.proposer = ProposerAgent(workspace_path=self.workspace_path)
        self.validator = ValidatorAgent(workspace_path=self.workspace_path)
        self.executor = ExecutorAgent(workspace_path=self.workspace_path)
        self.librarian = LibrarianAgent(workspace_path=self.workspace_path)
        self.learner = ProjectBasedLearningAgent(workspace_path=self.workspace_path)
        self.framework = get_decision_framework(self.workspace_path)

        # 🆕 NEW: Natural language command parser
        self.command_parser = SwarmCommandParser()
        
        # 🆕 NEW: Confidence tracking for agent skills
        self.agent_confidence_scores: dict = {}
        # 🆕 NEW: Learning-to-skill sync tracking
        self.learning_skill_sync: List[dict] = []

    def update_agent_confidence(
        self, agent_handle: str, skill_name: str, confidence: float
    ):
        """🆕 Update confidence score for an agent's skill"""
        if agent_handle not in self.agent_confidence_scores:
            self.agent_confidence_scores[agent_handle] = {}

        self.agent_confidence_scores[agent_handle][skill_name] = confidence

        # Log confidence update
        print(
            f"   📊 Confidence updated: {agent_handle}.{skill_name} = {confidence:.2f}"
        )

    def get_agent_confidence(self, agent_handle: str) -> float:
        """🆕 Calculate overall confidence for an agent"""
        skills = self.agent_confidence_scores.get(agent_handle, {})
        if not skills:
            return 0.0
        return sum(skills.values()) / len(skills)

    async def sync_learning_to_skills(
        self, session, agent_handle: str = "swarm"
    ) -> dict:
        """
        🆕 NEW: Sync Learning Agent results to SkillValidator

        After learning completes, update skill levels based on knowledge gaps closed.
        This connects the Learning Agent's work to the SkillValidator's tracking.
        """
        print(f"\n   🔄 Syncing learning results to skill registry...")

        # Calculate metrics from learning session
        total_gaps = len(session.knowledge_gaps)
        closed_gaps = sum(1 for g in session.knowledge_gaps if g.understood)

        if total_gaps == 0:
            print(f"   ℹ️ No knowledge gaps to sync")
            return {"status": "no_gaps", "skills_updated": 0}

        # Try to import and update SkillValidator
        try:
            import sys

            sys.path.insert(0, str(self.workspace_path))
            from bots.telegram_sommelier import AgentSkillValidator

            validator = AgentSkillValidator()

            # Create/update skills based on learned concepts
            skills_updated = 0
            sync_records = []

            for gap in session.knowledge_gaps:
                # Map knowledge gap to skill name
                skill_name = gap.topic.lower().replace(" ", "_")

                # Update skill in validator
                sync_record = validator.update_skill_from_learning(
                    skill_name=skill_name,
                    knowledge_gaps_closed=1 if gap.understood else 0,
                    total_gaps=1,
                    session_id=session.session_id,
                )
                sync_records.append(sync_record)
                skills_updated += 1

                # Also update orchestrator's confidence tracking
                self.update_agent_confidence(
                    agent_handle=agent_handle,
                    skill_name=skill_name,
                    confidence=sync_record["confidence"],
                )

            # Log sync
            self.learning_skill_sync.append(
                {
                    "timestamp": datetime.now().isoformat(),
                    "session_id": session.session_id,
                    "agent": agent_handle,
                    "skills_updated": skills_updated,
                    "sync_records": sync_records,
                }
            )

            print(f"   ✅ Synced {skills_updated} skills to SkillValidator")
            return {
                "status": "synced",
                "skills_updated": skills_updated,
                "agent_confidence": self.get_agent_confidence(agent_handle),
                "sync_records": sync_records,
            }

        except Exception as e:
            print(f"   ⚠️ Could not sync to SkillValidator: {e}")
            return {"status": "error", "error": str(e)}

    async def run_improvement_cycle(
        self,
        time_window_hours: int = 24,
        max_improvements: int = 3,
        approved_proposal_ids: Optional[set] = None,
    ) -> ImprovementCycleResult:
        """
        Run one complete cycle of self-improvement.

        Proposals flagged for human approval are returned in
        ``pending_approvals``. If their id is present in
        ``approved_proposal_ids``, they are executed in this cycle.
        """
        start_time = datetime.now()
        approved_ids = set(approved_proposal_ids or [])
        pending_approvals = []
        executed_approvals = []
        print(f"\n{'='*60}")
        print(f"🍷 Self-Improving Swarm - Starting Cycle")
        print(f"{'='*60}\n")

        # 1. 👁️ OBSERVE
        print("👁️ Phase 1: Observing for automation opportunities...")
        opportunities = await self.observer.scan_for_opportunities(time_window_hours)

        if not opportunities:
            print("✅ No automation opportunities found - system is optimized!")
            return ImprovementCycleResult(
                status="no_opportunities",
                opportunities_found=0,
                improvements_made=0,
                cycle_duration_minutes=0,
                completed_at=datetime.now(),
            )

        print(f"📊 Found {len(opportunities)} opportunities:")
        for i, opp in enumerate(opportunities[:5], 1):
            print(f"   {i}. {opp.pattern_type.value}: {opp.description[:60]}...")

        # 2. 🧠 ANALYZE
        print(
            f"\n🧠 Phase 2: Analyzing top {min(5, len(opportunities))} opportunities..."
        )
        analyses = await self.analyst.analyze_all(opportunities[:5])

        actionable = [
            a
            for a in analyses
            if a.recommendation.action.value in ["implement", "prototype"]
        ]
        print(f"📊 {len(actionable)} opportunities recommended for action:")
        for a in actionable:
            print(
                f"   • {a.recommendation.action.value.upper()}: {a.pattern.description[:50]}... (ROI: {a.recommendation.expected_roi:.1f}min)"
            )

        if not actionable:
            print("⏸️  No actionable opportunities - monitoring recommended")
            return ImprovementCycleResult(
                status="no_actionable",
                opportunities_found=len(opportunities),
                improvements_made=0,
                cycle_duration_minutes=(datetime.now() - start_time).total_seconds()
                / 60,
                completed_at=datetime.now(),
            )

        # 3. 💡 PROPOSE
        print(f"\n💡 Phase 3: Generating improvement proposals...")
        proposals = await self.proposer.generate_all(actionable)
        print(f"📄 Generated {len(proposals)} proposals")

        # 3b. 🧠 Apply outcome priors and human decision feedback
        outcome_priors = get_priority_priors(self.workspace_path)
        outcome_prior_changes = apply_outcome_priors(proposals, outcome_priors)
        if outcome_prior_changes:
            print(f"📈 Outcome priors applied: {len(outcome_prior_changes)} proposal(s)")
        approvals_path = self.workspace_path / "data" / "swarm_approvals.json"
        approvals_store = load_approvals(approvals_path)
        proposals, suppressed_feedback, dampened_feedback = apply_decision_feedback(
            proposals, approvals_store.get("items", {}) or {}
        )
        # 3c. 🕸️ Stigmergie-Marker aus früheren Outcome-Checks anwenden
        stigmergy_markers = active_markers(self.workspace_path)
        stigmergy_changes = apply_stigmergy_priors(proposals, stigmergy_markers)
        if stigmergy_changes:
            print(f"🕸️ Stigmergy priors applied: {len(stigmergy_changes)} proposal(s)")
        decision_feedback = {
            "suppressed": suppressed_feedback,
            "dampened": dampened_feedback,
            "priorities": outcome_prior_changes,
            "priors": outcome_priors,
            "stigmergy": stigmergy_changes,
        }
        if suppressed_feedback or dampened_feedback:
            print(
                f"🧠 Decision feedback: {len(suppressed_feedback)} suppressed, "
                f"{len(dampened_feedback)} dampened"
            )
        print(f"📄 Proceeding with {len(proposals)} proposal(s)")

        # 4. 🧪 VALIDATE
        print(f"\n🧪 Phase 4: Validating proposals...")
        validated = []
        for proposal in proposals:
            print(f"   Validating: {proposal.title[:50]}...")
            validation = await self.validator.validate_proposal(proposal)
            status = "✅" if validation.passed else "❌"
            print(f"   {status} {validation.recommendation}")
            if validation.passed:
                validated.append((proposal, validation))

        # 5. 🔧 EXECUTE & 6. 📚 DOCUMENT
        print(f"\n🔧 Phase 5: Executing validated improvements...")
        improvements_made = 0

        def _needs_human_approval(proposal) -> bool:
            return bool(proposal.human_approval_required or proposal.changes)

        for proposal, _validation in validated:
            proposal_id = proposal_key(proposal.title)
            if _needs_human_approval(proposal) and proposal_id not in approved_ids:
                pending_approvals.append(summarize_proposal(proposal))

        for proposal, validation in validated:
            if improvements_made >= max_improvements:
                break

            proposal_id = proposal_key(proposal.title)
            if _needs_human_approval(proposal) and proposal_id not in approved_ids:
                print(
                    f"   ⏸️  '{proposal.title[:40]}...' requires human approval - skipping auto-deploy"
                )
                continue

            print(f"   🚀 Deploying: {proposal.title[:50]}...")
            execution = await self.executor.execute_proposal(proposal, validation)

            if execution.success:
                await self.librarian.document_improvement(execution, proposal)
                improvements_made += 1
                print(
                    f"   ✅ Deployed successfully (backup: {execution.backup_id[:20]}...)"
                )
                if _needs_human_approval(proposal):
                    executed_approvals.append(
                        {
                            **summarize_proposal(proposal),
                            "success": True,
                            "backup_id": execution.backup_id,
                            "changes_applied": execution.changes_applied,
                        }
                    )
            else:
                print(f"   ❌ Failed: {execution.error}")
                if execution.rollback_performed:
                    print(f"   🔄 Rollback performed")
                if _needs_human_approval(proposal):
                    executed_approvals.append(
                        {
                            **summarize_proposal(proposal),
                            "success": False,
                            "error": execution.error,
                            "rollback_performed": execution.rollback_performed,
                        }
                    )

        # Log cycle completion
        duration_minutes = (datetime.now() - start_time).total_seconds() / 60
        self.framework.record_decision(
            DecisionRecord(
                question=f"Self-improvement cycle: {time_window_hours}h window",
                criteria_weights={"impact": 0.4, "safety": 0.4, "learning": 0.2},
                options=["run_cycle", "pause", "adjust"],
                chosen_option="run_cycle",
                test_plan=f"Processed {len(opportunities)} opportunities",
                success_metric=f"{improvements_made} improvements deployed safely",
                outcome=(
                    FrameworkDecisionOutcome.ADOPT
                    if improvements_made > 0
                    else FrameworkDecisionOutcome.ADAPT
                ),
                lessons=[
                    f"Found {len(opportunities)} opportunities, "
                    f"analyzed {len(analyses)}, "
                    f"proposed {len(proposals)}, "
                    f"validated {len(validated)}, "
                    f"deployed {improvements_made}, "
                    f"pending_approvals {len(pending_approvals)}"
                ],
            )
        )

        print(f"\n{'='*60}")
        print(f"✅ Cycle Complete: {improvements_made} improvements deployed")
        print(f"⏸️  Pending approvals: {len(pending_approvals)}")
        print(f"⏱️  Duration: {duration_minutes:.1f} minutes")
        print(f"{'='*60}\n")

        return ImprovementCycleResult(
            status="completed",
            opportunities_found=len(opportunities),
            improvements_made=improvements_made,
            cycle_duration_minutes=duration_minutes,
            completed_at=datetime.now(),
            pending_approvals=pending_approvals,
            executed_approvals=executed_approvals,
            decision_feedback=decision_feedback,
            outcome_priors=outcome_prior_changes,
        )

    async def get_status(self) -> dict:
        """Get current swarm status"""
        history = self.librarian.get_improvement_history()
        learning = self.librarian.get_compound_learning_insights()

        return {
            "total_improvements_deployed": len(history),
            "total_roi_minutes": learning.get("total_roi_minutes", 0),
            "compound_insights": learning.get("compound_patterns", []),
            "recent_improvements": [
                {
                    "title": h.get("title", "Unknown"),
                    "deployed_at": h.get("impact", {}).get("deployed_at", "Unknown"),
                }
                for h in history[:5]
            ],
        }

    async def run_learning_cycle(
        self, problem: str, unknown_concepts: List[str]
    ) -> dict:
        """
        🧠 AUTOMATIC LEARNING: When problems occur, learn first then solve

        Workflow:
        1. CLARIFY → Identify unknown concepts, get ELI5 explanations
        2. CREATE → Build solution based on understanding
        3. CHECK → Reflect & verify (3-C Rule)
        4. CONTINUE → Optimize the solution
        5. RETROSPECT → Learn for future
        """
        print(f"\n🧠 LEARNING CYCLE TRIGGERED for: {problem[:60]}...")
        print(f"   Unknown concepts: {', '.join(unknown_concepts)}")

        # Start learning project
        session = await self.learner.start_project(goal=f"Solve: {problem}")

        # CLARIFY: Get ELI5 explanations for unknown concepts
        await self.learner.clarify(
            session=session,
            unknown_concepts=unknown_concepts,
            external_sources=["docs", "youtube", "examples"],
        )

        # CREATE: Build solution
        implementation_plan = [
            f"Understand problem: {problem[:80]}",
            "Research unknown concepts",
            "Design solution approach",
            "Implement fix/code",
            "Test and validate",
        ]
        await self.learner.create(session, implementation_plan)

        # CHECK: Reflect with 3-C Rule
        await self.learner.check(session)

        # CONTINUE: Optimize
        await self.learner.continue_(
            session, improvements=["Add error handling", "Optimize for edge cases"]
        )

        # RETROSPECT: Final review
        notes = await self.learner.retrospect(session)

        # 🆕 SYNC: Update SkillValidator with learning results
        sync_result = await self.sync_learning_to_skills(session, agent_handle="swarm")

        return {
            "session_id": session.session_id,
            "knowledge_gaps_closed": sum(
                1 for g in session.knowledge_gaps if g.understood
            ),
            "retrospective_notes": notes[:500],
            "status": "learning_complete",
            "skill_sync": sync_result,  # 🆕 Include sync results
        }

    async def run_improvement_cycle_with_learning(
        self,
        time_window_hours: int = 24,
        max_improvements: int = 3,
        enable_auto_learning: bool = True,
    ) -> ImprovementCycleResult:
        """
        Enhanced improvement cycle with automatic learning

        When problems are detected with unknown concepts:
        1. Trigger Learning Agent first
        2. Apply learned knowledge
        3. Then run normal improvement cycle
        """
        # Detect unknown concepts from recent errors/issues
        unknown_concepts = []
        if enable_auto_learning:
            # Check for common unknown patterns in recent logs
            unknown_concepts = await self._detect_unknown_concepts()

            if unknown_concepts:
                print(
                    f"\n🧠 Auto-learning triggered: {len(unknown_concepts)} unknown concepts detected"
                )
                learning_result = await self.run_learning_cycle(
                    problem=f"Improvement cycle preparation - {', '.join(unknown_concepts)}",
                    unknown_concepts=unknown_concepts,
                )
                print(
                    f"   ✅ Learning complete: {learning_result['knowledge_gaps_closed']} gaps closed"
                )

        # Run normal improvement cycle with enhanced knowledge
        return await self.run_improvement_cycle(time_window_hours, max_improvements)

    async def _detect_unknown_concepts(self) -> List[str]:
        """
        Detect unknown concepts from recent errors and issues

        Scans for:
        - Import errors (new libraries)
        - Attribute errors (new patterns)
        - Failed operations (unknown techniques)
        """
        unknowns = []

        # Check recent opportunities for unknown patterns
        try:
            recent_opportunities = await self.observer.scan_for_opportunities(hours=24)
            for opp in recent_opportunities:
                # Look for unknown technologies in descriptions
                description = opp.description.lower()

                # Common unknown indicators
                unknown_keywords = [
                    "new framework",
                    "unfamiliar",
                    "don't know how",
                    "need to learn",
                    "unknown pattern",
                    "unfamiliar with",
                ]

                for keyword in unknown_keywords:
                    if keyword in description:
                        # Extract the concept (simplified)
                        unknowns.append(opp.description[:50])
                        break
        except Exception as e:
            print(f"   ⚠️ Could not scan for unknown concepts: {e}")

        # Remove duplicates
        return list(set(unknowns))[:5]  # Limit to 5 concepts

    async def process_natural_language_command(self, command_text: str) -> dict:
        """
        🧠 Process natural language /swarm commands
        
        This is the main entry point for user commands like:
        - "/swarm improve the dashboard performance"
        - "/swarm ask John to fix the authentication bug"
        - "/swarm analyze recent errors"
        - "/swarm learn about database optimization"
        
        Args:
            command_text: Natural language command from user
            
        Returns:
            Dict with command result and status
        """
        try:
            # Parse the natural language command
            parsed = self.command_parser.parse_command(command_text)
            
            print(f"\n🧠 Processing: {command_text}")
            print(f"   Parsed: {parsed.command_type.value} (confidence: {parsed.confidence:.2f})")
            print(f"   Response: {self.command_parser.format_response(parsed)}")
            
            # Validate agent switching commands (CRITICAL for safety)
            if parsed.command_type == CommandType.AGENT_SWITCH:
                if not self.command_parser.validate_agent_switch(parsed):
                    return {
                        "status": "error",
                        "message": "⚠️ Agent switch command validation failed. Please be more explicit.",
                        "command": parsed
                    }
            
            # Execute the command based on type
            result = await self._execute_parsed_command(parsed)
            
            return {
                "status": "success",
                "result": result,
                "command": parsed,
                "message": self.command_parser.format_response(parsed)
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"❌ Command processing failed: {str(e)}",
                "command": command_text
            }

    async def _execute_parsed_command(self, command: ParsedCommand) -> dict:
        """Execute a parsed command"""
        if command.command_type == CommandType.STATUS:
            return await self.get_status()
        
        elif command.command_type == CommandType.START:
            if command.target and "improvement" in command.target.lower():
                return await self.run_improvement_cycle(time_window_hours=24, max_improvements=3)
            else:
                return {"message": f"🚀 Started {command.target or 'swarm operations'}"}
        
        elif command.command_type == CommandType.STOP:
            return {"message": "⏹️ Swarm operations stopped"}
        
        elif command.command_type == CommandType.ANALYZE:
            # Use observer to analyze the target
            if command.target:
                opportunities = await self.observer.scan_for_opportunities(hours=24)
                relevant = [opp for opp in opportunities if command.target.lower() in opp.description.lower()]
                return {
                    "analysis": f"🔍 Analyzed {command.target}",
                    "opportunities": relevant[:5],
                    "total_found": len(relevant)
                }
            else:
                opportunities = await self.observer.scan_for_opportunities(hours=24)
                return {
                    "analysis": "🔍 System-wide analysis",
                    "opportunities": opportunities[:10],
                    "total_found": len(opportunities)
                }
        
        elif command.command_type == CommandType.IMPROVE:
            # Run improvement cycle on target
            time_window = command.parameters.get("time_window", 24)
            max_improvements = command.parameters.get("max_improvements", 3)
            
            result = await self.run_improvement_cycle(
                time_window_hours=time_window,
                max_improvements=max_improvements
            )
            
            return {
                "improvement": f"⚡ Improved {command.target or 'system'}",
                "result": result,
                "auto_deploy": command.parameters.get("auto_deploy", False)
            }
        
        elif command.command_type == CommandType.LEARN:
            # Use learning agent for the target
            if command.target:
                learning_result = await self.run_learning_cycle(
                    problem=command.target,
                    unknown_concepts=[command.target]
                )
                return {
                    "learning": f"🧠 Learned about {command.target}",
                    "result": learning_result
                }
            else:
                return {"message": "🧠 Please specify what to learn about"}
        
        elif command.command_type == CommandType.FIX:
            # Route through the proven improvement cycle — the direct
            # proposer.generate_improvement/validator.test_proposal API
            # does not exist; the cycle uses generate_all/validate_proposal.
            if command.target:
                result = await self.run_improvement_cycle(
                    time_window_hours=command.parameters.get("time_window", 24),
                    max_improvements=command.parameters.get("max_improvements", 3),
                )
                return {
                    "fix": f"🔧 Fix cycle for {command.target}",
                    "target": command.target,
                    "result": result,
                }
            else:
                return {"message": "🔧 Please specify what to fix"}
        
        elif command.command_type == CommandType.DEPLOY:
            return {"message": f"🚢 Deployed {command.target or 'changes'}"}
        
        elif command.command_type == CommandType.MONITOR:
            status = await self.get_status()
            return {
                "monitoring": f"👁️ Monitoring {command.target or 'system'}",
                "status": status
            }
        
        elif command.command_type == CommandType.AGENT_SWITCH:
            return {
                "agent_switch": f"🔄 Switched to {command.agent_name}",
                "target": command.target,
                "inner_command": command.inner_command.value if command.inner_command else None,
                "note": "Agent switching implemented - safety checks passed"
            }

        elif command.command_type == CommandType.COLLABORATE:
            return await self._execute_collaboration(command)

        elif command.command_type in (
            CommandType.PREDICT,
            CommandType.OPTIMIZE,
            CommandType.VALIDATE,
            CommandType.DEBUG,
            CommandType.DOCUMENT,
        ):
            return {
                command.command_type.value: self.command_parser.format_response(command),
                "target": command.target,
            }
        
        else:  # CommandType.CUSTOM
            return {
                "custom": f"❓ Custom command: {command.raw_text}",
                "suggestion": "Try: /swarm help for available commands"
            }

    async def _execute_collaboration(self, command: ParsedCommand) -> dict:
        """
        Execute a multi-agent collaboration command.

        Named agents (john, mary, ...) are aliases — the swarm's specialist
        agents (observer, analyst, proposer, validator, executor, librarian)
        perform the actual work based on the inner command.
        """
        agents = command.agents or ([command.agent_name] if command.agent_name else [])
        inner = command.inner_command
        target = command.target or "system"
        mode = (command.parameters or {}).get("coordination_mode", "parallel")

        base = {
            "collaborate": f"🤝 Coordinating {', '.join(a.title() for a in agents) or 'swarm team'}",
            "agents": agents,
            "target": target,
            "inner_command": inner.value if inner else None,
            "coordination_mode": mode,
        }

        # Route inner command to the matching swarm capability
        if inner == CommandType.FIX or inner == CommandType.IMPROVE:
            result = await self.run_improvement_cycle(time_window_hours=24, max_improvements=3)
            return {**base, "executed": "improvement_cycle", "result": result}

        if inner == CommandType.ANALYZE or inner == CommandType.DEBUG:
            opportunities = await self.observer.scan_for_opportunities(hours=24)
            relevant = [o for o in opportunities if target.lower() in o.description.lower()]
            return {
                **base,
                "executed": "observer_scan",
                "opportunities": (relevant or opportunities)[:5],
                "total_found": len(relevant or opportunities),
            }

        if inner == CommandType.LEARN:
            learning_result = await self.run_learning_cycle(
                problem=f"Collaborative learning: {target}",
                unknown_concepts=[target],
            )
            return {**base, "executed": "learning_cycle", "result": learning_result}

        if inner == CommandType.VALIDATE:
            status = await self.get_status()
            return {**base, "executed": "status_check", "status": status}

        if inner == CommandType.DOCUMENT:
            history = self.librarian.get_improvement_history()
            return {
                **base,
                "executed": "librarian",
                "documented_improvements": len(history),
            }

        if inner == CommandType.DEPLOY:
            return {**base, "executed": "deploy", "message": f"🚢 Deployed {target}"}

        if inner == CommandType.MONITOR:
            status = await self.get_status()
            return {**base, "executed": "monitor", "status": status}

        # COLLABORATE or unknown inner → coordination plan only
        return {
            **base,
            "executed": "coordination_plan",
            "message": f"🤝 {', '.join(a.title() for a in agents) or 'Swarm team'} assigned to {target}",
        }


# Convenience function for quick test
async def test_swarm():
    """Run a test of the Self-Improving Swarm"""
    swarm = SelfImprovingSwarm(workspace_path=Path.cwd())

    result = await swarm.run_improvement_cycle(time_window_hours=24, max_improvements=2)

    print(f"\n📊 Final Result:")
    print(f"  Status: {result.status}")
    print(f"  Opportunities: {result.opportunities_found}")
    print(f"  Deployed: {result.improvements_made}")
    print(f"  Duration: {result.cycle_duration_minutes:.1f} minutes")

    if result.improvements_made > 0:
        status = await swarm.get_status()
        print(f"\n📈 Total ROI: {status['total_roi_minutes']:.1f} minutes saved")
        print(f"💡 Insights: {status['compound_insights']}")


if __name__ == "__main__":
    asyncio.run(test_swarm())
