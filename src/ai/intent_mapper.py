"""
Intent Mapper Sub-Agent v2

This module contains a specialized, fast AI agent whose sole purpose is to
classify the user's intent from their prompt. This allows the main orchestrator
to decide which tool or specialist to delegate the task to.

v2: Hybrid classification with Rule-Engine + LLM Fallback
Compatible with AgentRouter (InputCategory, SPECIALISTS_REGISTRY)
"""
import sys
import re
from pathlib import Path
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, ValidationError

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.ai.base_llm_client import BaseLLMClient
from src.core.agent_router import InputCategory, SPECIALISTS_REGISTRY
from src.utils.agent_log import log


class IntentResponse(BaseModel):
    """
    Defines the structured response for intent classification.
    Compatible with AgentRouter routing logic.
    """
    category: InputCategory = Field(..., description="The classified category matching AgentRouter.InputCategory")
    specialist: Optional[str] = Field(default=None, description="Specialist agent ID from SPECIALISTS_REGISTRY")
    confidence: float = Field(ge=0.0, le=1.0, default=0.7, description="Confidence score for approval logic")
    context_hints: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities and context")
    method: str = Field(default="llm", description="Classification method: 'rule' or 'llm'")


class IntentMapper:
    """
    A sub-agent that classifies user intent using Hybrid approach:
    - Fast Rule-Engine for 80% of clear cases (<50ms)
    - LLM Fallback for ambiguous cases (~1-2s)
    """

    def __init__(self, client: BaseLLMClient):
        """Initializes the IntentMapper with any AQUAL-compliant LLM client."""
        self.client = client
        self.knowledge_base = None
        if not self.client.is_available():
            log('IntentMapper', 'Initialized with unavailable client. Rules-only mode.', level='warning')

    def set_knowledge_base(self, kb):
        """Optional: Inject knowledge base for context enrichment."""
        self.knowledge_base = kb

    def classify_with_rules(self, prompt: str) -> Optional[IntentResponse]:
        """Fast regex-based classification for clear cases."""
        rules = [
            (r"(error|traceback|exception|ModuleNotFoundError|ImportError|SyntaxError)", 
             InputCategory.CODE, "error_analysis", 0.95),
            (r"(ci|workflow|github.?actions|pipeline|tests\.yml|\.github)", 
             InputCategory.CODE, "ci_optimization", 0.90),
            (r"(cache|pip.*install|dependency|requirements|venv|virtualenv)", 
             InputCategory.CODE, "dependency_optimizer", 0.85),
            (r"(build.?time|duration|latency|slow|performance|speed)", 
             InputCategory.DATA, "performance_analysis", 0.80),
            (r"(cost|price|budget|spend|\$|€|GB|memory|ram)", 
             InputCategory.DATA, "cost_analysis", 0.85),
            (r"(test.*fail|coverage|quality|pytest|unittest)", 
             InputCategory.TEST, "testing_agent", 0.88),
            (r"(pattern|best.?practice|architecture|design|refactor)", 
             InputCategory.KNOWLEDGE, "knowledge_agent", 0.82),
        ]
        
        prompt_lower = prompt.lower()
        for pattern, category, specialist, confidence in rules:
            if re.search(pattern, prompt_lower, re.I):
                log('IntentMapper', f'Rule matched: {pattern} -> {category.name}.{specialist}')
                return IntentResponse(
                    category=category,
                    specialist=specialist,
                    confidence=confidence,
                    context_hints={"matched_rule": pattern},
                    method="rule"
                )
        return None

    def map_user_intent(self, user_prompt: str, context: Optional[Dict] = None) -> IntentResponse:
        """LLM-based intent classification compatible with AgentRouter."""
        if not self.client.is_available():
            return IntentResponse(category=InputCategory.CODE, specialist=None, confidence=0.0, method="fallback")
        
        kb_context = ""
        if context and self.knowledge_base:
            try:
                recent = self.knowledge_base.get_recent_entries(tags=["project_state"], limit=3)
                if recent:
                    kb_context = f"\n\nProject Context: {recent}"
            except Exception:
                pass
        
        categories_list = ", ".join(c.name for c in InputCategory)
        system_prompt = f'''You are an Intent Classifier for a CI/CD optimization framework.
Classify the user prompt into ONE category: {categories_list}.

Categories:
- CODE: CI workflows, config files, code changes, dependencies, pip, pytest
- DATA: metrics, build times, costs, analytics, performance reports  
- TEST: test failures, coverage, quality gates, validation
- KNOWLEDGE: documentation, patterns, best practices, architecture

Respond with JSON: {{"category": "CODE", "specialist": "ci_optimization", "confidence": 0.85}}

Examples:
"pytest OOM error" → {{"category": "CODE", "specialist": "ci_optimization", "confidence": 0.92}}
"Build time +40%" → {{"category": "DATA", "specialist": "cost_analysis", "confidence": 0.78}}{kb_context}'''

        try:
            response = self.client.get_json_response(system_prompt, user_prompt)
            if not response.get('success'):
                log('IntentMapper', f'LLM error: {response.get("error")}', level='error')
                return IntentResponse(category=InputCategory.CODE, specialist=None, confidence=0.0, method="fallback")
            
            intent_data = response.get('content', {})
            category_str = intent_data.get('category', 'CODE')
            try:
                category = InputCategory[category_str]
            except KeyError:
                category = InputCategory.CODE
            
            return IntentResponse(
                category=category,
                specialist=intent_data.get('specialist'),
                confidence=float(intent_data.get('confidence', 0.7)),
                context_hints=intent_data.get('context_hints', {}),
                method="llm"
            )
            
        except Exception as e:
            log('IntentMapper', f'Error: {e}', level='error')
            return IntentResponse(category=InputCategory.CODE, specialist=None, confidence=0.0, method="fallback")

    def classify(self, prompt: str, context: Optional[Dict] = None, use_hybrid: bool = True) -> IntentResponse:
        """Main entry point: Rule-First, LLM-Fallback."""
        if use_hybrid:
            rule_result = self.classify_with_rules(prompt)
            if rule_result and rule_result.confidence >= 0.8:
                log('IntentMapper', f'Fast-path: {rule_result.category.name}')
                return rule_result
        
        log('IntentMapper', 'Falling back to LLM')
        return self.map_user_intent(prompt, context)


if __name__ == '__main__':
    print('--- 🚀 IntentMapper v2 Hybrid Health Check ---')
    try:
        from dotenv import load_dotenv
        from src.ai.grok_interface import GrokAPIClient
        
        load_dotenv(dotenv_path=PROJECT_ROOT / '.env')
        grok_client = GrokAPIClient()
        mapper = IntentMapper(client=grok_client)
        
        test_cases = [
            ("pytest failed with OOM", "CODE", "rule", 0.8),
            ("Build time increased 40%", "DATA", None, 0.0),
            ("What's the best pattern for caching?", "KNOWLEDGE", "rule", 0.8),
        ]
        
        for prompt, expected_category, expected_method, min_confidence in test_cases:
            print(f"\n📝 Testing: '{prompt}'")
            result = mapper.classify(prompt, use_hybrid=True)
            print(f"   → {result.category.name}.{result.specialist} @ {result.confidence:.2f} via {result.method}")
            assert result.category.name == expected_category
        
        print('\n✅ All hybrid classification tests passed!')
        
    except Exception as e:
        print(f'🔴 FAILED: {e}')
        import traceback
        traceback.print_exc()
