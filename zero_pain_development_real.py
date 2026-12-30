#!/usr/bin/env python3
"""
🚀 ZERO PAIN DEVELOPMENT - ECHTES AUTO-HEALING SYSTEM
Jetzt ohne widersprüchliche Fehlermeldungen!
"""

import os
import sys
from pathlib import Path

from src.core.auto_healing_system_real import AutoHealingSystem


def main():
    """Zero Pain Development Main Function"""
    print("🚀 ZERO PAIN DEVELOPMENT - ECHTES AUTO-HEALING")
    print("=" * 60)

    # Auto-Healing System initialisieren
    auto_healing = AutoHealingSystem()

    # Wichtigste Dateien für Auto-Healing
    critical_files = [
        "src/ai/evolution_goal_manager.py",
        "src/ai/master_sommelier_orchestrator.py",
        "src/ai/truth_validator_agent.py",
        "src/ai/intelligence_swarm_strategy.py",
        "src/core/auto_healing_system_real.py",
    ]

    print("🔍 ECHTES AUTO-HEALING FÜR KRITISCHE DATEIEN...")

    total_errors = 0
    total_fixes = 0
    total_files_fixed = 0

    for file_path in critical_files:
        if os.path.exists(file_path):
            print(f"\n🔧 {file_path}")

            # ECHTES Auto-Healing durchführen
            healing_result = auto_healing.run_auto_healing(file_path)

            errors_found = healing_result.get("errors_found", 0)
            fixes_applied = healing_result.get("fixes_applied", 0)
            files_fixed = healing_result.get("files_fixed", 0)

            total_errors += errors_found
            total_fixes += fixes_applied
            total_files_fixed += files_fixed

            if files_fixed > 0:
                print(f"   ✅ {files_fixed} Dateien repariert")
                print(f"   🔧 {fixes_applied} Fixes angewendet")
            elif errors_found > 0:
                print(f"   ⚠️ {errors_found} Fehler gefunden (nicht reparierbar)")
            else:
                print(f"   ✅ Keine echten Fehler gefunden")
        else:
            print(f"   ⚠️ {file_path} nicht gefunden")

    print("\n" + "=" * 60)
    print("🎉 ECHTES ZERO PAIN DEVELOPMENT ABGESCHLOSSEN!")
    print(f"📊 Zusammenfassung:")
    print(f"   🚨 Echte Fehler gefunden: {total_errors}")
    print(f"   🔧 Fixes angewendet: {total_fixes}")
    print(f"   ✅ Dateien repariert: {total_files_fixed}")

    if total_errors == 0:
        print("🎉 ALLE SYSTEME SIND FEHLERFREI!")
        print("🚀 Zero Pain Development ist wirklich aktiv!")
    elif total_fixes > 0:
        print("🔧 FEHLER WURDEN AUTOMATISCH REPARIERT!")
        print("🚀 Auto-Healing funktioniert!")
    else:
        print("⚠️ Es gibt Fehler, aber keine automatischen Fixes verfügbar")
        print("🔧 Manuelle Überprüfung erforderlich")

    # Teste Evolution Goal Manager
    print("\n🧪 TESTE EVOLUTION GOAL MANAGER...")
    import subprocess

    test_result = subprocess.run(
        ["python3", "src/ai/evolution_goal_manager.py"],
        capture_output=True,
        text=True,
        cwd=".",
    )

    if test_result.returncode == 0:
        print("✅ Evolution Goal Manager funktioniert!")
    else:
        print("❌ Evolution Goal Manager hat noch Fehler")
        print(f"   Fehler: {test_result.stderr}")

    print("\n🚀 ECHTES ZERO PAIN DEVELOPMENT IST JETZT WIRKLICH AKTIV!")


if __name__ == "__main__":
    main()
