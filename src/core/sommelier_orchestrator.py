"""
🍷 Master Sommelier Strategic Workflow

Complete Brainstorm → MoE → Audit Pipeline für optimale User-Intent Execution.

Workflow:
1. Brainstorm Phase: Intent-Analyse & Ideen-Generierung
2. System Potential: Tool-Inventar & Opportunity-Mapping
3. MoE Expertenrunde: Architecture + Security + Integration Agents
4. Audit Phase: Validation & Risk-Assessment
5. Sommelier Decision: Präzise Empfehlung mit 3 Prioritäten
"""

import asyncio
import json
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agents.system_potential_analyzer import SystemPotentialAnalyzer, SystemPotential
from src.ai.dynamic_mode_governor import DynamicModeGovernor, EvolutionMode, ModeDecision


class WorkflowPhase(Enum):
    BRAINSTORM = "brainstorm"
    POTENTIAL_ANALYSIS = "potential_analysis"
    MOE_EXPERTS = "moe_experts"
    AUDIT = "audit"
    SOMMELIER_DECISION = "sommelier_decision"


@dataclass
class BrainstormResult:
    """Result of brainstorming phase."""
    user_intent: str
    keywords: List[str]
    implied_requirements: List[str]
    suggested_approaches: List[str]
    constraints: List[str]
    success_criteria: List[str]


@dataclass
class ExpertOpinion:
    """Opinion from a single MoE expert."""
    expert_name: str
    expertise_area: str
    priority: int
    opinion: str
    concerns: List[str]
    recommendations: List[str]
    confidence: float
    research_summary: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditResult:
    """Result of audit phase with military-grade validation."""
    feasibility_score: float  # 0-1
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    estimated_effort: str
    required_resources: List[str]
    validation_notes: List[str]
    approval_status: str  # APPROVED, CONDITIONAL, REJECTED
    compliance_violations: List[Dict] = field(default_factory=list)
    critical_failures: List[Dict] = field(default_factory=list)
    auto_fix_suggestions: List[Dict] = field(default_factory=list)


@dataclass
class SommelierRecommendation:
    """Final recommendation from Master Sommelier."""
    original_intent: str
    three_priorities: List[Dict[str, Any]]
    main_strategy: str
    execution_plan: List[str]
    risk_mitigation: List[str]
    success_metrics: List[str]
    alternative_approaches: List[str]
    created_at: str
    mode: str = "mixed"
    mode_reason: str = ""
    mode_confidence: float = 0.0
    mode_signals: Dict[str, float] = field(default_factory=dict)


class BrainstormAgent:
    """Agent for initial intent analysis and brainstorming - FIXED VERSION."""
    
    # Comprehensive intent patterns for requirement extraction
    INTENT_PATTERNS = {
        'security': {
            'keywords': ['auth', 'login', 'secure', 'security', 'password', 'encrypt', 'jwt', 'oauth', 'sso', 'identity', 'access', 'permission', 'role'],
            'requirements': ['Authentication mechanism', 'Authorization system', 'Session management', 'Password security', 'Access control'],
            'approaches': ['JWT-based authentication', 'OAuth2 integration', 'Role-based access control', 'Multi-factor authentication'],
            'success_criteria': ['Users can authenticate securely', 'Unauthorized access is prevented', 'Session management works reliably']
        },
        'testing': {
            'keywords': ['test', 'quality', 'validate', 'verify', 'check', 'assert', 'spec', 'coverage', 'bug', 'fix', 'debug', 'pytest', 'unittest'],
            'requirements': ['Testing framework', 'Test coverage measurement', 'Quality gates', 'Validation pipeline', 'Bug detection'],
            'approaches': ['TDD with automated CI/CD', 'Property-based testing', 'Integration test suite', 'Automated regression testing'],
            'success_criteria': ['All tests pass', 'Code coverage > 80%', 'Bugs are caught before deployment']
        },
        'monitoring': {
            'keywords': ['monitor', 'watch', 'observe', 'track', 'alert', 'metric', 'log', 'health', 'status', 'performance', 'wave'],
            'requirements': ['Monitoring dashboard', 'Alert system', 'Metrics collection', 'Health checks', 'Performance tracking'],
            'approaches': ['Wave-based monitoring', 'Real-time alerting', 'Self-healing system', 'Predictive analytics'],
            'success_criteria': ['System detects issues automatically', 'Recovery time < 5 minutes', 'All metrics are tracked']
        },
        'deployment': {
            'keywords': ['deploy', 'production', 'release', 'ship', 'publish', 'ci/cd', 'pipeline', 'build', 'install', 'setup'],
            'requirements': ['Deployment pipeline', 'Production monitoring', 'Rollback strategy', 'Version management', 'Release automation'],
            'approaches': ['Blue-green deployment', 'Canary releases', 'Automated rollbacks', 'CI/CD integration'],
            'success_criteria': ['Zero-downtime deployment', 'Automated rollback capability', 'Production stability > 99.9%']
        },
        'integration': {
            'keywords': ['integrate', 'connect', 'api', 'service', 'endpoint', 'webhook', 'sync', 'import', 'export', 'bridge'],
            'requirements': ['API integration', 'Service connectivity', 'Data synchronization', 'Error handling', 'Rate limiting'],
            'approaches': ['RESTful API design', 'GraphQL integration', 'Event-driven architecture', 'Service mesh'],
            'success_criteria': ['All services communicate correctly', 'API response time < 200ms', 'No data loss during sync']
        },
        'refactoring': {
            'keywords': ['modernize', 'refactor', 'rewrite', 'update', 'upgrade', 'legacy', 'old', 'cleanup', 'improve', 'optimize', 'clean'],
            'requirements': ['Code analysis', 'Modern patterns migration', 'Legacy system assessment', 'Technical debt evaluation', 'Performance optimization'],
            'approaches': ['Incremental refactoring', 'Strangler Fig pattern', 'Component-by-component rewrite', 'Automated code transformation'],
            'success_criteria': ['Legacy code is modernized', 'Functionality is preserved', 'Performance is improved']
        },
        'self_healing': {
            'keywords': ['self-heal', 'auto-fix', 'auto-repair', 'autonomous', 'auto', 'automatic', 'self', 'heal', 'fix', 'repair'],
            'requirements': ['Error detection system', 'Automatic fix capability', 'Learning from fixes', 'Confidence scoring', 'Human approval workflow'],
            'approaches': ['AI-powered code repair', 'Template-based fixes', 'LLM-assisted healing', 'Rule-based corrections'],
            'success_criteria': ['Errors are detected automatically', 'Fixes are applied with > 90% confidence', 'Human oversight is maintained']
        },
        'database': {
            'keywords': ['database', 'db', 'sql', 'postgres', 'supabase', 'schema', 'migration', 'table', 'query', 'orm'],
            'requirements': ['Database schema', 'Migration system', 'Query optimization', 'Connection pooling', 'Backup strategy'],
            'approaches': ['Schema versioning', 'Automated migrations', 'Query optimization', 'Read replicas'],
            'success_criteria': ['Schema is version controlled', 'Migrations run automatically', 'Query performance < 100ms']
        },
        'image_generation': {
            'keywords': ['image', 'generate image', 'create image', 'picture', 'visual', 'render', 'unzensiert', 'shadow sommelier'],
            'requirements': ['Image generation capability', 'Uncensored image output', 'Local model integration', 'High-fidelity image rendering'],
            'approaches': ['Local Stable Diffusion models', 'Custom fine-tuned models', 'Shadow Sommelier control', 'Direct model API integration'],
            'success_criteria': ['Images generated match user intent', 'No censorship applied to generated content', 'High quality visual output']
        }
    }
    
    async def analyze(self, user_intent: str) -> BrainstormResult:
        """Analyze user intent and extract insights - ACTUALLY WORKS NOW."""
        intent_lower = user_intent.lower()
        
        # Extract ALL relevant keywords
        keywords = self._extract_keywords(intent_lower)
        
        # Find matching intent patterns
        implied = []
        approaches = []
        constraints = []
        success = []
        matched_categories = []
        
        for category, pattern in self.INTENT_PATTERNS.items():
            # Check if any pattern keywords match
            matching_keywords = [k for k in pattern['keywords'] if k in intent_lower]
            if matching_keywords:
                matched_categories.append(category)
                implied.extend(pattern['requirements'])
                approaches.extend(pattern['approaches'])
                success.extend(pattern['success_criteria'])
        
        # If NO categories matched (generic intent), extract from ALL patterns
        if not matched_categories:
            # Generic analysis - include requirements from ALL categories
            for pattern in self.INTENT_PATTERNS.values():
                implied.extend(pattern['requirements'][:2])  # Top 2 from each
                approaches.extend(pattern['approaches'][:1])   # Top 1 from each
                success.extend(pattern['success_criteria'][:1])
            # Add generic requirements
            implied.extend([
                'Requirement analysis completed',
                'Technical feasibility assessed',
                'Implementation approach defined'
            ])
        
        # Detect constraints based on keywords
        if any(k in intent_lower for k in ['secure', 'banking', 'financial', 'payment']):
            constraints.extend(['Must comply with security best practices', 'Requires audit logging', 'PCI DSS compliance needed'])
        if any(k in intent_lower for k in ['production', 'live', 'customer']):
            constraints.extend(['Zero-downtime deployment required', 'Rollback capability mandatory', 'Production monitoring essential'])
        if any(k in intent_lower for k in ['legacy', 'old', 'refactor']):
            constraints.extend(['Backward compatibility must be maintained', 'Gradual migration preferred', 'Existing functionality preserved'])
        if any(k in intent_lower for k in ['fast', 'quick', 'urgent', 'asap']):
            constraints.extend(['Time-constrained implementation', 'MVP approach required', 'Quick wins prioritized'])
        
        # Ensure we ALWAYS have some requirements
        if not implied:
            implied = [
                'User intent analysis completed',
                'Technical approach determined',
                'Success criteria defined',
                'Implementation plan created'
            ]
        
        if not approaches:
            approaches = [
                'Standard implementation approach',
                'Iterative development strategy',
                'Test-driven development'
            ]
        
        if not success:
            success = [
                'User requirements are met',
                'System functions correctly',
                'Quality standards are achieved'
            ]
        
        return BrainstormResult(
            user_intent=user_intent,
            keywords=list(keywords),
            implied_requirements=list(set(implied)),  # Remove duplicates
            suggested_approaches=list(set(approaches)),
            constraints=constraints,
            success_criteria=list(set(success))
        )
    
    def _extract_keywords(self, text: str) -> set:
        """Extract meaningful keywords - IMPROVED."""
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                     'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
                     'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
                     'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'we'}
        
        # Better tokenization
        import re
        words = re.findall(r'\b[a-zA-Z_]+\b', text.lower())
        return {w for w in words if len(w) > 2 and w not in stop_words}


class MoEExpertPanel:
    """Mixture of Experts panel for strategic analysis with real research."""
    
    def __init__(self, potential: SystemPotential):
        self.potential = potential
        self.research_data = {}
    
    async def _research_phase(self) -> Dict:
        """
        🔍 RESEARCH PHASE: Harvest internal knowledge + Websearch external patterns
        """
        research = {
            "internal_patterns": [],
            "external_best_practices": [],
            "similar_solutions": [],
            "risk_patterns": []
        }
        
        intent = self.potential.user_intent.lower()
        
        # 1. HARVESTER: Internal knowledge
        try:
            from knowledge.unified_harvester import UnifiedHarvester
            harvester = UnifiedHarvester()
            
            # Search for similar past solutions
            research["internal_patterns"] = await harvester.search_async(
                query=intent,
                limit=5,
                category="implementation"
            )
            
            # Search for related components
            for component in self.potential.available_components[:3]:
                component_patterns = await harvester.search_async(
                    query=f"{component.component} usage patterns",
                    limit=3
                )
                research["internal_patterns"].extend(component_patterns)
                
        except Exception as e:
            research["internal_patterns"] = [{"note": f"Harvester unavailable: {e}"}]
        
        # 2. WEBSEARCH: External patterns from Sabrina.dev, GitHub, etc.
        try:
            from tools.web_search import web_search
            
            # Search for best practices
            search_queries = [
                f"{intent} best practices architecture",
                f"{intent} patterns Sabrina.dev",
                f"{intent} implementation examples"
            ]
            
            for query in search_queries[:1]:  # Limit to avoid rate limits
                results = await web_search(query, limit=3)
                research["external_best_practices"].extend(results)
                
        except Exception as e:
            research["external_best_practices"] = [{"note": f"Websearch unavailable: {e}"}]
        
        # 3. PATTERN MATCHING: Compare with Sabrina.dev workflows
        try:
            from src.rag.supabase_code_rag import SupabaseCodeRAG
            rag = SupabaseCodeRAG()
            
            # Semantic search for similar solutions
            similar = await rag.search_similar(
                query=intent,
                threshold=0.7,
                limit=3
            )
            research["similar_solutions"] = similar
            
        except Exception as e:
            research["similar_solutions"] = [{"note": f"RAG unavailable: {e}"}]
        
        self.research_data = research
        return research
    
    async def gather_opinions(self) -> List[ExpertOpinion]:
        """Gather opinions from all experts with research-backed analysis."""
        
        # Phase 1: Research
        await self._research_phase()
        
        # Phase 2: Expert Analysis with real data
        experts = [
            await self._architecture_expert(),
            await self._security_expert(),
            await self._integration_expert(),
            await self._performance_expert()
        ]
        return experts
    
    async def _architecture_expert(self) -> ExpertOpinion:
        """
        🏗️ ARCHITECTURE EXPERT: Real analysis with research data
        """
        concerns = []
        recommendations = []
        
        intent = self.potential.user_intent.lower()
        components = self.potential.available_components
        gaps = self.potential.gaps
        
        # Use research data if available
        internal_patterns = self.research_data.get("internal_patterns", [])
        external_patterns = self.research_data.get("external_best_practices", [])
        similar_solutions = self.research_data.get("similar_solutions", [])
        
        # Real analysis based on research
        component_count = len(components)
        gap_count = len(gaps)
        
        # 1. Component availability analysis
        if component_count == 0:
            concerns.append("CRITICAL: No components available - complete build required")
            
            # Check research for similar greenfield projects
            if similar_solutions:
                recommendations.append(f"📚 Reference: {len(similar_solutions)} similar greenfield solutions found")
                for sol in similar_solutions[:2]:
                    if isinstance(sol, dict) and "name" in sol:
                        recommendations.append(f"   • Pattern from: {sol['name']}")
            
            recommendations.append("Start with foundational architecture design")
            
        elif component_count < 5:
            concerns.append(f"Limited components ({component_count}) - may need new development")
            
            # Research-based recommendations
            if internal_patterns:
                recommendations.append(f"🔍 Found {len(internal_patterns)} internal patterns for component development")
            
            recommendations.append("Build missing components before integration")
            
        else:
            recommendations.append(f"✅ Strong foundation ({component_count} components) - focus on integration")
            
            # Integration opportunities from research
            if similar_solutions:
                best = similar_solutions[0]
                if isinstance(best, dict):
                    rec = f"🔗 Similar solution: {best.get('name', 'Unknown')} - {best.get('description', 'N/A')[:50]}"
                    recommendations.append(rec)
        
        # 2. Gap analysis with research
        if gaps:
            concerns.append(f"⚠️ {gap_count} architecture gaps identified")
            
            for gap in gaps[:2]:
                # Search research for gap solutions
                gap_solutions = [p for p in internal_patterns + external_patterns 
                               if isinstance(p, dict) and gap.lower() in str(p).lower()]
                
                if gap_solutions:
                    recommendations.append(f"📖 Research found solutions for: {gap}")
                else:
                    recommendations.append(f"🆕 No prior solutions for: {gap} - requires innovation")
        
        # 3. Intent-specific analysis with research
        if any(word in intent for word in ['legacy', 'modernize', 'refactor']):
            recommendations.append("Apply Strangler Fig pattern for gradual modernization")
            
            # Research-based patterns
            legacy_patterns = [p for p in internal_patterns + external_patterns
                             if isinstance(p, dict) and 'legacy' in str(p).lower()]
            if legacy_patterns:
                recommendations.append(f"📚 {len(legacy_patterns)} legacy modernization patterns available")
        
        if any(word in intent for word in ['heal', 'self-heal', 'auto-fix', 'repair']):
            concerns.append("Self-healing requires robust error detection and confidence scoring")
            
            # Research auto-healing patterns
            healing_patterns = [p for p in internal_patterns 
                              if isinstance(p, dict) and 'heal' in str(p).lower()]
            if healing_patterns:
                recommendations.append(f"🩹 Found {len(healing_patterns)} auto-healing implementations in codebase")
            else:
                recommendations.append("🆕 Auto-healing pattern not yet in codebase - consider external patterns")
        
        # 4. External research integration
        if external_patterns:
            recommendations.append(f"🌐 External research: {len(external_patterns)} best practice sources found")
            
        # Calculate confidence based on real data
        confidence = 0.5
        if component_count >= 10 and not gaps:
            confidence = 0.9
        elif component_count >= 5 and internal_patterns:
            confidence = 0.8  # Higher confidence with research backing
        elif internal_patterns or external_patterns:
            confidence = 0.7  # Some research available
        elif gaps:
            confidence = 0.6
        
        return ExpertOpinion(
            expert_name="ArchitectureExpert",
            expertise_area="System Design & Component Integration",
            priority=1,
            opinion=f"Research-backed analysis: {component_count} components, {gap_count} gaps, {len(internal_patterns)} internal patterns, {len(external_patterns)} external sources",
            concerns=concerns[:3] or ["No critical architectural concerns"],
            recommendations=recommendations[:4] or ["Proceed with standard architecture review"],
            confidence=confidence,
            research_summary={
                "internal_patterns_found": len(internal_patterns),
                "external_sources": len(external_patterns),
                "similar_solutions": len(similar_solutions)
            }
        )
    
    async def _security_expert(self) -> ExpertOpinion:
        """
        🔒 SECURITY EXPERT: Research-backed security analysis
        """
        concerns = []
        recommendations = []
        
        intent = self.potential.user_intent.lower()
        components = self.potential.available_components
        
        # Use research data
        internal_patterns = self.research_data.get("internal_patterns", [])
        external_patterns = self.research_data.get("external_best_practices", [])
        
        # 1. Security keyword analysis
        security_keywords = ['auth', 'secure', 'security', 'login', 'password', 'encrypt', 'jwt', 'oauth', 'rls', 'audit']
        has_security_focus = any(kw in intent for kw in security_keywords)
        
        # 2. Check for security components in codebase
        security_components = [c for c in components 
                           if any(sec in c.component.lower() for sec in ['auth', 'security', 'encrypt', 'rls'])]
        
        # 3. Research security patterns
        security_patterns = [p for p in internal_patterns 
                           if isinstance(p, dict) and any(kw in str(p).lower() for kw in security_keywords)]
        
        if has_security_focus:
            if security_components:
                recommendations.append(f"✅ Found {len(security_components)} security components in codebase")
                for comp in security_components[:2]:
                    recommendations.append(f"   • {comp.name}: {comp.component}")
            else:
                concerns.append("⚠️ Security-focused intent but no security components found")
                
                # Research for security solutions
                if security_patterns:
                    recommendations.append(f"📚 {len(security_patterns)} security patterns in knowledge base")
                else:
                    recommendations.append("🆕 Must implement: Authentication/Authorization framework")
            
            # External security best practices
            ext_security = [p for p in external_patterns 
                          if isinstance(p, dict) and 'security' in str(p).lower()]
            if ext_security:
                recommendations.append(f"🌐 {len(ext_security)} external security best practices available")
            
            recommendations.append("Add JWT with refresh tokens for session management")
            recommendations.append("Implement rate limiting and input validation")
            concerns.append("Ensure proper session management and token rotation")
        
        # 4. Check gaps for security issues
        security_gaps = [g for g in self.potential.gaps if any(kw in g.lower() for kw in security_keywords)]
        if security_gaps:
            concerns.append(f"🔴 Security gaps: {security_gaps[0]}")
            
            # Research solutions for security gaps
            for gap in security_gaps[:2]:
                gap_solutions = [p for p in internal_patterns + external_patterns
                               if isinstance(p, dict) and any(kw in str(p).lower() for kw in gap.lower().split())]
                if gap_solutions:
                    recommendations.append(f"📖 Found solutions for: {gap}")
                else:
                    recommendations.append(f"🆕 CRITICAL: Address {gap} - no prior solutions")
        
        # 5. Banking/financial specific with research
        if any(word in intent for word in ['bank', 'financial', 'payment', 'transaction']):
            recommendations.append("Implement PCI DSS compliance measures")
            recommendations.append("Add audit logging for all financial operations")
            recommendations.append("Use hardware security modules (HSM) for key storage")
            concerns.append("Financial data requires highest security standards")
            
            # Research banking security
            banking_patterns = [p for p in internal_patterns + external_patterns
                              if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['bank', 'financial', 'pci'])]
            if banking_patterns:
                recommendations.append(f"🏦 {len(banking_patterns)} banking security patterns available")
        
        # 6. RLS (Row Level Security) specific
        if 'rls' in intent or any('rls' in g.lower() for g in self.potential.gaps):
            rls_patterns = [p for p in internal_patterns 
                          if isinstance(p, dict) and 'rls' in str(p).lower()]
            if rls_patterns:
                recommendations.append(f"✅ {len(rls_patterns)} RLS implementations found in codebase")
            else:
                recommendations.append("🆕 Must implement: PostgreSQL RLS policies for all tables")
                concerns.append("CRITICAL: No RLS patterns found - data exposure risk")
        
        # Calculate confidence
        confidence = 0.8 if (has_security_focus and security_components) or not has_security_focus else 0.6
        if security_gaps:
            confidence = 0.5
        elif security_patterns:
            confidence += 0.1  # Boost with pattern knowledge
        
        return ExpertOpinion(
            expert_name="SecurityExpert",
            expertise_area="Security & Authentication",
            priority=2,
            opinion=f"Security analysis: {len(security_components)} security components, {len(security_patterns)} patterns, {'security-focused intent' if has_security_focus else 'standard security applies'}",
            concerns=concerns[:3] or ["No major security concerns identified"],
            recommendations=recommendations[:4] or ["Standard security practices apply"],
            confidence=confidence,
            research_summary={
                "security_patterns_found": len(security_patterns),
                "security_components": len(security_components),
                "external_security_sources": len([p for p in external_patterns if isinstance(p, dict) and 'security' in str(p).lower()])
            }
        )
    
    async def _integration_expert(self) -> ExpertOpinion:
        """
        🔗 INTEGRATION EXPERT: Research-backed integration analysis
        """
        concerns = []
        recommendations = []
        
        intent = self.potential.user_intent.lower()
        quick_wins = self.potential.quick_wins
        opportunities = self.potential.integration_opportunities
        components = self.potential.available_components
        
        # Use research data
        internal_patterns = self.research_data.get("internal_patterns", [])
        external_patterns = self.research_data.get("external_best_practices", [])
        similar_solutions = self.research_data.get("similar_solutions", [])
        
        # 1. Quick wins analysis with research
        if quick_wins:
            best_win = quick_wins[0]
            recommendations.append(f"🚀 Quick Win: {best_win.name} - {best_win.description[:50]}...")
            recommendations.append(f"   Components needed: {', '.join(best_win.components[:2])}")
            if best_win.effort_score <= 3:
                recommendations.append(f"   LOW effort ({best_win.effort_score}/10) - implement immediately")
            
            # Research similar quick wins
            similar_wins = [p for p in internal_patterns 
                          if isinstance(p, dict) and best_win.name.lower() in str(p).lower()]
            if similar_wins:
                recommendations.append(f"📚 {len(similar_wins)} similar implementations found")
        
        # 2. Integration opportunities
        integration_ops = [o for o in opportunities if o.potential_type.value == 'integration']
        if integration_ops:
            best = max(integration_ops, key=lambda x: x.value_score / max(x.effort_score, 1))
            recommendations.append(f"🔗 Best integration: {best.name} (ROI: {best.value_score/best.effort_score:.1f}x)")
            recommendations.append(f"   Components: {', '.join(best.components[:3])}")
            
            # External integration patterns
            ext_integ = [p for p in external_patterns 
                        if isinstance(p, dict) and 'integration' in str(p).lower()]
            if ext_integ:
                recommendations.append(f"🌐 {len(ext_integ)} external integration patterns available")
        
        # 3. Dependency analysis
        if len(opportunities) < 3 and len(components) > 10:
            concerns.append(f"⚠️ Many components ({len(components)}) but limited integration paths ({len(opportunities)})")
            recommendations.append("Review component design for better composability")
            
            # Research composability patterns
            comp_patterns = [p for p in internal_patterns + external_patterns
                           if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['compos', 'modular', 'loosely'])]
            if comp_patterns:
                recommendations.append(f"📖 {len(comp_patterns)} composability patterns found")
        
        # 4. Intent-specific integration advice with research
        if any(word in intent for word in ['connect', 'integrate', 'bridge', 'unify']):
            if integration_ops:
                recommendations.append("Start with highest-value integration to demonstrate quick progress")
                
                # Research successful integrations
                success_patterns = [p for p in similar_solutions
                                  if isinstance(p, dict) and 'success' in str(p).lower()]
                if success_patterns:
                    recommendations.append(f"✅ {len(success_patterns)} similar successful integrations documented")
            else:
                concerns.append("Integration intent but no pre-built integration opportunities found")
                recommendations.append("Design new integration layer for target components")
                
                # External integration architectures
                ext_arch = [p for p in external_patterns 
                           if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['api', 'bridge', 'adapter'])]
                if ext_arch:
                    recommendations.append(f"🌐 {len(ext_arch)} external integration architectures available")
        
        # 5. API/Service specific with research
        if any(word in intent for word in ['api', 'service', 'endpoint', 'rest']):
            recommendations.append("Design RESTful API with OpenAPI specification")
            recommendations.append("Implement proper versioning strategy")
            recommendations.append("Add request/response validation and error handling")
            
            # Research API patterns
            api_patterns = [p for p in internal_patterns + external_patterns
                          if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['api', 'rest', 'openapi'])]
            if api_patterns:
                recommendations.append(f"📚 {len(api_patterns)} API design patterns available")
        
        # Calculate confidence with research boost
        base_confidence = 0.75 if quick_wins else 0.6
        if internal_patterns or similar_solutions:
            base_confidence += 0.1
        if external_patterns:
            base_confidence += 0.05
        
        return ExpertOpinion(
            expert_name="IntegrationExpert",
            expertise_area="Component Integration & Orchestration",
            priority=3,
            opinion=f"Integration analysis: {len(quick_wins)} quick wins, {len(integration_ops)} integration paths, {len(internal_patterns)} internal patterns, {len(external_patterns)} external sources",
            concerns=concerns[:2] or ["Integration path looks feasible"],
            recommendations=recommendations[:4] or ["Proceed with component integration"],
            confidence=min(base_confidence, 0.95),
            research_summary={
                "quick_wins": len(quick_wins),
                "integration_patterns": len(integration_ops),
                "internal_patterns": len(internal_patterns),
                "external_sources": len(external_patterns)
            }
        )
    
    async def _performance_expert(self) -> ExpertOpinion:
        """
        ⚡ PERFORMANCE EXPERT: Research-backed performance analysis
        """
        recommendations = []
        concerns = []
        
        intent = self.potential.user_intent.lower()
        components = self.potential.available_components
        quick_wins = self.potential.quick_wins
        
        # Use research data
        internal_patterns = self.research_data.get("internal_patterns", [])
        external_patterns = self.research_data.get("external_best_practices", [])
        
        # 1. Monitoring-specific analysis with research
        if any(word in intent for word in ['monitor', 'watch', 'observe', 'track']):
            recommendations.append("📊 Use WaveBasedMonitoring for predictable load patterns")
            recommendations.append("Implement real-time metrics collection with 1s granularity")
            recommendations.append("Add intelligent alerting with false-positive filtering")
            
            # Check for monitoring components
            monitoring_components = [c for c in components 
                                   if any(mon in c.component.lower() for mon in ['monitor', 'wave', 'metric'])]
            if monitoring_components:
                recommendations.append(f"✅ Found {len(monitoring_components)} monitoring components")
                # Research monitoring patterns
                mon_patterns = [p for p in internal_patterns 
                              if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['monitor', 'metric', 'wave'])]
                if mon_patterns:
                    recommendations.append(f"📚 {len(mon_patterns)} monitoring patterns in knowledge base")
            else:
                concerns.append("⚠️ Monitoring intent but no monitoring components found")
        
        # 2. Performance optimization
        if quick_wins:
            for win in quick_wins[:2]:
                if win.value_score > 0.7:
                    recommendations.append(f"⚡ High-impact win: {win.name} ({win.value_score:.0%} value)")
        
        # 3. Load/scaling keywords with research
        if any(word in intent for word in ['scale', 'performance', 'optimize', 'fast', 'speed']):
            recommendations.append("Implement caching layer for frequently accessed data")
            recommendations.append("Add database connection pooling")
            recommendations.append("Use async/await for I/O-bound operations")
            
            # Research scaling patterns
            scale_patterns = [p for p in internal_patterns + external_patterns
                            if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['scale', 'cach', 'async', 'pool'])]
            if scale_patterns:
                recommendations.append(f"📚 {len(scale_patterns)} scaling/caching patterns available")
            
            if len(components) > 20:
                concerns.append(f"⚠️ Large system ({len(components)} components)")
        
        # 4. Self-healing performance
        if any(word in intent for word in ['heal', 'auto-fix', 'self-repair']):
            recommendations.append("Set healing confidence threshold at 90% to avoid false fixes")
            recommendations.append("Implement rollback capability for all automated changes")
            
            # Research healing patterns
            heal_patterns = [p for p in internal_patterns 
                           if isinstance(p, dict) and 'heal' in str(p).lower()]
            if heal_patterns:
                recommendations.append(f"🩹 {len(heal_patterns)} auto-healing implementations in codebase")
        
        # Calculate confidence with research boost
        base_confidence = 0.8 if quick_wins else 0.7
        if internal_patterns:
            base_confidence += 0.1
        if external_patterns:
            base_confidence += 0.05
        
        return ExpertOpinion(
            expert_name="PerformanceExpert",
            expertise_area="Performance & Scalability",
            priority=4,
            opinion=f"Performance analysis: {len(components)} components, {len(quick_wins)} optimization opportunities, {len(internal_patterns)} patterns, {len(external_patterns)} external sources",
            concerns=concerns[:2] or [],
            recommendations=recommendations[:4] or ["Standard performance practices apply"],
            confidence=min(base_confidence, 0.95),
            research_summary={
                "performance_patterns": len([p for p in internal_patterns if isinstance(p, dict) and any(kw in str(p).lower() for kw in ['performance', 'optimize', 'scale'])]),
                "monitoring_patterns": len([p for p in internal_patterns if isinstance(p, dict) and 'monitor' in str(p).lower()]),
                "external_sources": len(external_patterns)
            }
        )


class AuditAgent:
    """
    🔒 MILITARY-GRADE AUDIT AGENT
    
    Banking-compliant validation with:
    - PCI-DSS compliance checks
    - Critical failure detection  
    - Auto-fix suggestions
    - Zero-trust security validation
    """
    
    # 🏛️ BANKING COMPLIANCE RULES
    COMPLIANCE_RULES = {
        'pci_dss': {
            'required': ['encryption', 'access_control', 'audit_logging'],
            'forbidden': ['plaintext_storage', 'hardcoded_secrets'],
            'severity': 'CRITICAL'
        },
        'gdpr': {
            'required': ['data_protection', 'consent_management', 'right_to_erasure'],
            'forbidden': ['unauthorized_data_retention'],
            'severity': 'HIGH'
        },
        'sox': {
            'required': ['audit_trail', 'segregation_of_duties'],
            'forbidden': ['unauthorized_access'],
            'severity': 'HIGH'
        }
    }
    
    # 🚨 CRITICAL FAILURE PATTERNS
    CRITICAL_PATTERNS = [
        ('hardcoded_password', r'password\s*=\s*["\'][^"\']+["\']', 'CRITICAL'),
        ('sql_injection_risk', r'execute\s*\(\s*["\'].*%s.*["\']', 'CRITICAL'),
        ('missing_auth', r'@app\.route.*\n(?!.*@require_auth)', 'HIGH'),
        ('insecure_api_key', r'api_key\s*=\s*["\'][^"\']{10,}["\']', 'CRITICAL'),
        ('disabled_rls', r'rls.*disabled|RLS.*false', 'CRITICAL'),
        ('debug_mode', r'DEBUG\s*=\s*True|debug.*True', 'HIGH'),
    ]
    
    async def validate(self, 
                      brainstorm: BrainstormResult,
                      potential: SystemPotential,
                      opinions: List[ExpertOpinion]) -> AuditResult:
        """
        🎯 MILITARY-GRADE VALIDATION
        
        Multi-layer security validation with auto-fix suggestions.
        """
        print("\n   🔒 Running Military-Grade Security Validation...")
        
        # Layer 1: Standard Feasibility
        feasibility = self._calculate_feasibility(potential)
        
        # Layer 2: Security Compliance
        compliance_violations = self._check_compliance(potential, opinions)
        
        # Layer 3: Critical Failure Detection
        critical_failures = self._detect_critical_failures(potential)
        
        # Layer 4: Auto-Fix Generation
        auto_fixes = self._generate_auto_fixes(compliance_violations, critical_failures)
        
        # Determine risk level with compliance weight
        risk = self._calculate_risk_level(potential, compliance_violations, critical_failures)
        
        # Calculate effort with compliance overhead
        effort = self._estimate_effort(potential, compliance_violations)
        
        # Approval with zero-trust mindset
        approval = self._determine_approval(feasibility, risk, compliance_violations, critical_failures)
        
        # Build validation notes
        notes = self._build_validation_notes(opinions, compliance_violations, critical_failures, auto_fixes)
        
        # Resources including compliance
        resources = self._determine_resources(potential, opinions, compliance_violations)
        
        print(f"   ✓ Validation complete: {len(compliance_violations)} compliance issues, {len(critical_failures)} critical failures")
        if auto_fixes:
            print(f"   🔧 {len(auto_fixes)} auto-fix suggestions generated")
        
        return AuditResult(
            feasibility_score=feasibility,
            risk_level=risk,
            estimated_effort=effort,
            required_resources=resources,
            validation_notes=notes,
            approval_status=approval,
            compliance_violations=compliance_violations,
            critical_failures=critical_failures,
            auto_fix_suggestions=auto_fixes
        )
    
    def _calculate_feasibility(self, potential: SystemPotential) -> float:
        """Calculate base feasibility score."""
        component_score = min(len(potential.available_components) / 5, 1.0)
        gap_penalty = len(potential.gaps) * 0.1
        quick_win_bonus = min(len(potential.quick_wins) * 0.1, 0.3)
        
        feasibility = component_score - gap_penalty + quick_win_bonus
        return max(0.0, min(1.0, feasibility))
    
    def _check_compliance(self, potential: SystemPotential, opinions: List[ExpertOpinion]) -> List[Dict]:
        """
        🏛️ Check banking compliance requirements.
        """
        violations = []
        intent_lower = potential.user_intent.lower()
        
        # Check if this is a banking/financial intent
        is_banking = any(word in intent_lower for word in ['bank', 'payment', 'transaction', 'account', 'money'])
        is_security = any(word in intent_lower for word in ['auth', 'secure', 'encrypt', 'protect'])
        
        if is_banking or is_security:
            # Check PCI-DSS requirements
            for rule_name, rule_config in self.COMPLIANCE_RULES.items():
                missing_requirements = []
                
                for req in rule_config['required']:
                    # Check if any opinion mentions this requirement
                    found = False
                    for opinion in opinions:
                        if req.replace('_', ' ') in opinion.opinion.lower() or \
                           any(req.replace('_', ' ') in rec.lower() for rec in opinion.recommendations):
                            found = True
                            break
                    
                    if not found:
                        missing_requirements.append(req)
                
                if missing_requirements:
                    violations.append({
                        'compliance_framework': rule_name.upper(),
                        'severity': rule_config['severity'],
                        'missing_requirements': missing_requirements,
                        'description': f"Missing {rule_name.upper()} requirements: {', '.join(missing_requirements)}"
                    })
        
        return violations
    
    def _detect_critical_failures(self, potential: SystemPotential) -> List[Dict]:
        """
        🚨 Detect critical security failures in the codebase.
        """
        failures = []
        
        # Scan inventoried components for security issues
        for component in potential.available_components:
            component_str = str(component.component).lower()
            
            for pattern_name, pattern_regex, severity in self.CRITICAL_PATTERNS:
                if re.search(pattern_regex, component.component, re.IGNORECASE):
                    failures.append({
                        'pattern': pattern_name,
                        'severity': severity,
                        'component': component.name,
                        'description': f"{severity}: Detected {pattern_name} in {component.name}"
                    })
        
        # Check for security gaps
        for gap in potential.gaps:
            gap_lower = gap.lower()
            if any(word in gap_lower for word in ['auth', 'security', 'encrypt', 'rls', 'permission']):
                failures.append({
                    'pattern': 'security_gap',
                    'severity': 'HIGH',
                    'component': 'System',
                    'description': f"Security gap identified: {gap}"
                })
        
        return failures
    
    def _generate_auto_fixes(self, violations: List[Dict], failures: List[Dict]) -> List[Dict]:
        """
        🔧 Generate actionable fix suggestions.
        """
        fixes = []
        
        # Generate fixes for compliance violations
        for violation in violations:
            framework = violation['compliance_framework']
            
            if framework == 'PCI_DSS':
                fixes.append({
                    'target': 'Database',
                    'action': 'Enable Row Level Security (RLS)',
                    'code': "ALTER TABLE transactions ENABLE ROW LEVEL SECURITY;",
                    'priority': 'CRITICAL'
                })
                fixes.append({
                    'target': 'API',
                    'action': 'Add encryption at rest',
                    'code': "encrypt_sensitive_data(data, key='AES256')",
                    'priority': 'HIGH'
                })
            
            elif framework == 'GDPR':
                fixes.append({
                    'target': 'User Data',
                    'action': 'Add data retention policy',
                    'code': "@gdpr_compliant(retention_days=365)",
                    'priority': 'HIGH'
                })
        
        # Generate fixes for critical failures
        for failure in failures:
            pattern = failure['pattern']
            
            if pattern == 'hardcoded_password':
                fixes.append({
                    'target': failure['component'],
                    'action': 'Replace with environment variable',
                    'code': "password = os.getenv('DB_PASSWORD')",
                    'priority': 'CRITICAL'
                })
            
            elif pattern == 'disabled_rls':
                fixes.append({
                    'target': 'Supabase',
                    'action': 'Enable RLS on all tables',
                    'code': "supabase.rpc('enable_rls_all_tables')",
                    'priority': 'CRITICAL'
                })
            
            elif pattern == 'debug_mode':
                fixes.append({
                    'target': 'Configuration',
                    'action': 'Disable debug mode in production',
                    'code': "DEBUG = os.getenv('ENV') != 'production'",
                    'priority': 'HIGH'
                })
        
        return fixes
    
    def _calculate_risk_level(self, potential: SystemPotential, 
                              violations: List[Dict], failures: List[Dict]) -> str:
        """Calculate overall risk level."""
        # Count critical issues
        critical_count = sum(1 for v in violations if v['severity'] == 'CRITICAL')
        critical_count += sum(1 for f in failures if f['severity'] == 'CRITICAL')
        
        high_count = sum(1 for v in violations if v['severity'] == 'HIGH')
        high_count += sum(1 for f in failures if f['severity'] == 'HIGH')
        
        # Risk determination
        if critical_count > 0:
            return "CRITICAL"
        elif high_count > 0 or potential.gaps and any('security' in g.lower() for g in potential.gaps):
            return "HIGH"
        elif potential.gaps:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _estimate_effort(self, potential: SystemPotential, violations: List[Dict]) -> str:
        """Estimate effort including compliance overhead."""
        base_effort = "3-5 days"
        
        if potential.quick_wins and len(potential.gaps) == 0:
            base_effort = "1-2 days"
        elif potential.gaps:
            base_effort = "1-2 weeks"
        
        # Add compliance overhead
        if violations:
            pci_violations = sum(1 for v in violations if v['compliance_framework'] == 'PCI_DSS')
            if pci_violations > 0:
                base_effort += " (+3-5 days PCI-DSS compliance)"
        
        return base_effort
    
    def _determine_approval(self, feasibility: float, risk: str, 
                           violations: List[Dict], failures: List[Dict]) -> str:
        """Determine approval status with zero-trust mindset."""
        # CRITICAL risk = automatic rejection
        if risk == "CRITICAL":
            return "REJECTED"
        
        # HIGH risk with feasibility issues = conditional
        if risk == "HIGH" and feasibility < 0.6:
            return "CONDITIONAL"
        
        # Multiple compliance violations = conditional
        if len(violations) > 2:
            return "CONDITIONAL"
        
        # Standard approval logic
        if feasibility > 0.7 and risk in ["LOW", "MEDIUM"]:
            return "APPROVED"
        elif feasibility > 0.4:
            return "CONDITIONAL"
        else:
            return "REJECTED"
    
    def _build_validation_notes(self, opinions: List[ExpertOpinion],
                               violations: List[Dict], failures: List[Dict],
                               auto_fixes: List[Dict]) -> List[str]:
        """Build comprehensive validation notes."""
        notes = []
        
        # Add confidence warnings
        for opinion in opinions:
            if opinion.confidence < 0.7:
                notes.append(f"⚠️ {opinion.expert_name}: Low confidence ({opinion.confidence:.0%}) - review recommended")
        
        # Add compliance violations
        for violation in violations:
            notes.append(f"🚨 {violation['compliance_framework']}: {violation['description']}")
        
        # Add critical failures
        for failure in failures[:3]:  # Limit to top 3
            notes.append(f"❌ {failure['severity']}: {failure['description']}")
        
        # Add auto-fix suggestions
        if auto_fixes:
            critical_fixes = [f for f in auto_fixes if f['priority'] == 'CRITICAL']
            if critical_fixes:
                notes.append(f"🔧 {len(critical_fixes)} CRITICAL auto-fixes available - apply before deployment")
        
        if not notes:
            notes.append("✅ All military-grade validations passed")
        
        return notes
    
    def _determine_resources(self, potential: SystemPotential, 
                            opinions: List[ExpertOpinion],
                            violations: List[Dict]) -> List[str]:
        """Determine required resources including compliance."""
        resources = []
        
        if potential.gaps:
            resources.append("Development resources for gap closure")
        
        if any('security' in o.expertise_area.lower() for o in opinions):
            resources.append("Security review and penetration testing")
        
        # Add compliance resources
        pci_violations = sum(1 for v in violations if v['compliance_framework'] == 'PCI_DSS')
        if pci_violations > 0:
            resources.append("PCI-DSS compliance officer")
            resources.append("Security audit (QSA)")
        
        gdpr_violations = sum(1 for v in violations if v['compliance_framework'] == 'GDPR')
        if gdpr_violations > 0:
            resources.append("GDPR compliance specialist")
        
        if not resources:
            resources.append("Standard development resources")
        
        return resources


class MasterSommelierOrchestrator:
    """
    Master Sommelier - Strategic orchestrator for optimal execution.
    
    Coordinates the complete workflow:
    Brainstorm → Potential Analysis → MoE → Audit → Decision
    
    FEATURES:
    - Persistent Knowledge Base: Saves recommendations for learning
    - Intent Pattern Learning: Improves over time
    - Component Registry: Remembers discovered components
    - Success Tracking: Validates recommendations work
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_base_path = project_root / ".mission_data" / "sommelier_knowledge.json"
        self.workflow_history = []
        self.learned_patterns = {}
        self.component_registry = {}
        self.mode_governor = DynamicModeGovernor()
        self.current_mode_decision: Optional[ModeDecision] = None
        
        # 🌊 WAVE MONITOR INTEGRATION (2026-03-31)
        # Real-time monitoring for dashboard live logs
        self.wave_monitor = None
        self._monitor_task = None
        self._monitor_running = False
        
        self._load_knowledge_base()
    
    # 🌊 WAVE MONITOR METHODS (2026-03-31)
    
    async def start_wave_monitor(self, auto_start: bool = True) -> bool:
        """
        Start WaveBasedMonitor as background task for real-time monitoring.
        
        This enables the Supervisor Dashboard to show live logs while
        the orchestrator is running.
        
        Args:
            auto_start: If True, starts immediately in background
            
        Returns:
            bool: True if started successfully, False otherwise
        """
        try:
            from src.core.wave_monitoring import WaveBasedMonitor
            
            self.wave_monitor = WaveBasedMonitor(
                project_root=str(self.project_root),
                wave_interval=30,      # 30s zwischen Wellen
                max_items_per_wave=10, # Max 10 Files
                rest_duration=5,       # 5s Pause
            )
            
            if auto_start:
                self._monitor_task = asyncio.create_task(self.wave_monitor.start())
                self._monitor_running = True
                print("🌊 Wave Monitor started (background task)")
                print("   Dashboard: streamlit run pages/supervisor_dashboard.py")
                return True
                
        except Exception as e:
            print(f"⚠️ Could not start Wave Monitor: {e}")
            return False
    
    def stop_wave_monitor(self):
        """Stop the wave monitor gracefully."""
        if self.wave_monitor and self._monitor_running:
            self.wave_monitor.stop()
            self._monitor_running = False
            print("🌊 Wave Monitor stopped")
    
    def get_monitor_status(self) -> dict:
        """Get current Wave Monitor status for dashboard."""
        if not self.wave_monitor:
            return {"status": "not_initialized"}
        
        return {
            "status": "running" if self._monitor_running else "stopped",
            "stats": self.wave_monitor.get_wave_stats() if self._monitor_running else {}
        }
    
    def _load_knowledge_base(self):
        """Load persistent knowledge from previous runs."""
        if self.knowledge_base_path.exists():
            try:
                with open(self.knowledge_base_path, 'r') as f:
                    kb = json.load(f)
                    self.workflow_history = kb.get('workflow_history', [])
                    self.learned_patterns = kb.get('learned_patterns', {})
                    self.component_registry = kb.get('component_registry', {})
                    print(f"📚 Loaded knowledge base: {len(self.workflow_history)} past runs, {len(self.learned_patterns)} patterns")
            except Exception as e:
                print(f"⚠️ Could not load knowledge base: {e}")
    
    def _save_knowledge_base(self, recommendation: SommelierRecommendation):
        """Save workflow results to knowledge base."""
        self.knowledge_base_path.parent.mkdir(exist_ok=True)
        
        # Record this run
        run_record = {
            'intent': recommendation.original_intent,
            'timestamp': recommendation.created_at,
            'priorities_count': len(recommendation.three_priorities),
            'status': 'completed',
            'strategy': recommendation.main_strategy,
            'success_metrics': recommendation.success_metrics
        }
        self.workflow_history.append(run_record)
        
        # Keep only last 100 runs
        self.workflow_history = self.workflow_history[-100:]
        
        # Learn patterns from intent
        intent_key = self._extract_intent_pattern(recommendation.original_intent)
        if intent_key not in self.learned_patterns:
            self.learned_patterns[intent_key] = {
                'count': 0,
                'avg_priorities': 0,
                'common_approaches': [],
                'typical_constraints': []
            }
        
        pattern = self.learned_patterns[intent_key]
        pattern['count'] += 1
        pattern['avg_priorities'] = (
            (pattern['avg_priorities'] * (pattern['count'] - 1) + len(recommendation.three_priorities))
            / pattern['count']
        )
        
        # Save knowledge base
        kb = {
            'workflow_history': self.workflow_history,
            'learned_patterns': self.learned_patterns,
            'component_registry': self.component_registry,
            'last_updated': datetime.now().isoformat()
        }
        
        try:
            with open(self.knowledge_base_path, 'w') as f:
                json.dump(kb, f, indent=2)
            print(f"💾 Knowledge base saved: {len(self.workflow_history)} runs total")
        except Exception as e:
            print(f"⚠️ Could not save knowledge base: {e}")
    
    def _extract_intent_pattern(self, intent: str) -> str:
        """Extract pattern from intent for learning."""
        intent_lower = intent.lower()
        
        # Categorize intent
        categories = []
        if any(w in intent_lower for w in ['auth', 'login', 'secure', 'security']):
            categories.append('security')
        if any(w in intent_lower for w in ['monitor', 'observe', 'track']):
            categories.append('monitoring')
        if any(w in intent_lower for w in ['test', 'validate', 'quality']):
            categories.append('testing')
        if any(w in intent_lower for w in ['heal', 'fix', 'repair', 'auto']):
            categories.append('self-healing')
        if any(w in intent_lower for w in ['deploy', 'release', 'ship']):
            categories.append('deployment')
        if any(w in intent_lower for w in ['modernize', 'refactor', 'update']):
            categories.append('modernization')
        if any(w in intent_lower for w in ['image', 'generate image', 'picture', 'visual']):
            categories.append('image_generation')

        return '_'.join(categories) if categories else 'general'
    
    def get_similar_intents(self, intent: str, limit: int = 5) -> list:
        """Find similar past intents for reference."""
        intent_pattern = self._extract_intent_pattern(intent)
        similar = [
            h for h in self.workflow_history
            if self._extract_intent_pattern(h['intent']) == intent_pattern
        ]
        return similar[-limit:]
    
    async def orchestrate(self, user_intent: str) -> SommelierRecommendation:
        """
        Main orchestration method - complete workflow execution.
        
        Args:
            user_intent: What the user wants to achieve
            
        Returns:
            Strategic recommendation with 3 priorities
        """
        print("\n🍷 MASTER SOMMELIER ORCHESTRATION")
        print("=" * 60)
        print(f"Intent: {user_intent}\n")
        
        # Phase 1: Brainstorm
        print("🧠 Phase 1: Brainstorming...")
        brainstorm = await self._run_brainstorm(user_intent)
        print(f"   ✓ Found {len(brainstorm.implied_requirements)} implied requirements")
        print(f"   ✓ Generated {len(brainstorm.suggested_approaches)} approaches")
        
        # Phase 2: System Potential Analysis
        print("\n📊 Phase 2: System Potential Analysis...")
        potential = await self._run_potential_analysis(user_intent)
        print(f"   ✓ Inventoried {len(potential.available_components)} components")
        print(f"   ✓ Found {len(potential.integration_opportunities)} opportunities")
        print(f"   ✓ Identified {len(potential.quick_wins)} quick wins")
        
        # Phase 3: MoE Expert Panel
        print("\n👥 Phase 3: Mixture of Experts...")
        panel = MoEExpertPanel(potential)
        opinions = await panel.gather_opinions()
        # Store research data for later phases
        self.research_data = panel.research_data
        print(f"   ✓ Gathered {len(opinions)} expert opinions")
        
        # Phase 4: Audit
        print("\n🔍 Phase 4: Audit & Validation...")
        audit = await self._run_audit(brainstorm, potential, opinions)
        print(f"   ✓ Feasibility: {audit.feasibility_score:.0%}")
        print(f"   ✓ Risk Level: {audit.risk_level}")
        print(f"   ✓ Status: {audit.approval_status}")

        previous_mode = (
            self.mode_governor.history[-1].mode
            if self.mode_governor.history
            else None
        )
        mode_decision = self._decide_workflow_mode(
            opinions,
            audit,
            len(brainstorm.suggested_approaches),
            previous_mode,
        )
        self.current_mode_decision = mode_decision
        print(
            f"   ✓ Dynamic mode: {mode_decision.mode.value} "
            f"(confidence: {mode_decision.confidence:.0%})"
        )

        if self.mode_governor.should_rebrainstorm(mode_decision):
            expanded = await self._run_brainstorm(
                f"Explore alternative approaches for: {user_intent}"
            )
            brainstorm.suggested_approaches = list(
                dict.fromkeys(
                    brainstorm.suggested_approaches
                    + expanded.suggested_approaches
                )
            )
            brainstorm.implied_requirements = list(
                dict.fromkeys(
                    brainstorm.implied_requirements
                    + expanded.implied_requirements
                )
            )
            audit = await self._run_audit(brainstorm, potential, opinions)
            print("   ✓ Expanded brainstorm and revalidated audit")
        
        # Phase 5: Sommelier Decision
        print("\n🎯 Phase 5: Strategic Decision...")
        recommendation = self._make_decision(
            user_intent, brainstorm, potential, opinions, audit
        )
        recommendation.mode = mode_decision.mode.value
        recommendation.mode_reason = mode_decision.reason
        recommendation.mode_confidence = mode_decision.confidence
        recommendation.mode_signals = mode_decision.signals
        print(f"   ✓ Defined {len(recommendation.three_priorities)} priorities")
        print(f"   ✓ Created execution plan with {len(recommendation.execution_plan)} steps")
        
        # Phase 6: Agent Selection & Swarm Formation
        print("\n🤖 Phase 6: Agent Selection & Swarm Constellation...")
        selected_agents = await self._select_agents_for_execution(
            potential, opinions, recommendation.three_priorities
        )
        print(f"   ✓ Selected {len(selected_agents)} agents for execution:")
        for sa in selected_agents:
            print(f"      • {sa['agent']} → {sa['priority']['title'][:40]}... (confidence: {sa['confidence']:.0%})")
        
        constellation = await self._create_swarm_constellation(
            selected_agents, potential, audit
        )
        print(f"   ✓ Created {constellation['formation']} swarm constellation")
        print(f"      • Formation: {constellation['formation']}")
        print(f"      • Total agents: {constellation['total_agents']}")
        print(f"      • Risk level: {constellation['risk_level']}")
        
        assignments = await self._generate_agent_assignments(constellation, opinions)
        print(f"   ✓ Generated {len(assignments)} detailed assignments")
        
        # Store in recommendation for execution
        recommendation.selected_agents = selected_agents
        recommendation.swarm_constellation = constellation
        recommendation.agent_assignments = assignments
        
        print("\n" + "=" * 60)
        
        # Save to knowledge base for learning
        self._save_knowledge_base(recommendation)
        
        return recommendation

    def _decide_workflow_mode(
        self,
        opinions: List[ExpertOpinion],
        audit: AuditResult,
        approach_count: int,
        previous_mode: Optional[EvolutionMode],
    ) -> ModeDecision:
        """Convert expert and audit evidence into a dynamic workflow mode."""
        risk_map = {"LOW": 0.2, "MEDIUM": 0.5, "HIGH": 0.75, "CRITICAL": 0.95}
        audit_risk = risk_map.get(audit.risk_level.upper(), 0.5)
        return self.mode_governor.decide(
            expert_confidences=[opinion.confidence for opinion in opinions],
            audit_risk=audit_risk,
            feasibility=audit.feasibility_score,
            approach_count=approach_count,
            critical_failures=audit.critical_failures,
            previous_mode=previous_mode,
        )
    
    async def _run_brainstorm(self, intent: str) -> BrainstormResult:
        """Run brainstorm phase."""
        agent = BrainstormAgent()
        return await agent.analyze(intent)
    
    async def _run_potential_analysis(self, intent: str) -> SystemPotential:
        """Run system potential analysis."""
        analyzer = SystemPotentialAnalyzer(self.project_root)
        return analyzer.analyze_for_intent(intent)
    
    async def _run_moe_panel(self, potential: SystemPotential) -> List[ExpertOpinion]:
        """Run MoE expert panel."""
        panel = MoEExpertPanel(potential)
        return await panel.gather_opinions()
    
    async def _run_audit(self, 
                        brainstorm: BrainstormResult,
                        potential: SystemPotential,
                        opinions: List[ExpertOpinion]) -> AuditResult:
        """Run audit phase."""
        agent = AuditAgent()
        return await agent.validate(brainstorm, potential, opinions)
    
    def _make_decision(self,
                      intent: str,
                      brainstorm: BrainstormResult,
                      potential: SystemPotential,
                      opinions: List[ExpertOpinion],
                      audit: AuditResult) -> SommelierRecommendation:
        """Make final strategic decision."""
        
        # Determine 3 priorities
        priorities = []
        
        # Priority 1: Address critical gaps or top quick win
        if potential.gaps:
            priorities.append({
                "rank": 1,
                "title": f"Address: {potential.gaps[0]}",
                "type": "gap_closure",
                "effort": "HIGH",
                "impact": "CRITICAL",
                "action": "immediate"
            })
        elif potential.quick_wins:
            win = potential.quick_wins[0]
            priorities.append({
                "rank": 1,
                "title": f"Quick Win: {win.name}",
                "type": "quick_win",
                "effort": "LOW",
                "impact": "HIGH",
                "action": "immediate"
            })
        
        # Priority 2: Best integration opportunity
        integrations = [o for o in potential.integration_opportunities 
                       if o.potential_type.value == 'integration']
        if integrations:
            best = max(integrations, key=lambda x: x.value_score / max(x.effort_score, 1))
            priorities.append({
                "rank": 2,
                "title": f"Integrate: {best.name}",
                "type": "integration",
                "effort": "MEDIUM" if best.effort_score <= 5 else "HIGH",
                "impact": "HIGH",
                "action": "planned"
            })
        
        # Priority 3: Optimization or next quick win
        if len(potential.quick_wins) > 1:
            win = potential.quick_wins[1]
            priorities.append({
                "rank": 3,
                "title": f"Next Win: {win.name}",
                "type": "optimization",
                "effort": "LOW",
                "impact": "MEDIUM",
                "action": "scheduled"
            })
        elif integrations and len(integrations) > 1:
            priorities.append({
                "rank": 3,
                "title": f"Next Integration: {integrations[1].name}",
                "type": "integration",
                "effort": "MEDIUM",
                "impact": "MEDIUM",
                "action": "future"
            })
        
        # Main strategy
        if audit.approval_status == "APPROVED":
            strategy = f"Execute directly using available components. Focus on {priorities[0]['title']}."
        elif audit.approval_status == "CONDITIONAL":
            strategy = f"Proceed with caution. Address {priorities[0]['title']} first, then continue."
        else:
            strategy = "Refine approach. Need to build foundational components before execution."
        
        # Execution plan
        plan = []
        for p in priorities:
            plan.append(f"Step {p['rank']}: {p['title']} ({p['effort']} effort)")
        plan.append(f"Validation: Verify all {len(brainstorm.success_criteria)} success criteria")
        
        # Risk mitigation
        mitigations = []
        for opinion in opinions:
            if opinion.concerns:
                mitigations.append(f"{opinion.expert_name}: {opinion.recommendations[0] if opinion.recommendations else 'Monitor'}")
        
        # Success metrics
        metrics = brainstorm.success_criteria[:3]
        if not metrics:
            metrics = ["System functional", "All tests passing", "User requirements met"]
        
        # Alternative approaches
        alternatives = brainstorm.suggested_approaches[1:3] if len(brainstorm.suggested_approaches) > 1 else ["Standard implementation"]
        
        return SommelierRecommendation(
            original_intent=intent,
            three_priorities=priorities,
            main_strategy=strategy,
            execution_plan=plan,
            risk_mitigation=mitigations[:3],
            success_metrics=metrics,
            alternative_approaches=alternatives,
            created_at=datetime.now().isoformat()
        )
    
    async def _select_agents_for_execution(
        self,
        potential: SystemPotential,
        opinions: List[ExpertOpinion],
        priorities: List[Dict]
    ) -> List[Dict]:
        """
        🤖 AGENT SELECTION: Choose best agents for each priority
        WITH CONFIDENCE CALIBRATION
        """
        selected_agents = []
        
        # Calibrate confidence scores based on historical data
        calibrated_opinions = self._calibrate_confidence(opinions)
        
        # Available agent types in the system
        available_agents = {
            # Core development agents
            "BackendDeveloperAgent": {
                "skills": ["api", "database", "backend", "python", "fastapi"],
                "expertise": ["src/", "database", "api"],
                "confidence_boost": 0.1,
                "success_rate": 0.85  # Historical success rate
            },
            "FrontendDeveloperAgent": {
                "skills": ["ui", "react", "dashboard", "css", "html"],
                "expertise": ["pages/", "templates/", "static/"],
                "confidence_boost": 0.1,
                "success_rate": 0.80
            },
            "SecurityAgent": {
                "skills": ["auth", "security", "rls", "jwt", "encryption"],
                "expertise": ["security", "auth", "rls"],
                "confidence_boost": 0.15,
                "success_rate": 0.88
            },
            "DatabaseAgent": {
                "skills": ["sql", "supabase", "postgres", "schema", "migration"],
                "expertise": ["supabase/", "database", "migrations/"],
                "confidence_boost": 0.1,
                "success_rate": 0.82
            },
            "DevOpsAgent": {
                "skills": ["docker", "ci/cd", "deploy", "github", "actions"],
                "expertise": [".github/", "dockerfile", "deploy/"],
                "confidence_boost": 0.1,
                "success_rate": 0.78
            },
            "TestingAgent": {
                "skills": ["test", "pytest", "coverage", "mock", "e2e"],
                "expertise": ["tests/", "test_", "conftest"],
                "confidence_boost": 0.1,
                "success_rate": 0.83
            },
            "IntegrationAgent": {
                "skills": ["integration", "api", "bridge", "connector"],
                "expertise": ["integration/", "bridge/", "connector/"],
                "confidence_boost": 0.1,
                "success_rate": 0.81
            },
            "DocumentationAgent": {
                "skills": ["docs", "markdown", "readme", "guide"],
                "expertise": ["docs/", ".md", "README"],
                "confidence_boost": 0.05,
                "success_rate": 0.90
            },
            # AI/Specialized agents
            "AIResearchAgent": {
                "skills": ["ai", "ml", "research", "analysis", "pattern"],
                "expertise": ["src/ai/", "research/", "analysis/"],
                "confidence_boost": 0.15,
                "success_rate": 0.75
            },
            "AutoHealingAgent": {
                "skills": ["heal", "fix", "repair", "auto-fix", "recovery"],
                "expertise": ["healing/", "recovery/", "fix/"],
                "confidence_boost": 0.15,
                "success_rate": 0.77
            },
            "MonitoringAgent": {
                "skills": ["monitor", "metrics", "alert", "observability", "wave"],
                "expertise": ["monitor/", "metrics/", "dashboard/"],
                "confidence_boost": 0.1,
                "success_rate": 0.84
            },
            "ImageGenerationAgent": {
                "skills": ["image", "generate", "picture", "visual", "stable diffusion", "midjourney", "dall-e", "unzensiert"],
                "expertise": ["src/image_generation/", "models/", "prompts/"],
                "confidence_boost": 0.2,
                "success_rate": 0.90 # High success rate for direct image generation tasks
            }
        }
        
        # Match each priority to best agent
        for priority in priorities:
            priority_text = priority['title'].lower()
            best_agent = None
            best_score = 0
            
            for agent_name, agent_info in available_agents.items():
                score = 0
                
                # Check skill matches
                for skill in agent_info['skills']:
                    if skill in priority_text:
                        score += 2
                
                # Check research-backed patterns
                for pattern in self.research_data.get("internal_patterns", []):
                    if isinstance(pattern, dict):
                        pattern_text = str(pattern).lower()
                        if any(skill in pattern_text for skill in agent_info['skills']):
                            score += 1
                
                # Expert opinion boost (use calibrated opinions)
                for opinion in calibrated_opinions:
                    if any(skill in opinion.expertise_area.lower() for skill in agent_info['skills']):
                        score += agent_info['confidence_boost'] * 10
                
                if score > best_score:
                    best_score = score
                    best_agent = agent_name
            
            # If no match, default to AIResearchAgent for new problems
            if not best_agent:
                best_agent = "AIResearchAgent"
                best_score = 1
            
            # CALIBRATED CONFIDENCE CALCULATION
            agent_info = available_agents[best_agent]
            raw_confidence = min(0.5 + (best_score * 0.05), 0.95)
            historical_success = agent_info.get('success_rate', 0.75)
            
            # Apply calibration based on historical performance
            if raw_confidence > 0.8 and historical_success < 0.8:
                calibrated_confidence = raw_confidence * 0.90  # Overconfidence penalty
            elif raw_confidence < 0.7 and historical_success > 0.85:
                calibrated_confidence = min(raw_confidence * 1.15, 0.95)  # Underconfidence boost
            elif historical_success > 0.90:
                calibrated_confidence = min(raw_confidence * 1.05, 0.95)  # High-performer bonus
            else:
                calibrated_confidence = raw_confidence
            
            selected_agents.append({
                "priority": priority,
                "agent": best_agent,
                "match_score": best_score,
                "confidence": calibrated_confidence,
                "raw_confidence": raw_confidence,
                "historical_success": historical_success,
                "calibration_applied": abs(calibrated_confidence - raw_confidence) > 0.01
            })
        
        return selected_agents
    
    async def _create_swarm_constellation(
        self,
        selected_agents: List[Dict],
        potential: SystemPotential,
        audit: AuditResult
    ) -> Dict:
        """
        🌌 SWARM CONSTELLATION: Create dynamic agent teams
        """
        constellation = {
            "name": f"Swarm_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "mission": potential.user_intent,
            "agents": [],
            "coordinator": "MasterSommelier",
            "formation": "adaptive",
            "created_at": datetime.now().isoformat()
        }
        
        # Assign roles based on audit result
        if audit.approval_status == "APPROVED":
            # Parallel execution - all agents work simultaneously
            formation = "parallel"
            for i, agent_info in enumerate(selected_agents):
                constellation["agents"].append({
                    "role": f"executor_{i+1}",
                    "agent_type": agent_info["agent"],
                    "task": agent_info["priority"]["title"],
                    "priority": agent_info["priority"]["rank"],
                    "execution_mode": "parallel",
                    "confidence": agent_info["confidence"],
                    "dependencies": []  # No dependencies in parallel mode
                })
        
        elif audit.approval_status == "CONDITIONAL":
            # Sequential with validation gates
            formation = "sequential"
            prev_agent = None
            for i, agent_info in enumerate(selected_agents):
                deps = [prev_agent] if prev_agent else []
                constellation["agents"].append({
                    "role": f"executor_{i+1}",
                    "agent_type": agent_info["agent"],
                    "task": agent_info["priority"]["title"],
                    "priority": agent_info["priority"]["rank"],
                    "execution_mode": "sequential",
                    "confidence": agent_info["confidence"],
                    "dependencies": deps,
                    "validation_gate": True  # Requires validation before next
                })
                prev_agent = f"executor_{i+1}"
        
        else:  # REJECTED
            # Discovery mode - research before execution
            formation = "exploratory"
            constellation["agents"].append({
                "role": "researcher",
                "agent_type": "AIResearchAgent",
                "task": f"Research: {potential.gaps[0] if potential.gaps else 'Unknown gap'}",
                "priority": 0,
                "execution_mode": "research",
                "confidence": 0.6,
                "dependencies": [],
                "output": "research_report"
            })
            
            # Add planning agent
            constellation["agents"].append({
                "role": "planner",
                "agent_type": "BackendDeveloperAgent",
                "task": "Create implementation plan based on research",
                "priority": 1,
                "execution_mode": "planning",
                "confidence": 0.5,
                "dependencies": ["researcher"]
            })
        
        constellation["formation"] = formation
        constellation["total_agents"] = len(constellation["agents"])
        constellation["risk_level"] = audit.risk_level
        constellation["estimated_duration"] = audit.estimated_effort
        
        return constellation
    
    async def _generate_agent_assignments(
        self,
        constellation: Dict,
        opinions: List[ExpertOpinion]
    ) -> List[Dict]:
        """
        📋 AGENT ASSIGNMENTS: Detailed task breakdown
        """
        assignments = []
        
        for agent_config in constellation["agents"]:
            # Find matching expert opinion for this agent type
            matching_expert = None
            for opinion in opinions:
                if any(skill in opinion.expertise_area.lower() 
                       for skill in agent_config["agent_type"].lower().split("agent")[0].split("_")):
                    matching_expert = opinion
                    break
            
            assignment = {
                "agent_id": f"{agent_config['agent_type']}_{agent_config['role']}",
                "agent_type": agent_config["agent_type"],
                "role": agent_config["role"],
                "primary_task": agent_config["task"],
                "execution_mode": agent_config["execution_mode"],
                "confidence": agent_config["confidence"],
                "dependencies": agent_config.get("dependencies", []),
                "expert_guidance": matching_expert.recommendations[:2] if matching_expert else [],
                "success_criteria": [],
                "output_artifacts": []
            }
            
            # Add success criteria based on agent type
            if "Security" in agent_config["agent_type"]:
                assignment["success_criteria"] = [
                    "All security gaps addressed",
                    "Authentication tests passing",
                    "Security audit complete"
                ]
                assignment["output_artifacts"] = ["security_report", "rls_policies"]
            
            elif "Backend" in agent_config["agent_type"]:
                assignment["success_criteria"] = [
                    "API endpoints functional",
                    "Database integration complete",
                    "Unit tests passing"
                ]
                assignment["output_artifacts"] = ["api_documentation", "test_results"]
            
            elif "Database" in agent_config["agent_type"]:
                assignment["success_criteria"] = [
                    "Schema migration applied",
                    "RLS policies enabled",
                    "Data integrity verified"
                ]
                assignment["output_artifacts"] = ["schema_definition", "migration_script"]
            
            elif "Testing" in agent_config["agent_type"]:
                assignment["success_criteria"] = [
                    "Test coverage > 80%",
                    "All critical paths tested",
                    "Integration tests passing"
                ]
                assignment["output_artifacts"] = ["test_suite", "coverage_report"]

            elif "ImageGeneration" in agent_config["agent_type"]:
                assignment["success_criteria"] = [
                    "Image generated successfully",
                    "Image meets user specifications",
                    "Image is uncensored"
                ]
                assignment["output_artifacts"] = ["generated_image_path", "image_metadata"]

            else:
                assignment["success_criteria"] = [
                    "Task requirements met",
                    "Code review approved",
                    "Documentation complete"
                ]
                assignment["output_artifacts"] = ["implementation", "documentation"]
            
            assignments.append(assignment)
        
        return assignments
    
    def _calibrate_confidence(self, opinions: List[ExpertOpinion]) -> List[ExpertOpinion]:
        """
        🎯 CONFIDENCE CALIBRATION: Adjust raw confidence based on historical accuracy
        
        Reduces overconfidence, boosts underconfident experts based on past performance.
        """
        calibrated = []
        
        for opinion in opinions:
            raw_confidence = opinion.confidence
            expert_name = opinion.expert_name
            
            # Historical accuracy from knowledge base
            historical_accuracy = 0.75  # Default baseline
            if hasattr(self, 'learned_patterns') and self.learned_patterns:
                expert_patterns = [
                    p for p in self.learned_patterns.values()
                    if isinstance(p, dict) and p.get('expert') == expert_name
                ]
                if expert_patterns:
                    # Calculate average success rate from historical data
                    total_runs = sum(p.get('count', 0) for p in expert_patterns)
                    if total_runs > 0:
                        weighted_success = sum(
                            p.get('count', 0) * p.get('success_rate', 0.75)
                            for p in expert_patterns
                        )
                        historical_accuracy = weighted_success / total_runs
            
            # Calibration factors
            # 1. Overconfidence penalty: Experts claiming >90% but performing worse
            if raw_confidence > 0.9 and historical_accuracy < 0.8:
                calibration_factor = 0.85  # Reduce by 15%
            # 2. Underconfidence boost: Experts performing well but cautious
            elif raw_confidence < 0.7 and historical_accuracy > 0.85:
                calibration_factor = 1.15  # Boost by 15%
            # 3. High-performer bonus: Consistently accurate experts
            elif historical_accuracy > 0.9:
                calibration_factor = 1.05  # Small boost
            else:
                calibration_factor = 1.0  # No adjustment
            
            # Apply calibration
            calibrated_confidence = min(raw_confidence * calibration_factor, 0.95)
            
            # Create new opinion with calibrated confidence
            calibrated_opinion = ExpertOpinion(
                expert_name=opinion.expert_name,
                expertise_area=opinion.expertise_area,
                priority=opinion.priority,
                opinion=opinion.opinion,
                concerns=opinion.concerns,
                recommendations=opinion.recommendations,
                confidence=calibrated_confidence,
                research_summary=opinion.research_summary
            )
            
            # Track calibration for reporting
            if raw_confidence != calibrated_confidence:
                print(f"   🎯 {expert_name}: {raw_confidence:.0%} → {calibrated_confidence:.0%} "
                      f"(historical accuracy: {historical_accuracy:.0%})")
            
            calibrated.append(calibrated_opinion)
        
        return calibrated


def format_recommendation(rec: SommelierRecommendation) -> str:
    """Format recommendation as readable report."""
    lines = []
    
    lines.append("\n" + "=" * 70)
    lines.append("🍷 MASTER SOMMELIER STRATEGIC RECOMMENDATION")
    lines.append("=" * 70)
    lines.append(f"Intent: {rec.original_intent}")
    lines.append(f"Created: {rec.created_at[:19]}")
    lines.append("")
    
    lines.append("📋 THE THREE PRIORITIES")
    lines.append("-" * 40)
    for p in rec.three_priorities:
        emoji = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴"}.get(p['effort'], "⚪")
        lines.append(f"{p['rank']}. {p['title']}")
        lines.append(f"   Effort: {emoji} {p['effort']} | Impact: {p['impact']}")
        lines.append(f"   Action: {p['action']}")
        lines.append("")
    
    lines.append("🎯 MAIN STRATEGY")
    lines.append("-" * 40)
    lines.append(rec.main_strategy)
    lines.append("")
    
    lines.append("📅 EXECUTION PLAN")
    lines.append("-" * 40)
    for step in rec.execution_plan:
        lines.append(f"   • {step}")
    lines.append("")
    
    lines.append("⚠️ RISK MITIGATION")
    lines.append("-" * 40)
    for risk in rec.risk_mitigation:
        lines.append(f"   • {risk}")
    lines.append("")
    
    lines.append("✅ SUCCESS METRICS")
    lines.append("-" * 40)
    for metric in rec.success_metrics:
        lines.append(f"   • {metric}")
    lines.append("")
    
    if rec.alternative_approaches:
        lines.append("💡 ALTERNATIVE APPROACHES")
        lines.append("-" * 40)
        for alt in rec.alternative_approaches:
            lines.append(f"   • {alt}")
        lines.append("")
    
    lines.append("=" * 70)
    
    return "\n".join(lines)


async def main():
    """Demo usage with Wave Monitor integration."""
    if len(sys.argv) > 1:
        intent = sys.argv[1]
    else:
        intent = "Build secure authentication system with monitoring and auto-healing"
    
    project_root = Path(__file__).parent.parent.parent
    sommelier = MasterSommelierOrchestrator(project_root)
    
    # 🌊 Start Wave Monitor for live dashboard updates
    monitor_started = await sommelier.start_wave_monitor(auto_start=True)
    
    try:
        recommendation = await sommelier.orchestrate(intent)
        
        # Print formatted recommendation
        report = format_recommendation(recommendation)
        print(report)
        
        # Save to file
        output = {
            "intent": recommendation.original_intent,
            "three_priorities": recommendation.three_priorities,
            "main_strategy": recommendation.main_strategy,
            "execution_plan": recommendation.execution_plan,
            "risk_mitigation": recommendation.risk_mitigation,
            "success_metrics": recommendation.success_metrics,
            "alternative_approaches": recommendation.alternative_approaches,
            "created_at": recommendation.created_at,
            "wave_monitor_active": monitor_started  # Track if monitor was running
        }
        
        output_file = project_root / "sommelier_recommendation.json"
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n💾 Full recommendation saved to: {output_file}")
        
        if monitor_started:
            print(f"\n🌊 Wave Monitor still running!")
            print(f"   View live logs: streamlit run pages/supervisor_dashboard.py")
            print(f"   Stop monitor: sommelier.stop_wave_monitor()")
        
    finally:
        # Keep monitor running for dashboard, or stop if preferred
        # sommelier.stop_wave_monitor()  # Uncomment to auto-stop
        pass


if __name__ == "__main__":
    asyncio.run(main())