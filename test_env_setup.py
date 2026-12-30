"""
Test script to verify environment setup for the AI framework.
"""

import os

from dotenv import load_dotenv
from src.ai.agent_factory import AgentFactory
from src.ai.grok_interface import GrokAPIClient


def test_environment(env: str):
    """Test the environment configuration."""
    print(f"\n=== Testing {env.upper()} environment ===")
    env_file = f".env.{env}"
    if os.path.exists(env_file):
        load_dotenv(env_file)
    print("\nTesting Grok client:")
    grok_client = GrokAPIClient(env=env)
    print(f"Client available: {grok_client.is_available()}")
    print(f"Environment: {grok_client.environment}")
    print(f"Model: {grok_client.model}")
    print(f"Sandbox mode: {grok_client.sandbox_mode}")
    print("\nTesting AgentFactory:")
    factory = AgentFactory(env=env)
    print(f"Available clients: {[c.client_name for c in factory.clients]}")
    primary = factory.get_primary_client()
    if primary:
        print(f"Primary client: {primary.client_name}")
        print(f"Client health: {factory.get_health_summary()}")
    else:
        print("No primary client available")


if __name__ == "__main__":
    test_environment("development")
    test_environment("production")
