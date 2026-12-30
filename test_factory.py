"""
Test script for AgentFactory and its components.
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)
project_root = Path(__file__).parent.resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
try:
    from dotenv import load_dotenv

    load_dotenv()
    logger.info("Loaded environment variables from .env file")
except ImportError:
    logger.warning("python-dotenv not installed, using system environment variables")
try:
    from src.ai.agent_factory import AgentFactory

    logger.info("Successfully imported AgentFactory")
except ImportError as e:
    logger.error(f"Failed to import AgentFactory: {e}")
    sys.exit(1)


def print_health_summary(health):
    """Print a formatted health summary."""
    print("\n" + "=" * 50)
    print("HEALTH SUMMARY")
    print("=" * 50)
    for client, status in health.items():
        print(f"\n{client}:")
        for key, value in status.items():
            if key == "last_checked":
                from datetime import datetime

                value = datetime.fromtimestamp(value).strftime("%Y-%m-%d %H:%M:%S")
            print(f"  {key}: {value}")
    print("\n" + "=" * 50 + "\n")


async def test_agent_factory():
    """Test the AgentFactory initialization and client availability."""
    logger.info("Initializing AgentFactory...")
    try:
        factory = AgentFactory(env=os.getenv("ENV", "development"))
        logger.info("AgentFactory initialized successfully")
        logger.info("\n=== Initial Health Status ===")
        health = factory.get_health_summary()
        print_health_summary(health)
        logger.info("\n=== Getting Primary Client ===")
        primary_client = factory.get_primary_client()
        if primary_client and hasattr(primary_client, "client_name"):
            logger.info(
                f"Primary client: {primary_client.client_name} (Model: {primary_client.model})"
            )
            logger.info("\n=== Testing Text Response ===")
            try:
                response = primary_client.get_text_response(
                    system_prompt="You are a helpful assistant.",
                    user_prompt="Say hello and tell me what model you're running on.",
                )
                if response and response.get("success"):
                    logger.info("\n=== Response Received ===")
                    print("\n" + "=" * 50)
                    print(response.get("content", "No content in response"))
                    print("=" * 50 + "\n")
                else:
                    error_msg = (
                        response.get("error", "Unknown error")
                        if response
                        else "No response"
                    )
                    logger.error(f"Error getting response: {error_msg}")
            except Exception as e:
                logger.error(f"Error during API call: {str(e)}", exc_info=True)
        else:
            logger.warning("No primary client available!")
        logger.info("\n=== Final Health Status ===")
        health = factory.get_health_summary()
        print_health_summary(health)
    except Exception as e:
        logger.error(f"Failed to initialize AgentFactory: {str(e)}", exc_info=True)
        return False
    return True


if __name__ == "__main__":
    os.environ.setdefault("ENV", "development")
    asyncio.run(test_agent_factory())
