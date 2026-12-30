"""
Demonstration of a Wächter (Guardian) Agent orchestrating a multi-step plan.

This experiment tests an agent's ability to:
1. Follow a sequence of instructions.
2. Use multiple, different tools (agents).
3. Pass information from one step to the next without overloading the context window.
"""

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

DEMO_ROOT = Path(__file__).parent
PROJECT_ROOT = DEMO_ROOT.parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.config.config_loader import load_secrets_into_environment

load_secrets_into_environment()
if __name__ == "__main__":
    try:
        from autogen import AssistantAgent, UserProxyAgent
        from src.ai.agent_factory import AgentFactory
    except Exception as e:
        print(
            f"🔴 FATAL: Could not import core AI modules. Ensure autogen is installed. Error: {e}",
            file=sys.stderr,
        )
        sys.exit(1)
try:
    from src.ai.database_agent import DatabaseAgent
    from src.ai.retrieval_agent import RetrievalAgent

    if __name__ == "__main__":
        retrieval_agent_instance = RetrievalAgent()
    db_agent_instance = DatabaseAgent()
    print("✅ Real agents loaded successfully")
except Exception as e:
    print(f"⚠️  Real agents failed: {e}")

    class MockRetrievalAgent:

        def fetch_and_summarize(self, url):
            return {
                "status": "success",
                "message": "Mock fetch successful",
                "data": [{"id": 1, "title": "Mock Product"}],
            }

    class MockDatabaseAgent:

        def insert_data(self, table_name, data):
            return {
                "status": "success",
                "message": "Mock insert successful",
                "count": len(data) if isinstance(data, list) else 1,
            }

    retrieval_agent_instance = MockRetrievalAgent()
    db_agent_instance = MockDatabaseAgent()
    print("✅ Mock agents created")


def get_llm_config():
    """
    Uses the AgentFactory to get a verified LLM config for AutoGen.
    This is the single source of truth for AI configuration.
    """
    factory = AgentFactory()
    agents = factory.create_agents()
    if not agents or "developer" not in agents:
        raise RuntimeError("AgentFactory failed to create a 'developer' agent.")
    client = agents["developer"].client
    return [
        {
            "model": client.model,
            "api_key": client.api_key,
            "base_url": client.base_url if hasattr(client, "base_url") else None,
        }
    ]


def extract_data_from_url(url: str) -> str:
    """Wrapper function to make the RetrievalAgent's method available as a tool."""
    print(f"\n--- Tool 'extract_data_from_url' called with URL: {url} ---")
    try:
        result = retrieval_agent_instance.fetch_and_summarize(url)
        return json.dumps(result)
    except Exception as e:
        print(f"⚠️  Retrieval failed: {e}")
        return json.dumps({"products": []})


def insert_data_to_db(products_json: str) -> str:
    """Wrapper function for the DatabaseAgent."""
    print(f"\n--- Tool 'insert_data_to_db' called with data ---")
    try:
        data = json.loads(products_json)
        products = data.get("products", [])
        if not products:
            return "Error: No 'products' key found in the provided JSON data."
        result = db_agent_instance.insert_data("products", products)
        return result.get("message", "Database operation completed.")
    except (json.JSONDecodeError, TypeError) as e:
        return f"Error: Input was not a valid JSON string. Details: {e}"


try:
    waechter = AssistantAgent(
        name="Waechter_Demo_Manager",
        system_message="You are a project manager for a demo.\n        Your goal is to first extract data, then insert it into a database.\n        1. Call the `extract_data_from_url` tool with the URL 'https://dummyjson.com/products'.\n        2. The tool will return a JSON string containing a 'products' key.\n        3. You MUST call the `insert_data_to_db` tool with this EXACT, UNMODIFIED JSON string as the `products_json` argument.\n        4. Report the final status based on the output of the `insert_data_to_db` tool.\n        Do not ask for permission, execute the plan precisely.\n        ",
        llm_config={
            "config_list": get_llm_config(),
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "extract_data_from_url",
                        "description": "Extracts and summarizes product data from a URL.",
                        "parameters": {
                            "type": "object",
                            "properties": {"url": {"type": "string"}},
                            "required": ["url"],
                        },
                    },
                },
                {
                    "type": "function",
                    "function": {
                        "name": "insert_data_to_db",
                        "description": "Inserts a list of products into the database.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "products_json": {
                                    "type": "string",
                                    "description": "A JSON string representing a list of products.",
                                }
                            },
                            "required": ["products_json"],
                        },
                    },
                },
            ],
        },
    )
    user_proxy = UserProxyAgent(
        name="User_Proxy",
        human_input_mode="NEVER",
        is_termination_msg=lambda x: isinstance(x.get("content"), str)
        and ("Successfully" in x["content"] or "Error:" in x["content"]),
        code_execution_config=False,
        function_map={
            "extract_data_from_url": extract_data_from_url,
            "insert_data_to_db": insert_data_to_db,
        },
    )
    print("✅ Global agents created successfully for demo and testing.")
except (RuntimeError, Exception) as e:
    print(f"🔴 FATAL: Could not initialize global agents. Reason: {e}")
    user_proxy = MagicMock()
    waechter = MagicMock()
if __name__ == "__main__":
    print("--- Starting Wächter Demo Orchestration ---")
    try:
        user_proxy.initiate_chat(
            waechter,
            message="Start the demo: extract data from dummyjson.com and insert it into the database.",
        )
    except (RuntimeError, Exception) as e:
        print(f"🔴 Demo HALTED: Could not initialize agents. Reason: {e}")
    print("--- Wächter Demo Orchestration Finished ---")
