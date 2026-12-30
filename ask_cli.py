#!/usr/bin/env python3
"""
🤖 Ask CLI - Simple command-line interface for /ask commands
Usage: python ask_cli.py <AgentName> <Message>
       or: /ask <AgentName> <Message> (if alias is set up)

Interactive Chat Mode:
       python ask_cli.py <AgentName>
       Then type your messages in the terminal. Type 'exit' or 'quit' to end.
"""

import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv # Import load_dotenv

# Loop Prevention Constants
MAX_AGENT_RESPONSE_TIMEOUT = 60  # seconds
MAX_ADAPTER_TIMEOUT = 30  # seconds

# Load environment variables from .env file at the very beginning
load_dotenv()

# Add project root to path
PROJECT_ROOT = Path(__file__).parent

# Ensure PROJECT_ROOT is at the beginning of sys.path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Defensive: Remove PROJECT_ROOT / "src" if it was implicitly added by IDE/environment
# This prevents conflicts like 'src.src.core...'
src_path_in_sys_path = str(PROJECT_ROOT / "src")
if src_path_in_sys_path in sys.path:
    sys.path.remove(src_path_in_sys_path)

# Defensive: Remove any other problematic paths that might interfere with imports
# Based on previous debug output, this path is causing issues.
problematic_path = str(PROJECT_ROOT / "github_tool/master_somalier/src")
if problematic_path in sys.path:
    sys.path.remove(problematic_path)


# Import ValidationRequestSystem and AdapterAI
from src.tools.validation_request_system import ValidationRequestSystem
from src.tools.adapter_ai import AdapterAI

# Import both agent classes using the consistent 'src' prefix
from src.core.agents.shadow_sommelier_agent import ShadowSommelierAgent
# Enhanced Sommelier (knowledge base + goals + metrics + trust calibration)
from src.ai.agents.master_sommelier import MasterSommelierAgent
from src.core.agents.miss_lou_agent import MissLouAgent

# Import AgentFactory
from src.ai.agent_factory import AgentFactory

async def main():
    # Handle both "/ask AgentName Message" and "AgentName Message" formats
    # And now also "AgentName" for interactive chat
    if len(sys.argv) < 2:
        print("Usage: python ask_cli.py <AgentName> <Message>")
        print("Example: python ask_cli.py \"Shadow Master Sommelier\" \"Wer bist du?\"")
        print("Or for interactive chat: python ask_cli.py \"Master Sommelier\"")
        sys.exit(1)
    
    # Skip /ask if present
    args = sys.argv[1:]
    if args[0] == "/ask":
        args = args[1:]
    
    if len(args) < 1: # Agent name is now sufficient for interactive mode
        print("Error: Agent name required")
        print("Usage: python ask_cli.py <AgentName>")
        sys.exit(1)
    
    agent_name_input = args[0] # The name as provided by the user
    initial_message = " ".join(args[1:]) if len(args) > 1 else None

    # Initialize AgentFactory to get the correct LLM client
    agent_factory = AgentFactory()
    session_llm_client = agent_factory.get_primary_client()

    if not session_llm_client:
        print("🔴 CRITICAL: Could not get a primary LLM client from the AgentFactory.")
        print("   Please check your .env file for GROQ_API_KEY or FREE_LLM_API_KEY.")
        sys.exit(1)

    # Determine the target persona key for AdapterAI and which agent to instantiate
    target_persona_key = None
    active_agent_instance = None

    if "shadow master sommelier" in agent_name_input.lower():
        target_persona_key = "Shadow Master Sommelier"
        active_agent_instance = ShadowSommelierAgent(llm_client=session_llm_client) # Pass LLMClient
    elif "master sommelier" in agent_name_input.lower():
        target_persona_key = "Master Sommelier"
        active_agent_instance = MasterSommelierAgent(llm_client=session_llm_client) # Pass LLMClient
    elif "miss lou" in agent_name_input.lower():
        target_persona_key = "Miss Lou"
        active_agent_instance = MissLouAgent(llm_client=session_llm_client) # Pass LLMClient
    else:
        print(f"Error: Unknown agent persona '{agent_name_input}'. Cannot apply specific styling or find agent.")
        sys.exit(1)

    # Initialize Validation System and Adapter AI
    validation_system = ValidationRequestSystem()
    adapter_ai = AdapterAI(validation_system=validation_system, llm_client=session_llm_client) # Pass LLMClient to AdapterAI
    
    # Conversation history for AdapterAI pre-processing
    conversation_history = []

    print(f"\n--- Interactive Chat with {agent_name_input} ---")
    print("Type your message and press Enter. Type 'exit' or 'quit' to end the chat.")
    
    try:
        while True:
            if initial_message:
                raw_message = initial_message
                initial_message = None # Process initial message only once
            else:
                raw_message = input(f"\nDu ({target_persona_key}): ")
            
            if raw_message.lower() in ['exit', 'quit']:
                print("Chat ended. Auf Wiedersehen!")
                break

            if not raw_message.strip():
                continue

            # --- Pre-processing the user's message ---
            print(f"🤖 Adapter AI: Pre-processing your query...")
            try:
                preprocessed_result = await asyncio.wait_for(
                    adapter_ai.preprocess_query(raw_message, conversation_history=conversation_history),
                    timeout=MAX_ADAPTER_TIMEOUT
                )
            except asyncio.TimeoutError:
                print(f"⚠️ Adapter AI pre-processing timed out after {MAX_ADAPTER_TIMEOUT}s. Using raw message.")
                preprocessed_result = type('obj', (object,), {
                    'processed_text': raw_message,
                    'is_final': True,
                    'clarification_needed': None,
                    'original_validation_result': None
                })()

            if not preprocessed_result.is_final and preprocessed_result.clarification_needed:
                print(f"\n🤖 Adapter AI (Clarification Needed): {preprocessed_result.clarification_needed}")
                if preprocessed_result.original_validation_result:
                    print(f"Original query validation warnings: {', '.join(preprocessed_result.original_validation_result.warnings)}")
                conversation_history.append(f"User: {raw_message} (Clarification needed)")
                continue # Ask for next input
            
            message_for_agent = preprocessed_result.processed_text
            print(f"🤖 Adapter AI: Query refined for agent: '{message_for_agent}'")
            conversation_history.append(f"User (refined): {message_for_agent}")
            
            # --- ACTIVE AGENT RESPONSE ---
            # Call the actual agent's handle_message method with timeout protection
            try:
                raw_agent_response = await asyncio.wait_for(
                    active_agent_instance.handle_message(message_for_agent),
                    timeout=MAX_AGENT_RESPONSE_TIMEOUT
                )
            except asyncio.TimeoutError:
                print(f"⚠️ Agent response timed out after {MAX_AGENT_RESPONSE_TIMEOUT}s. Using fallback response.")
                raw_agent_response = "Es tut mir leid, aber ich benötige etwas mehr Zeit für diese Anfrage. Lassen Sie uns bitte einen Moment innehalten."
            # --- END ACTIVE AGENT RESPONSE ---

            # --- Post-processing the agent's response ---
            print(f"\n🤖 Adapter AI: Post-processing agent's response for persona '{target_persona_key}'...")
            try:
                postprocessed_result = await asyncio.wait_for(
                    adapter_ai.postprocess_response(
                        raw_response=raw_agent_response,
                        target_persona=target_persona_key, # Use the correctly identified persona key
                        original_query=message_for_agent # Pass the pre-processed query for context
                    ),
                    timeout=MAX_ADAPTER_TIMEOUT
                )
            except asyncio.TimeoutError:
                print(f"⚠️ Adapter AI post-processing timed out after {MAX_ADAPTER_TIMEOUT}s. Using raw agent response.")
                postprocessed_result = type('obj', (object,), {
                    'processed_text': raw_agent_response,
                    'is_final': True
                })()
            
            print(f"\n🤖 {agent_name_input}:")
            print(postprocessed_result.processed_text)
            conversation_history.append(f"Agent: {postprocessed_result.processed_text}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up async resources to prevent httpx '_state' AttributeError
        # This addresses the error: AttributeError: 'AsyncHttpxClientWrapper' object has no attribute '_state'
        try:
            if hasattr(session_llm_client, 'client') and session_llm_client.client:
                # Close any aiohttp sessions if present
                if hasattr(session_llm_client, '_aiohttp_session'):
                    await session_llm_client._aiohttp_session.close()
        except Exception as cleanup_error:
            # Ignore cleanup errors - they don't affect functionality
            pass

if __name__ == "__main__":
    asyncio.run(main())