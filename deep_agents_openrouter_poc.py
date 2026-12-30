#!/usr/bin/env python3
"""
Deep Agents Proof-of-Concept with OpenRouter API
Testing both free and paid models through OpenRouter
"""

import os
import sys

sys.path.append("venv_deepagents/lib/python3.13/site-packages")

from deepagents import create_deep_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI


def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"


def analyze_code(file_path: str) -> str:
    """Analyze a Python file for potential improvements."""
    try:
        with open(file_path, "r") as f:
            content = f.read()
        return f"File {file_path} contains {len(content)} characters of Python code."
    except Exception as e:
        return f"Error analyzing {file_path}: {e}"


def test_openrouter_deep_agents():
    print("🧠 Deep Agents Proof-of-Concept mit OpenRouter")
    print("=" * 60)

    # OpenRouter API Configuration
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    if not OPENROUTER_API_KEY:
        print("❌ OPENROUTER_API_KEY nicht gesetzt")
        print("📝 Setze es mit: export OPENROUTER_API_KEY=your_key")
        return

    print("✅ OpenRouter API Key gefunden")

    # Test different models through OpenRouter
    models_to_test = [
        {
            "name": "Google Gemini Pro (Free)",
            "model": ChatGoogleGenerativeAI(model="gemini-pro"),
            "api_key": "GOOGLE_API_KEY",
        },
        {
            "name": "OpenRouter Free Model",
            "model": ChatOpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=OPENROUTER_API_KEY,
                model="meta-llama/llama-3.2-3b-instruct:free",  # Free model
            ),
            "api_key": None,
        },
        {
            "name": "OpenRouter Premium Model",
            "model": ChatOpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=OPENROUTER_API_KEY,
                model="anthropic/claude-3.5-sonnet",  # Premium model
            ),
            "api_key": None,
        },
    ]

    tools = [get_weather, analyze_code]

    for model_config in models_to_test:
        print(f"\n🔄 Teste: {model_config['name']}")
        print("-" * 40)

        try:
            # Check for required API keys
            if model_config["api_key"] and not os.getenv(model_config["api_key"]):
                print(f"⚠️  {model_config['api_key']} nicht gesetzt - überspringe")
                continue

            # Create Deep Agent with specific model
            agent = create_deep_agent(
                model=model_config["model"],
                tools=tools,
                system_prompt="You are a helpful banking and coding assistant.",
            )

            # Test 1: Simple task
            print("📝 Test 1: Einfache Anfrage...")
            result1 = agent.invoke(
                {
                    "messages": [
                        {"role": "user", "content": "What's the weather in Berlin?"}
                    ]
                }
            )
            print(f"✅ Antwort: {str(result1)[:100]}...")

            # Test 2: Code analysis task
            print("📝 Test 2: Code-Analyse...")
            result2 = agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": "Analyze the file deep_agents_analysis.py",
                        }
                    ]
                }
            )
            print(f"✅ Analyse: {str(result2)[:100]}...")

            # Test 3: Complex planning task
            print("📝 Test 3: Komplexe Planung...")
            result3 = agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": "Plan a security audit for our banking system",
                        }
                    ]
                }
            )
            print(f"✅ Plan: {str(result3)[:100]}...")

            print(f"🎉 {model_config['name']} erfolgreich!")

        except Exception as e:
            print(f"❌ Fehler bei {model_config['name']}: {str(e)[:100]}...")


def compare_with_custom_implementation():
    print("\n🔄 Vergleich mit unserer Custom-Implementierung")
    print("=" * 60)

    print("\n📋 UNSERE AKTUELLE IMPLEMENTIERUNG:")
    current_features = [
        "✅ Custom AI Developer Team mit spezialisierten Agenten",
        "✅ Harvester für Datensammlung",
        "✅ Banking Authentication Framework",
        "✅ Security Monitoring System",
        "✅ Eigene Task-Management-Systeme",
        "✅ File System Operations",
    ]

    for feature in current_features:
        print(f"  {feature}")

    print("\n📋 DEEP AGENTS FEATURES:")
    deep_agents_features = [
        "✅ Integrierte Planungs-Tools (write_todos)",
        "✅ Sub-Agent Spawning für spezialisierte Aufgaben",
        "✅ Langzeit-Gedächtnis über Konversationen",
        "✅ Kontext-Management für große Aufgaben",
        "✅ Pluggable Backends (In-Memory, Local, Sandbox)",
        "✅ Produktionreif von LangChain-Team",
    ]

    for feature in deep_agents_features:
        print(f"  {feature}")

    print("\n⚖️ BEWERTUNG:")
    print("🎯 DEEP AGENTS IST BESSER FÜR:")
    print("  • Komplexe Aufgabenplanung")
    print("  • Standardisierte Agent-Kommunikation")
    print("  • Langzeit-Lernfähigkeit")
    print("  • Production-Ready Architektur")

    print("\n🎯 UNSERE IMPLEMENTATION IST BESSER FÜR:")
    print("  • Banking-spezifische Logik")
    print("  • Leichte Anpassbarkeit")
    print("  • Keine externen API-Abhängigkeiten")
    print("  • Performance-optimiert für unsere Use-Cases")


def integration_recommendation():
    print("\n🚀 SCHrittWEISE INTEGRATIONSEMPFEHLUNG")
    print("=" * 60)

    steps = [
        {
            "phase": "Phase 1: Proof-of-Concept",
            "tasks": [
                "OpenRouter API Key einrichten",
                "Deep Agents mit Free Model testen",
                "Einfache Banking-Aufgaben automatisieren",
            ],
            "timeline": "1-2 Tage",
        },
        {
            "phase": "Phase 2: Feature-Vergleich",
            "tasks": [
                "Performance-Vergleich mit Custom-Implementation",
                "Kosten-Nutzen-Analyse durchführen",
                "Bestehende Agenten migrieren oder integrieren",
            ],
            "timeline": "1 Woche",
        },
        {
            "phase": "Phase 3: Pilot-Integration",
            "tasks": [
                "Security Audit Agent mit Deep Agents",
                "Customer Service Workflow automatisieren",
                "Langzeit-Gedächtnis für Kundeninteraktionen",
            ],
            "timeline": "2-3 Wochen",
        },
        {
            "phase": "Phase 4: Voll-Integration",
            "tasks": [
                "Hybrid-System entwickeln",
                "Bestehende Systeme schrittweise ersetzen",
                "Production Deployment",
            ],
            "timeline": "1-2 Monate",
        },
    ]

    for step in steps:
        print(f"\n📋 {step['phase']} ({step['timeline']})")
        for task in step["tasks"]:
            print(f"  • {task}")


def main():
    print("🧠 DEEP AGENTS MIT OPENROUTER - KOMPLETTANALYSE")
    print("=" * 60)

    # Test Deep Agents with different models
    test_openrouter_deep_agents()

    # Compare with our implementation
    compare_with_custom_implementation()

    # Provide integration recommendations
    integration_recommendation()

    print("\n🎯 FAZIT:")
    print("✅ OpenRouter ist EXZELLENT für Deep Agents!")
    print("• Free Models verfügbar für Entwicklung")
    print("• Premium Models für Production")
    print("• OpenAI-kompatibles API - einfache Integration")
    print("• Kostenkontrolle durch Pay-per-Token")
    print("• Keine Vendor Lock-in möglich")


if __name__ == "__main__":
    main()
