import asyncio
import logging
import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

# Assuming ValidationRequestSystem and ValidationResult are available
from src.tools.validation_request_system import ValidationRequestSystem, ValidationResult, ValidationLevel, ValidationType

logger = logging.getLogger(__name__)

@dataclass
class AdapterAIResult:
    """Result of an Adapter AI operation (pre-processing or post-processing)"""
    processed_text: str
    is_final: bool = True  # True if ready for agent/user, False if clarification needed
    clarification_needed: Optional[str] = None
    original_validation_result: Optional[ValidationResult] = None # Store validation result for context

class AdapterAI:
    """
    Intelligent Adapter AI for pre-processing user queries and post-processing agent responses.
    Ensures queries are valid and responses maintain persona/style.
    """
    def __init__(self, validation_system: ValidationRequestSystem, llm_client: Any = None): # llm_client is optional for now
        self.validation_system = validation_system
        self.llm_client = llm_client # Placeholder for your LLM integration
        self.persona_configs: Dict[str, Dict[str, str]] = {
            "Master Sommelier": {
                "tone": "sophisticated, expert, refined, slightly formal",
                "style": "uses elegant vocabulary, provides insightful analysis, avoids slang, may use wine-related metaphors appropriately",
                "language": "German, English" # Example, could be dynamic
            },
            # Add other agent personas here
        }

    async def _call_llm(self, prompt: str, temperature: float = 0.7, max_tokens: int = 500) -> str:
        """Helper to call the underlying LLM (replace with actual LLM integration)"""
        # This is a placeholder. In a real implementation, you'd call your LLM API here.
        # For demonstration, we'll simulate a response.
        logger.info(f"Calling LLM with prompt (first 200 chars): {prompt[:200]}...")
        await asyncio.sleep(0.1) # Simulate network delay

        # NOTE: preprocess prompts contain "CLARIFICATION:" in the template
        # instructions, so "Refined Query:" must be checked FIRST.
        if "Refined Query:" in prompt:
            # For pre-processing, simulate a refined query
            raw_query_match = re.search(r'Raw Query: "(.*?)"', prompt, re.DOTALL)
            raw_query = raw_query_match.group(1) if raw_query_match else ""

            # Simple refinement logic for demo
            if not any(word in raw_query.lower() for word in ["kontext", "context", "hintergrund", "ziel", "bezüglich", "betreffend", "situation", "szenario"]):
                raw_query = f"Kontext: Eine allgemeine Anfrage. {raw_query}"
            if not any(word in raw_query.lower() for word in ["ziel", "objective", "aufgabe", "task", "zweck", "ergebnis", "erwarte", "bitte", "soll"]):
                raw_query = f"{raw_query} Ziel: Bitte gib eine detaillierte Antwort."
            if not any(char in raw_query for char in ['.', '!', '?']):
                raw_query = f"{raw_query}."
            return raw_query
        elif "CLARIFICATION:" in prompt:
            # Simple heuristic for demo: if prompt asks for clarification, return a clarification
            return "CLARIFICATION: Could you provide more details on the specific aspect of natural language processing you're interested in?"
        elif "Refined Response:" in prompt:
            # For post-processing, simulate styling
            raw_response_match = re.search(r'Raw Agent Response:\n"(.*?)"', prompt, re.DOTALL)
            raw_response = raw_response_match.group(1) if raw_response_match else ""
            persona_tone_match = re.search(r'Tone: (.*?)\n', prompt)
            persona_tone = persona_tone_match.group(1) if persona_tone_match else "professional"

            # Simple styling for demo
            if "Master Sommelier" in prompt:
                return f"Ah, a discerning palate has indeed revealed that while the system possesses the robust structure, its natural language processing, much like a young vintage, holds promise for refinement. {raw_response.strip()} This would undoubtedly elevate its bouquet and complexity."
            else:
                return f"Styled ({persona_tone}): {raw_response.strip()}"
        return prompt # Fallback

    async def preprocess_query(self, raw_query: str, conversation_history: Optional[List[str]] = None) -> AdapterAIResult:
        """
        Pre-processes a raw user query to ensure it's valid and well-structured for agents.
        May return a clarification question if the query is too ambiguous.
        """
        logger.info(f"Pre-processing raw query: '{raw_query}'")

        # Step 1: Initial validation of the raw query
        initial_validation = self.validation_system.validate_question(raw_query, level=ValidationLevel.MINIMAL)
        if initial_validation.is_valid and initial_validation.trust_score >= 0.7: # If already good enough
            return AdapterAIResult(processed_text=raw_query, original_validation_result=initial_validation)

        # Step 2: Use LLM to refine the query
        prompt = self._build_preprocess_prompt(raw_query, conversation_history, initial_validation)
        llm_refined_query = await self._call_llm(prompt)

        if llm_refined_query.startswith("CLARIFICATION:"):
            return AdapterAIResult(
                processed_text=raw_query, # Keep original for context if clarification needed
                is_final=False,
                clarification_needed=llm_refined_query.replace("CLARIFICATION:", "").strip(),
                original_validation_result=initial_validation
            )

        # Step 3: Validate the LLM-refined query
        final_validation = self.validation_system.validate_question(llm_refined_query, level=ValidationLevel.STANDARD)

        if not final_validation.is_valid:
            # If LLM couldn't fix it, or introduced new issues, ask for clarification
            clarification = f"I'm still having trouble understanding your request clearly. The refined query '{llm_refined_query}' failed validation with warnings: {', '.join(final_validation.warnings)}. Could you rephrase or provide more context?"
            return AdapterAIResult(
                processed_text=raw_query,
                is_final=False,
                clarification_needed=clarification,
                original_validation_result=final_validation
            )

        logger.info(f"Query successfully pre-processed: '{llm_refined_query}'")
        return AdapterAIResult(processed_text=llm_refined_query, original_validation_result=final_validation)

    def _build_preprocess_prompt(self, raw_query: str, conversation_history: Optional[List[str]], validation_result: ValidationResult) -> str:
        """Constructs the prompt for the pre-processing LLM."""
        history_str = "\nConversation History:\n" + "\n".join(conversation_history) if conversation_history else ""
        warnings_str = "\nPrevious Validation Warnings:\n" + "\n".join(validation_result.warnings) if validation_result.warnings else ""

        prompt = f"""
You are an intelligent AI assistant designed to refine user queries for a sophisticated multi-agent system. Your task is to ensure that every query is clear, contextualized, and explicitly states its objective.

Here's the raw user query:
"{raw_query}"
{history_str}
{warnings_str}

Here are the common issues that queries might have, and how to address them:
- **Missing Context:** If the query lacks background information, try to infer it from the query itself or state that context is needed. If you infer, clearly mark it (e.g., "Kontext: [inferred context]").
- **Unclear Objective:** Ensure the query explicitly states what the user wants to achieve or what kind of output they expect. Rephrase if necessary.
- **Lack of Structure/Punctuation:** Add appropriate punctuation (periods, question marks) and ensure the query forms complete, coherent sentences.
- **Ambiguity:** If the query is ambiguous, rephrase it to be more precise.

Your output should be a refined query that is ready for processing by an expert agent. If you cannot fully resolve ambiguity or missing critical information, you may include a brief, polite clarification question for the user at the end, prefixed with "CLARIFICATION:".

Example of a good refined query:
"Kontext: Wir möchten die Effizienz des Swarm-Orchestrators verbessern. Ziel: Analysiere die aktuelle Implementierung und schlage konkrete Verbesserungen für die Verarbeitung natürlicher Sprache vor. Welche Schritte sind dafür notwendig?"

Now, refine the following query. If a clarification is needed, state it clearly.

Raw Query: "{raw_query}"

Refined Query:
"""
        return prompt

    async def postprocess_response(self, raw_response: str, target_persona: str, original_query: str) -> AdapterAIResult:
        """
        Post-processes an agent's raw response to ensure it matches the target persona's tone and style.
        """
        logger.info(f"Post-processing raw response for persona '{target_persona}'")

        persona_config = self.persona_configs.get(target_persona)
        if not persona_config:
            logger.warning(f"No persona configuration found for '{target_persona}'. Returning raw response.")
            return AdapterAIResult(processed_text=raw_response)

        prompt = self._build_postprocess_prompt(raw_response, persona_config, original_query)
        llm_styled_response = await self._call_llm(prompt)

        # Optional: Validate the styled response for general quality/completeness
        final_validation = self.validation_system.validate_answer(llm_styled_response, original_query, level=ValidationLevel.STANDARD)
        if not final_validation.is_valid:
            logger.warning(f"Post-processed response failed validation: {final_validation.warnings}. Returning LLM styled response anyway.")
            # Decide if you want to try to re-style or just return as is with a warning
            pass

        logger.info(f"Response successfully post-processed for persona '{target_persona}'.")
        return AdapterAIResult(processed_text=llm_styled_response, original_validation_result=final_validation)

    def _build_postprocess_prompt(self, raw_response: str, persona_config: Dict[str, str], original_query: str) -> str:
        """Constructs the prompt for the post-processing LLM."""
        tone = persona_config.get("tone", "professional and helpful")
        style = persona_config.get("style", "clear, concise, and well-structured")
        language = persona_config.get("language", "the original language of the query")

        prompt = f"""
You are an expert editor and stylist for AI agent responses. Your task is to take a raw response from an AI agent and refine it to match a specific persona, tone, and style, ensuring it directly addresses the original query.

Original User Query: "{original_query}"

Raw Agent Response:
"{raw_response}"

Target Persona Requirements:
- Tone: {tone}
- Style: {style}
- Language: {language}

Please refine the raw agent response according to these requirements. Ensure the response is coherent, addresses the query comprehensively, and embodies the specified persona. Do not add any conversational filler or introductions; just provide the refined response.

Refined Response:
"""
        return prompt
