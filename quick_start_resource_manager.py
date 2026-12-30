#!/usr/bin/env python3
"""
Quick Start Script for Autonomous Resource Manager
Einfache Ausführung ohne komplexe Befehle
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.autonomous_resource_manager import (
    AutonomousResourceManager, 
    run_autonomous_resource_manager
)


def print_header():
    """Print header with instructions"""
    print("=" * 70)
    print("🚀 AUTONOMOUS RESOURCE MANAGER - QUICK START")
    print("=" * 70)
    print()


def check_env_file():
    """Prüft ob .env Datei existiert und konfiguriert ist"""
    env_file = PROJECT_ROOT / ".env"
    
    if not env_file.exists():
        print("❌ .env Datei nicht gefunden!")
        print("📋 Bitte führen Sie zuerst aus:")
        print("   cp .env.example .env")
        print("   # Dann .env Datei bearbeiten und API Keys eintragen")
        print()
        return False
    
    # Prüfe ob Keys konfiguriert sind
    with open(env_file, 'r') as f:
        content = f.read()
        
    # Einfache Prüfung auf Platzhalter
    if "your-" in content or "-here" in content:
        print("⚠️  .env Datei enthält noch Platzhalter!")
        print("📋 Bitte bearbeiten Sie .env und tragen Sie echte API Keys ein:")
        print("   nano .env")
        print("   # oder")
        print("   code .env")
        print()
        return False
    
    print("✅ .env Datei gefunden und konfiguriert!")
    return True


async def run_quick_test():
    """Führt schnellen Test durch"""
    print("🧪 Führe Quick Test durch...")
    print()
    
    try:
        # Manager initialisieren
        manager = AutonomousResourceManager()
        
        # Verfügbare Services prüfen
        available_services = manager.key_manager.list_available_services()
        print(f"📊 Gefundene Services: {len(available_services)}")
        
        if available_services:
            print("🔑 Verfügbare Services:")
            for service in available_services:
                print(f"   ✅ {service}")
        else:
            print("⚠️  Keine Services konfiguriert - bitte .env prüfen!")
            return False
        
        print()
        print("🔄 Teste Verbindungen...")
        
        # Verbindungen testen
        init_result = await manager.initialize_all_connections()
        
        print(f"📈 Ergebnis:")
        print(f"   Gesamt: {init_result['total_services']}")
        print(f"   Erfolgreich: {init_result['successful_connections']}")
        print(f"   Status: {init_result['status']}")
        
        if init_result['successful_connections'] > 0:
            print("\n✅ Autonomous Resource Manager ist bereit!")
            return True
        else:
            print("\n❌ Keine Verbindungen erfolgreich - bitte API Keys prüfen!")
            return False
            
    except Exception as e:
        print(f"❌ Fehler beim Test: {e}")
        import traceback
        traceback.print_exc()
        return False


async def run_full_discovery():
    """Führt vollständige Discovery durch"""
    print("🔍 Starte vollständige Resource Discovery...")
    print()
    
    try:
        result = await run_autonomous_resource_manager()
        
        if result["discovery"]["success"]:
            print("\n✅ Discovery erfolgreich abgeschlossen!")
            print(f"📊 Ergebnisse:")
            print(f"   Aktive Verbindungen: {result['total_active_connections']}")
            print(f"   Neue Entdeckungen: {result['total_discoveries']}")
            print(f"   Optimierungspotenziale: {result['optimization_opportunities']}")
            return True
        else:
            print(f"\n❌ Discovery fehlgeschlagen: {result['discovery']['error']}")
            return False
            
    except Exception as e:
        print(f"❌ Fehler bei Discovery: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_next_steps():
    """Zeigt nächste Schritte an"""
    print("\n" + "=" * 70)
    print("🎯 NÄCHSTE SCHRITTE")
    print("=" * 70)
    print()
    print("1. 📊 Dashboard aufrufen:")
    print("   python3 -c \"from src.ai.autonomous_resource_manager import AutonomousResourceManager; import asyncio; manager = AutonomousResourceManager(); print(manager.get_dashboard_data())\"")
    print()
    print("2. 🔧 In eigene Projekte integrieren:")
    print("   from src.ai.autonomous_resource_manager import AutonomousResourceManager")
    print("   manager = AutonomousResourceManager()")
    print("   await manager.initialize_all_connections()")
    print()
    print("3. 📚 Dokumentation:")
    print("   cat docs/autonomous_resource_manager_guide.md")
    print()


async def main():
    """Hauptfunktion"""
    print_header()
    
    # 1. .env Datei prüfen
    if not check_env_file():
        return
    
    # 2. Quick Test
    print("🧪 PHASE 1: QUICK TEST")
    print("-" * 40)
    test_success = await run_quick_test()
    
    if not test_success:
        print("\n❌ Quick Test fehlgeschlagen - bitte Konfiguration prüfen!")
        return
    
    # 3. Vollständige Discovery (optional)
    print("\n🔍 PHASE 2: FULL DISCOVERY")
    print("-" * 40)
    
    user_input = input("Möchten Sie vollständige Discovery durchführen? (y/N): ").strip().lower()
    
    if user_input in ['y', 'yes', 'j', 'ja']:
        discovery_success = await run_full_discovery()
        
        if discovery_success:
            show_next_steps()
        else:
            print("\n❌ Discovery fehlgeschlagen - bitte Logs prüfen!")
    else:
        print("\n✅ Quick Test erfolgreich - System ist bereit!")
        print("💡 Führen Sie 'python3 quick_start_resource_manager.py' erneut aus für vollständige Discovery")
        show_next_steps()


if __name__ == "__main__":
    asyncio.run(main())
