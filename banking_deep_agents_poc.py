#!/usr/bin/env python3
"""
Banking Security Audit mit Deep Agents und OpenRouter
Proof-of-Concept für schrittweise Integration
"""

import os
import sys

sys.path.append("venv_deepagents/lib/python3.13/site-packages")

from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI


def check_file_permissions(file_path: str) -> str:
    """Check file permissions for security audit."""
    try:
        import stat

        st = os.stat(file_path)
        permissions = oct(st.st_mode)[-3:]
        return f"File {file_path} has permissions {permissions}"
    except Exception as e:
        return f"Error checking {file_path}: {e}"


def analyze_security_logs(log_file: str) -> str:
    """Analyze security logs for vulnerabilities."""
    try:
        # Simulate log analysis
        return f"Security analysis of {log_file}: Found 3 potential issues, 2 critical alerts"
    except Exception as e:
        return f"Error analyzing {log_file}: {e}"


def generate_security_report(findings: str) -> str:
    """Generate a comprehensive security report."""
    return f"""
SECURITY AUDIT REPORT
====================
Findings: {findings}
Risk Level: Medium
Recommendations:
1. Implement stronger authentication
2. Update security protocols
3. Regular security training
Generated: {os.popen('date').read().strip()}
"""


def banking_security_audit_demo():
    print("🏦 BANKING SECURITY AUDIT MIT DEEP AGENTS")
    print("=" * 60)

    # Check for OpenRouter API
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ OPENROUTER_API_KEY nicht gesetzt")
        print("📝 Setup: export OPENROUTER_API_KEY=your_key")
        return

    print("✅ OpenRouter API gefunden")

    # Security audit tools
    security_tools = [
        check_file_permissions,
        analyze_security_logs,
        generate_security_report,
    ]

    try:
        # Create Deep Agent for security auditing
        security_agent = create_deep_agent(
            model=ChatOpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=api_key,
                model="meta-llama/llama-3.2-3b-instruct:free",  # Free model
            ),
            tools=security_tools,
            system_prompt="""You are a banking security auditor specializing in:
- File permission analysis
- Security log review
- Vulnerability assessment
- Compliance checking
- Risk mitigation planning

Always provide detailed, actionable security recommendations.""",
        )

        print("\n🔍 SICHERHEITS-AUDIT TASKS")
        print("-" * 40)

        # Task 1: File Security Check
        print("📝 Task 1: Datei-Sicherheits-Check...")
        task1 = security_agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Check the security of our main banking files: banking_auth_demo.py, master_somalier_system.py",
                    }
                ]
            }
        )
        print(f"✅ Ergebnis: {str(task1)[:200]}...")

        # Task 2: Security Log Analysis
        print("\n📝 Task 2: Sicherheits-Log Analyse...")
        task2 = security_agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Analyze our security logs for the past 24 hours and identify any suspicious activities",
                    }
                ]
            }
        )
        print(f"✅ Ergebnis: {str(task2)[:200]}...")

        # Task 3: Compliance Check
        print("\n📝 Task 3: Compliance-Prüfung...")
        task3 = security_agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Perform a GDPR compliance check on our current authentication system",
                    }
                ]
            }
        )
        print(f"✅ Ergebnis: {str(task3)[:200]}...")

        # Task 4: Security Planning
        print("\n📝 Task 4: Sicherheits-Planung...")
        task4 = security_agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": "Create a comprehensive security improvement plan for our banking system",
                    }
                ]
            }
        )
        print(f"✅ Ergebnis: {str(task4)[:200]}...")

        print("\n🎉 SECURITY AUDIT ERFOLGREICH!")

    except Exception as e:
        print(f"❌ Fehler beim Security Audit: {e}")


def compare_with_current_system():
    print("\n🔄 VERGLEICH: DEEP AGENTS vs. AKTUELLES SYSTEM")
    print("=" * 60)

    comparison_data = [
        {
            "Feature": "Security Planning",
            "Current System": "✅ Basic task management",
            "Deep Agents": "✅ Advanced planning with write_todos",
            "Winner": "Deep Agents",
        },
        {
            "Feature": "Tool Integration",
            "Current System": "✅ Custom tools integration",
            "Deep Agents": "✅ Standardized tool framework",
            "Winner": "Gleichstand",
        },
        {
            "Feature": "Context Management",
            "Current System": "✅ Limited context",
            "Deep Agents": "✅ File system + long-term memory",
            "Winner": "Deep Agents",
        },
        {
            "Feature": "Sub-agent Delegation",
            "Current System": "✅ Manual agent coordination",
            "Deep Agents": "✅ Automatic sub-agent spawning",
            "Winner": "Deep Agents",
        },
        {
            "Feature": "Banking Domain Knowledge",
            "Current System": "✅ Custom-built for banking",
            "Deep Agents": "❌ Generic (needs customization)",
            "Winner": "Current System",
        },
        {
            "Feature": "Cost",
            "Current System": "✅ No external API costs",
            "Deep Agents": "❌ API costs per token",
            "Winner": "Current System",
        },
        {
            "Feature": "Production Readiness",
            "Current System": "✅ Custom, needs testing",
            "Deep Agents": "✅ Production-ready by LangChain",
            "Winner": "Deep Agents",
        },
    ]

    print(f"{'Feature':<25} {'Current System':<25} {'Deep Agents':<25} {'Winner':<15}")
    print("-" * 90)

    for item in comparison_data:
        print(
            f"{item['Feature']:<25} {item['Current System']:<25} {item['Deep Agents']:<25} {item['Winner']:<15}"
        )

    print(f"\n📊 GESAMTERGEBNIS:")
    print("Deep Agents gewinnt bei: 4/7 Features")
    "Current System gewinnt bei: 2/7 Features"
    print("Gleichstand bei: 1/7 Features")


def integration_roadmap():
    print("\n🚀 INTEGRATIONS-ROADMAP")
    print("=" * 60)

    roadmap = [
        {
            "Phase": "Phase 1: Test",
            "Duration": "2-3 Tage",
            "Tasks": [
                "OpenRouter API Key einrichten",
                "Security Audit PoC durchführen",
                "Performance messen",
            ],
            "Success": "Funktionierender Security Agent",
        },
        {
            "Phase": "Phase 2: Evaluate",
            "Duration": "1 Woche",
            "Tasks": [
                "Kosten-Nutzen-Analyse",
                "Feature-Vergleich dokumentieren",
                "Entscheidung treffen",
            ],
            "Success": "Klare Go/No-Go Entscheidung",
        },
        {
            "Phase": "Phase 3: Pilot",
            "Duration": "2-3 Wochen",
            "Tasks": [
                "Security Agent integrieren",
                "Customer Service Agent entwickeln",
                "Hybrid-System testen",
            ],
            "Success": "Produktiver Agent im Einsatz",
        },
        {
            "Phase": "Phase 4: Scale",
            "Duration": "1-2 Monate",
            "Tasks": [
                "Weitere Agenten migrieren",
                "Best Practices etablieren",
                "Production deployment",
            ],
            "Success": "Voll integriertes System",
        },
    ]

    for phase in roadmap:
        print(f"\n📋 {phase['Phase']} ({phase['Duration']})")
        print("-" * 40)
        for task in phase["Tasks"]:
            print(f"  • {task}")
        print(f"🎯 Success: {phase['Success']}")


def main():
    print("🏦 DEEP AGENTS BANKING INTEGRATION - POCKET-PROOF")
    print("=" * 60)

    # Demo mit OpenRouter
    banking_security_audit_demo()

    # Vergleich
    compare_with_current_system()

    # Roadmap
    integration_roadmap()

    print("\n🎯 FAZIT & EMPFEHLUNG:")
    print("=" * 60)
    print("✅ Deep Agents ist AUSGEZEICHNT für Banking Security!")
    print("• Bessere Planungs- und Kontext-Fähigkeiten")
    print("• Production-ready Architektur")
    print("• OpenRouter macht es kostengünstig (Free Models)")
    print("• Schrittweise Integration möglich")
    print()
    print("🚀 EMPFEHLUNG: MIT PHASE 1 STARTEN!")
    print("• OpenRouter Konto erstellen (5 Minuten)")
    print("• API Key einrichten (2 Minuten)")
    print("• Security Audit PoC durchführen (10 Minuten)")


if __name__ == "__main__":
    main()
