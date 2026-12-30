#!/usr/bin/env python3
"""
Installiert den Supabase Client für Python
"""

import os
import subprocess
import sys


def install_supabase_client():
    """Installiert den Supabase Client"""
    print("📦 Installiere Supabase Client...")

    try:
        # Prüfe ob bereits installiert
        import supabase

        print("✅ Supabase Client bereits installiert!")
        return True
    except ImportError:
        print("📦 Supabase Client nicht gefunden - installiere...")

        try:
            # Installiere Supabase Client
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "supabase"],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                print("✅ Supabase Client erfolgreich installiert!")
                print("📝 Installierte Version:")

                # Version prüfen
                try:
                    import supabase

                    print(f"   supabase=={supabase.__version__}")
                except:
                    print("   Version konnte nicht ermittelt")

                return True
            else:
                print(f"❌ Fehler bei Installation: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Fehler bei Installation: {str(e)}")
            return False


def check_environment():
    """Prüft die Umgebung"""
    print("🔍 Prüfe Umgebung...")

    # Python Version
    print(f"🐍 Python Version: {sys.version}")

    # Virtual Environment
    if hasattr(sys, "real_prefix") or (
        hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix
    ):
        print("✅ Virtual Environment aktiv")
    else:
        print("⚠️  Kein Virtual Environment erkannt")

    # .env Datei
    env_file = ".env"
    if os.path.exists(env_file):
        print(f"✅ .env Datei gefunden: {env_file}")

        # Prüfe ob Supabase Credentials vorhanden
        with open(env_file, "r") as f:
            content = f.read()

        has_url = "SUPABASE_URL" in content
        has_key = "SUPABASE_SERVICE_ROLE_KEY" in content

        print(f"   SUPABASE_URL: {'✅' if has_url else '❌'}")
        print(f"   SUPABASE_SERVICE_ROLE_KEY: {'✅' if has_key else '❌'}")

        if not has_url or not has_key:
            print("\n⚠️  Supabase Credentials in .env fehlen!")
            print("Bitte hinzufügen:")
            print("SUPABASE_URL=https://ffzmgcajavqkmhizgqzq.supabase.co")
            print("SUPABASE_SERVICE_ROLE_KEY=your-service-role-key")
    else:
        print("❌ .env Datei nicht gefunden!")
        print("Erstelle .env Datei mit Supabase Credentials...")


def main():
    """Hauptfunktion"""
    print("🚀 Supabase Client Installation")
    print("=" * 50)

    # Umgebung prüfen
    check_environment()

    print("\n" + "=" * 50)

    # Supabase Client installieren
    if install_supabase_client():
        print("\n🎉 Installation erfolgreich!")
        print("\n📋 Nächste Schritte:")
        print("1. Supabase Credentials in .env eintragen")
        print("2. SQL Executor ausführen:")
        print("   python execute_sql_schema.py validate")
        print("   python execute_sql_schema.py optimize")
        print("   python execute_sql_schema.py monitor")
        print("3. Oder interaktiv:")
        print("   python execute_sql_schema.py")
    else:
        print("\n❌ Installation fehlgeschlagen!")
        print("Bitte manuell installieren:")
        print("pip install supabase")


if __name__ == "__main__":
    main()
