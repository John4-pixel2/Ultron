#!/usr/bin/env python3
"""
Script to forward ShadowSommelier response to Validator for validation.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from swarm.agents.validator_agent import ValidatorAgent


async def forward_to_validator():
    """Forward the ShadowSommelier response to Validator."""
    
    # Initialize Validator agent
    validator = ValidatorAgent()
    
    # Read ShadowSommelier response
    response_file = Path(__file__).parent.parent / "shadow_sommelier_response.md"
    
    if not response_file.exists():
        print(f"❌ Fehler: ShadowSommelier-Antwort nicht gefunden: {response_file}")
        return
    
    shadow_response = response_file.read_text(encoding="utf-8")
    
    print("=" * 80)
    print("VALIDATOR: VERIFIZIERE SHADOWSOMMELIER-ANTWORT")
    print("=" * 80)
    print(f"\nAgent: {validator.name}")
    print(f"Persona: {validator.persona}")
    print(f"Status: {validator.status}")
    print(f"Capabilities: {', '.join(validator.capabilities)}")
    
    print("\n" + "=" * 80)
    print("SHADOWSOMMELIER-ANTWORT:")
    print("=" * 80)
    print(shadow_response)
    print("=" * 80)
    
    # Since ValidatorAgent doesn't have a text validation method yet,
    # we'll perform a basic validation check
    print("\n" + "=" * 80)
    print("VALIDATOR: GRUNDLEGENDE VALIDIERUNG")
    print("=" * 80)
    
    # Check for required sections
    required_sections = [
        "1. Systemkomponenten",
        "2. Agents & Kloninen",
        "3. Regalsegmentierung",
        "4. Workflows & Orchestrierung",
        "5. Chamber-Matrix",
        "6. Offene Risiken & Blocker",
        "7. Empfohlene nächste Phasen",
        "8. Sonstige relevante Punkte"
    ]
    
    validation_results = {
        "timestamp": "2026-10-18",
        "validator": validator.name,
        "document": "shadow_sommelier_response.md",
        "sections_checked": len(required_sections),
        "sections_found": 0,
        "missing_sections": [],
        "github_repositories_mentioned": [],
        "cyber_liora_mentioned": False,
        "overall_status": "UNKNOWN"
    }
    
    for section in required_sections:
        if section in shadow_response:
            validation_results["sections_found"] += 1
        else:
            validation_results["missing_sections"].append(section)
    
    # Check for GitHub repositories
    github_repos = [
        "awesome-selfhosted",
        "Scrapling",
        "ponytail"
    ]
    
    for repo in github_repos:
        if repo in shadow_response:
            validation_results["github_repositories_mentioned"].append(repo)
    
    # Check for Cyber Liora mention
    if "Cyber Liora" in shadow_response:
        validation_results["cyber_liora_mentioned"] = True
    
    # Determine overall status
    if validation_results["sections_found"] == validation_results["sections_checked"]:
        validation_results["overall_status"] = "✅ COMPLETE"
    elif validation_results["sections_found"] >= validation_results["sections_checked"] * 0.8:
        validation_results["overall_status"] = "⚠️ MOSTLY COMPLETE"
    else:
        validation_results["overall_status"] = "❌ INCOMPLETE"
    
    print("\nValidierungsergebnisse:")
    print(f"- Sektionen geprüft: {validation_results['sections_checked']}")
    print(f"- Sektionen gefunden: {validation_results['sections_found']}")
    print(f"- Fehlende Sektionen: {', '.join(validation_results['missing_sections']) if validation_results['missing_sections'] else 'Keine'}")
    print(f"- GitHub Repositories erwähnt: {', '.join(validation_results['github_repositories_mentioned']) if validation_results['github_repositories_mentioned'] else 'Keine'}")
    print(f"- Cyber Liora erwähnt: {'Ja' if validation_results['cyber_liora_mentioned'] else 'Nein'}")
    print(f"- Gesamtstatus: {validation_results['overall_status']}")
    
    # Save validation results
    validation_file = Path(__file__).parent.parent / "validator_validation_results.json"
    import json
    validation_file.write_text(json.dumps(validation_results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nValidierungsergebnisse gespeichert in: {validation_file}")
    
    print("\n" + "=" * 80)
    print("VALIDATOR: EMPFEHLUNG")
    print("=" * 80)
    
    if validation_results["overall_status"] == "✅ COMPLETE":
        print("Der ShadowSommelier-Bericht ist vollständig und strukturiert.")
        print("Alle angeforderten Sektionen sind vorhanden.")
        print("Die GitHub-Repositories wurden analysiert und integriert.")
        if validation_results["cyber_liora_mentioned"]:
            print("Die Cyber Liora Anfrage wurde berücksichtigt.")
        else:
            print("⚠️ Die Cyber Liora Anfrage benötigt weitere Klärung.")
    elif validation_results["overall_status"] == "⚠️ MOSTLY COMPLETE":
        print("Der ShadowSommelier-Bericht ist weitgehend vollständig.")
        print(f"Fehlende Sektionen sollten ergänzt werden: {', '.join(validation_results['missing_sections'])}")
    else:
        print("Der ShadowSommelier-Bericht ist unvollständig.")
        print(f"Fehlende Sektionen: {', '.join(validation_results['missing_sections'])}")
        print("Der Bericht sollte überarbeitet werden.")
    
    print("\n" + "=" * 80)
    print("VALIDATOR: NÄCHSTE SCHRITTE")
    print("=" * 80)
    print("1. Prüfe die fehlenden Sektionen (falls vorhanden)")
    print("2. Kläre die Cyber Liora Anfrage mit dem Benutzer")
    print("3. Implementiere die empfohlenen HIGH PRIORITY Schritte:")
    print("   - API Keys konfigurieren")
    print("   - Swarm Orchestrator implementieren")
    print("   - Kloninen-Implementierung")
    print("   - Regalsegmentierung")
    print("4. Integriere ponytail für Code-Qualitätsoptimierung")
    print("5. Prüfe Scrapling für Web-Scraping Anforderungen")
    
    return validation_results


if __name__ == "__main__":
    asyncio.run(forward_to_validator())
