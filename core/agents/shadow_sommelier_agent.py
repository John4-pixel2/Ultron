import logging
from typing import Dict, Any, List, Tuple
from core.agents.base_agent import BaseAgent
from src.ai.agent_types import AgentType
from ai.unified_llm_client import UnifiedLLMClient
from core.orchestrator.swarm_orchestrator import SwarmOrchestrator
from src.tools.rag_interface import SommelierRAGInterface

logger = logging.getLogger(__name__)

class ShadowSommelierAgent(BaseAgent):
    def __init__(self,
                 unified_llm_client: UnifiedLLMClient,
                 rag_interface: SommelierRAGInterface,
                 swarm_orchestrator: SwarmOrchestrator,
                 agent_factory: Any): # AgentFactory instance itself
        super().__init__(AgentType.SHADOW_SOMMELIER, unified_llm_client)
        self.rag_interface = rag_interface
        self.swarm_orchestrator = swarm_orchestrator
        self.agent_factory = agent_factory

        logger.info(f"🍷 ShadowSommelierAgent initialized.")

    async def supervise_agents(self, user_query: str) -> Tuple[str, List[Dict]]:
        """
        Allows the Shadow Sommelier to act as a supervisor, understanding a natural language query,
        identifying relevant agents, coordinating them, and synthesizing their responses.
        """
        logger.info(f"Shadow Sommelier received supervision query: '{user_query}'")

        # Step 1: Use LLM to understand intent and identify potential agents
        intent_prompt = f"""
        Analyze the following user query and determine the primary intent and which AI agents
        (e.g., Developer, Architect, Triage, Code Auditor, Supabase, ReflectiveAnalyzer, TruthValidator, etc.)
        might be relevant to address it.
        Also, suggest a refined objective for the Swarm Orchestrator if coordination is needed.

        User Query: "{user_query}"

        Respond in JSON format with 'intent', 'relevant_agents' (list of AgentType strings),
        and 'orchestrator_objective' (string, if coordination is needed).
        Example:
        {{
            "intent": "code_analysis",
            "relevant_agents": ["Developer", "Code Auditor"],
            "orchestrator_objective": "Analyze the codebase for potential bugs and suggest improvements."
        }}
        """
        
        llm_response_json = await self.unified_llm_client.get_json_response(
            system_prompt="You are an expert AI agent intent classifier and agent router.",
            user_prompt=intent_prompt,
            model=self.model
        )

        intent = llm_response_json.get('intent', 'unknown')
        relevant_agent_types_str = llm_response_json.get('relevant_agents', [])
        orchestrator_objective = llm_response_json.get('orchestrator_objective', user_query)

        logger.info(f"LLM identified intent: '{intent}', relevant agents: {relevant_agent_types_str}")

        # Step 2: Coordinate agents via Swarm Orchestrator
        final_response = ""
        agent_outputs = []

        if orchestrator_objective:
            logger.info(f"Submitting objective to Swarm Orchestrator: '{orchestrator_objective}'")
            task_result, outputs = await self.swarm_orchestrator.execute_task(orchestrator_objective)
            final_response = f"Orchestrator completed task with result: {task_result.stage}. Success: {task_result.success}. Data: {task_result.data}"
            agent_outputs.extend(outputs)
        else:
            final_response = "No specific orchestrator objective identified for coordination."

        return final_response, agent_outputs

    async def handle_liora_instructions(self, instruction_query: str) -> str:
        """
        Understands and executes Liora-specific instructions by leveraging the RAG interface
        and potentially triggering specific actions.
        """
        logger.info(f"Shadow Sommelier received Liora instruction: '{instruction_query}'")

        # Step 1: Use RAG to retrieve relevant Liora knowledge (e.g., from Soul.md)
        rag_context = await self.rag_interface.query(instruction_query)
        
        if not rag_context:
            return "Could not find relevant Liora knowledge for your query."

        # Step 2: Use LLM to interpret the instruction with the retrieved context
        liora_prompt = f"""
        You are the Shadow Sommelier, an expert in Liora's philosophy and strategies.
        Based on the following Liora-specific knowledge and the user's instruction,
        provide a detailed explanation or suggest an action plan.

        Liora Knowledge Context:
        {rag_context}

        User Instruction: "{instruction_query}"

        Consider concepts like 'Soul.md', 'Ornamentik', and 'Rodeo strategies'.
        """
        
        llm_response = await self.unified_llm_client.get_text_response(
            system_prompt="You are an expert in Liora's philosophy and strategies.",
            user_prompt=liora_prompt,
            model=self.model
        )
        
        return llm_response.get('content', "Failed to process Liora instruction.")