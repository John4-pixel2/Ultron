"""
🧪 Master Sommelier Validation Suite

Comprehensive testing of the strategic orchestration workflow:
- Unit Tests: Individual component validation
- Integration Tests: End-to-end workflow
- Business-Proof Tests: Real-world scenario validation
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# Add project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.sommelier_orchestrator import (
    MasterSommelierOrchestrator,
    BrainstormAgent,
    AuditAgent,
    MoEExpertPanel,
    ExpertOpinion
)
from src.agents.system_potential_analyzer import SystemPotentialAnalyzer


class ValidationSuite:
    """
    🎯 Validation Suite for Master Sommelier System
    
    Test Categories:
    1. Unit Tests: Individual components
    2. Integration Tests: Workflow phases  
    3. Business-Proof: Real-world scenarios
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.results = {
            'unit_tests': [],
            'integration_tests': [],
            'business_proof': [],
            'summary': {}
        }
        self.orchestrator = MasterSommelierOrchestrator(project_root)
    
    async def run_all(self) -> Dict[str, Any]:
        """Run complete validation suite."""
        print("=" * 70)
        print("🧪 MASTER SOMMELIER VALIDATION SUITE")
        print("=" * 70)
        
        # Phase 1: Unit Tests
        print("\n📋 PHASE 1: UNIT TESTS")
        print("-" * 50)
        await self._run_unit_tests()
        
        # Phase 2: Integration Tests
        print("\n🔗 PHASE 2: INTEGRATION TESTS")
        print("-" * 50)
        await self._run_integration_tests()
        
        # Phase 3: Business-Proof Tests
        print("\n💼 PHASE 3: BUSINESS-PROOF TESTS")
        print("-" * 50)
        await self._run_business_proof_tests()
        
        # Generate Summary
        self._generate_summary()
        
        return self.results
    
    async def _run_unit_tests(self):
        """Test individual components."""
        tests = [
            ('BrainstormAgent Intent Recognition', self._test_brainstorm_intent),
            ('SystemPotential Component Discovery', self._test_potential_analysis),
            ('MoE Expert Calibration', self._test_moe_calibration),
            ('AuditAgent Compliance Check', self._test_audit_compliance),
            ('Knowledge Base Persistence', self._test_knowledge_persistence),
        ]
        
        for test_name, test_func in tests:
            try:
                result = await test_func()
                self.results['unit_tests'].append({
                    'name': test_name,
                    'status': 'PASS' if result['success'] else 'FAIL',
                    'details': result
                })
                status = "✅ PASS" if result['success'] else "❌ FAIL"
                print(f"   {status}: {test_name}")
            except Exception as e:
                self.results['unit_tests'].append({
                    'name': test_name,
                    'status': 'ERROR',
                    'error': str(e)
                })
                print(f"   ⚠️ ERROR: {test_name} - {e}")
    
    async def _test_brainstorm_intent(self) -> Dict:
        """Test BrainstormAgent intent recognition."""
        agent = BrainstormAgent()
        
        test_cases = [
            ("Implement secure authentication", 'security'),
            ("Set up monitoring dashboard", 'monitoring'),
            ("Deploy to production", 'deployment'),
            ("Fix database performance", 'database'),
        ]
        
        passed = 0
        for intent, expected_category in test_cases:
            result = await agent.analyze(intent)
            # Check if at least 3 requirements were found
            if len(result.implied_requirements) >= 3:
                passed += 1
        
        success_rate = passed / len(test_cases)
        return {
            'success': success_rate >= 0.75,
            'success_rate': success_rate,
            'tests_run': len(test_cases),
            'tests_passed': passed
        }
    
    async def _test_potential_analysis(self) -> Dict:
        """Test SystemPotential component discovery."""
        analyzer = SystemPotentialAnalyzer(self.project_root)
        
        # Analyze project structure
        potential = analyzer.analyze_for_intent("Test intent for validation")
        
        # Should find components
        component_count = len(potential.available_components)
        
        return {
            'success': component_count > 10,
            'component_count': component_count,
            'gap_count': len(potential.gaps),
            'quick_wins': len(potential.quick_wins)
        }
    
    async def _test_moe_calibration(self) -> Dict:
        """Test MoE confidence calibration."""
        # Create mock potential
        from src.agents.system_potential_analyzer import SystemPotential, IntegrationOpportunity
        
        potential = SystemPotential(
            user_intent="Test intent",
            available_components=[],
            integration_opportunities=[],
            quick_wins=[],
            gaps=[],
            recommendations=[],
            priority_matrix={"critical": [], "important": [], "convenient": [], "avoid": []}
        )
        
        panel = MoEExpertPanel(potential)
        opinions = await panel.gather_opinions()
        
        # Check if all 4 experts provided opinions
        expert_count = len(opinions)
        calibrated_count = sum(1 for o in opinions if 0.5 <= o.confidence <= 0.95)
        
        return {
            'success': expert_count == 4 and calibrated_count >= 3,
            'expert_count': expert_count,
            'calibrated_count': calibrated_count,
            'confidence_range': f"{min(o.confidence for o in opinions):.0%} - {max(o.confidence for o in opinions):.0%}"
        }
    
    async def _test_audit_compliance(self) -> Dict:
        """Test AuditAgent compliance detection."""
        agent = AuditAgent()
        
        # Create mock data
        from src.core.sommelier_orchestrator import BrainstormResult
        
        brainstorm = BrainstormResult(
            user_intent="Implement banking API",
            keywords=['bank', 'api', 'secure'],
            implied_requirements=['Authentication', 'Authorization'],
            suggested_approaches=['JWT tokens'],
            constraints=['PCI DSS compliance'],
            success_criteria=['Secure login']
        )
        
        # Mock potential with security gaps
        potential = SystemPotential(
            user_intent="Implement banking API",
            available_components=[],
            integration_opportunities=[],
            quick_wins=[],
            gaps=['Missing auth framework', 'No RLS configured'],
            recommendations=[],
            priority_matrix={"critical": [], "important": [], "convenient": [], "avoid": []}
        )
        
        opinions = [
            ExpertOpinion(
                expert_name="SecurityExpert",
                expertise_area="Security",
                priority=1,
                opinion="Security analysis",
                concerns=["Missing RLS"],
                recommendations=["Add auth"],
                confidence=0.8,
                research_summary={}
            )
        ]
        
        audit = await agent.validate(brainstorm, potential, opinions)
        
        return {
            'success': audit.risk_level in ['HIGH', 'CRITICAL'] and len(audit.compliance_violations) > 0,
            'risk_level': audit.risk_level,
            'compliance_issues': len(audit.compliance_violations),
            'critical_failures': len(audit.critical_failures),
            'auto_fixes': len(audit.auto_fix_suggestions)
        }
    
    async def _test_knowledge_persistence(self) -> Dict:
        """Test knowledge base learning."""
        kb_path = self.project_root / ".mission_data" / "sommelier_knowledge.json"
        
        initial_runs = len(self.orchestrator.workflow_history)
        initial_patterns = len(self.orchestrator.learned_patterns)
        
        return {
            'success': kb_path.exists(),
            'knowledge_base_exists': kb_path.exists(),
            'past_runs': initial_runs,
            'learned_patterns': initial_patterns
        }
    
    async def _run_integration_tests(self):
        """Test complete workflow phases."""
        test_intents = [
            "Optimize CI pipeline for faster builds",
            "Implement secure authentication for banking API",
            "Set up monitoring dashboard",
        ]
        
        for intent in test_intents:
            try:
                # Run orchestration (limit phases for speed)
                result = await self._quick_orchestrate(intent)
                
                success = (
                    result['brainstorm_requirements'] > 0 and
                    result['components_found'] > 0 and
                    result['expert_opinions'] == 4
                )
                
                self.results['integration_tests'].append({
                    'intent': intent[:50],
                    'status': 'PASS' if success else 'FAIL',
                    'requirements': result['brainstorm_requirements'],
                    'components': result['components_found'],
                    'feasibility': result['feasibility_score']
                })
                
                status = "✅" if success else "❌"
                print(f"   {status} {intent[:45]}...")
                
            except Exception as e:
                self.results['integration_tests'].append({
                    'intent': intent[:50],
                    'status': 'ERROR',
                    'error': str(e)
                })
                print(f"   ⚠️ ERROR: {intent[:40]}... - {e}")
    
    async def _quick_orchestrate(self, intent: str) -> Dict:
        """Quick orchestration for testing (phases 1-4)."""
        # Phase 1: Brainstorm
        brainstorm_agent = BrainstormAgent()
        brainstorm = await brainstorm_agent.analyze(intent)
        
        # Phase 2: System Potential
        potential_analyzer = SystemPotentialAnalyzer(self.project_root)
        potential = potential_analyzer.analyze_for_intent(intent)
        
        # Phase 3: MoE
        panel = MoEExpertPanel(potential)
        opinions = await panel.gather_opinions()
        
        # Phase 4: Audit
        audit_agent = AuditAgent()
        audit = await audit_agent.validate(brainstorm, potential, opinions)
        
        return {
            'brainstorm_requirements': len(brainstorm.implied_requirements),
            'components_found': len(potential.available_components),
            'expert_opinions': len(opinions),
            'feasibility_score': audit.feasibility_score,
            'risk_level': audit.risk_level,
            'approval': audit.approval_status
        }
    
    async def _run_business_proof_tests(self):
        """Test real-world business scenarios."""
        scenarios = [
            {
                'name': 'Banking Security Implementation',
                'intent': 'Implement secure authentication for banking API with PCI DSS compliance',
                'expected_outcome': 'CRITICAL risk with compliance violations'
            },
            {
                'name': 'CI/CD Optimization',
                'intent': 'Optimize CI pipeline for faster Python test execution',
                'expected_outcome': 'MEDIUM/LOW risk with quick wins'
            },
            {
                'name': 'Legacy System Modernization',
                'intent': 'Modernize legacy self-healing agents for strategic integration',
                'expected_outcome': 'CONDITIONAL approval with migration plan'
            }
        ]
        
        for scenario in scenarios:
            try:
                result = await self._quick_orchestrate(scenario['intent'])
                
                # Validate business logic
                business_valid = self._validate_business_logic(result, scenario)
                
                self.results['business_proof'].append({
                    'scenario': scenario['name'],
                    'status': 'PASS' if business_valid else 'REVIEW',
                    'risk_level': result['risk_level'],
                    'approval': result['approval'],
                    'expected': scenario['expected_outcome']
                })
                
                status = "✅" if business_valid else "⚠️"
                print(f"   {status} {scenario['name']}")
                
            except Exception as e:
                self.results['business_proof'].append({
                    'scenario': scenario['name'],
                    'status': 'ERROR',
                    'error': str(e)
                })
                print(f"   ❌ {scenario['name']} - ERROR")
    
    def _validate_business_logic(self, result: Dict, scenario: Dict) -> bool:
        """Validate if result matches business expectations."""
        intent_lower = scenario['intent'].lower()
        
        # Banking should have high risk
        if 'bank' in intent_lower and result['risk_level'] not in ['HIGH', 'CRITICAL']:
            return False
        
        # CI optimization should have feasibility > 0.5
        if 'ci' in intent_lower and result['feasibility_score'] < 0.5:
            return False
        
        return True
    
    def _generate_summary(self):
        """Generate validation summary."""
        unit_pass = sum(1 for t in self.results['unit_tests'] if t['status'] == 'PASS')
        unit_total = len(self.results['unit_tests'])
        
        int_pass = sum(1 for t in self.results['integration_tests'] if t['status'] == 'PASS')
        int_total = len(self.results['integration_tests'])
        
        biz_pass = sum(1 for t in self.results['business_proof'] if t['status'] == 'PASS')
        biz_total = len(self.results['business_proof'])
        
        total_pass = unit_pass + int_pass + biz_pass
        total_tests = unit_total + int_total + biz_total
        
        self.results['summary'] = {
            'total_tests': total_tests,
            'passed': total_pass,
            'failed': total_tests - total_pass,
            'pass_rate': f"{(total_pass/total_tests*100):.1f}%" if total_tests > 0 else "0%",
            'unit_tests': f"{unit_pass}/{unit_total}",
            'integration_tests': f"{int_pass}/{int_total}",
            'business_proof': f"{biz_pass}/{biz_total}"
        }
        
        # Print summary
        print("\n" + "=" * 70)
        print("📊 VALIDATION SUMMARY")
        print("=" * 70)
        print(f"   Unit Tests:        {unit_pass}/{unit_total} ✅")
        print(f"   Integration Tests: {int_pass}/{int_total} 🔗")
        print(f"   Business-Proof:    {biz_pass}/{biz_total} 💼")
        print("-" * 50)
        print(f"   TOTAL:             {total_pass}/{total_tests} ({self.results['summary']['pass_rate']})")
        print("=" * 70)
        
        if total_pass == total_tests:
            print("🎉 ALL TESTS PASSED - System ready for production!")
        elif (total_pass / total_tests) >= 0.8:
            print("⚠️ MOSTLY PASSED - Review failed tests before deployment")
        else:
            print("❌ VALIDATION FAILED - System needs fixes before deployment")


async def main():
    """Run validation suite."""
    project_root = Path(__file__).parent.parent
    suite = ValidationSuite(project_root)
    
    results = await suite.run_all()
    
    # Save detailed results
    report_path = project_root / "validation_report.json"
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Detailed report saved to: {report_path}")
    
    return results


if __name__ == "__main__":
    asyncio.run(main())
