#!/usr/bin/env python3
"""
Python-basierter SQL Executor für Supabase Schema-Optimierungen
Alternativ zu psql für direkte Ausführung der SQL-Dateien
"""

import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class SupabaseSQLExecutor:
    """Führt SQL-Dateien auf Supabase aus ohne psql"""

    def __init__(self):
        # Supabase Verbindung aus .env
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

        if not self.supabase_url or not self.supabase_key:
            print("❌ Supabase Credentials nicht gefunden!")
            print("Bitte in .env setzen:")
            print("SUPABASE_URL=https://ffzmgcajavqkmhizgqzq.supabase.co")
            print("SUPABASE_SERVICE_ROLE_KEY=your-service-role-key")
            sys.exit(1)

        print(f"🔗 Verbunden mit: {self.supabase_url}")
        print(f"🔑 Service Role: {'✅' if self.supabase_key else '❌'}")

        # Importiere Supabase Client
        try:
            from supabase import create_client

            self.client = create_client(self.supabase_url, self.supabase_key)
            print("✅ Supabase Client initialisiert")
        except ImportError:
            print("❌ supabase-py nicht installiert!")
            print("Installieren mit: pip install supabase")
            sys.exit(1)

    async def execute_sql_file(self, file_path: str, description: str = "") -> bool:
        """Führt eine SQL-Datei aus"""
        print(f"\n🚀 Führe aus: {description}")
        print(f"📁 Datei: {file_path}")
        print("=" * 60)

        try:
            # SQL-Datei lesen
            with open(file_path, "r", encoding="utf-8") as f:
                sql_content = f.read()

            # SQL in einzelne Statements aufteilen
            statements = self._split_sql_statements(sql_content)

            print(f"📝 {len(statements)} SQL-Statements gefunden")

            # Statements ausführen
            success_count = 0
            error_count = 0

            for i, statement in enumerate(statements, 1):
                if not statement.strip() or statement.strip().startswith("--"):
                    continue

                try:
                    print(f"\n[{i}/{len(statements)}] Führe aus:")
                    print(
                        f"💬 {statement[:100]}{'...' if len(statement) > 100 else ''}"
                    )

                    # SQL ausführen
                    result = self.client.rpc("exec_sql", {"sql": statement}).execute()

                    if hasattr(result, "data"):
                        print(
                            f"✅ Erfolg: {len(result.data) if isinstance(result.data, list) else 'OK'}"
                        )
                        if isinstance(result.data, list) and len(result.data) > 0:
                            # Zeige erste paar Ergebnisse
                            for row in result.data[:3]:
                                print(f"   📊 {row}")
                            if len(result.data) > 3:
                                print(
                                    f"   ... und {len(result.data) - 3} weitere Zeilen"
                                )

                    success_count += 1

                except Exception as e:
                    print(f"❌ Fehler bei Statement {i}: {str(e)}")
                    error_count += 1

                    # Bei kritischen Fehlern abbrechen
                    if "syntax error" in str(e).lower():
                        print("🚨 Kritischer Syntax-Fehler - breche ab!")
                        return False

            print(f"\n📊 Ausführungs-Statistik:")
            print(f"✅ Erfolgreich: {success_count}")
            print(f"❌ Fehler: {error_count}")
            print(
                f"📈 Erfolgquote: {(success_count/(success_count+error_count)*100):.1f}%"
            )

            return error_count == 0

        except FileNotFoundError:
            print(f"❌ Datei nicht gefunden: {file_path}")
            return False
        except Exception as e:
            print(f"❌ Allgemeiner Fehler: {str(e)}")
            return False

    def _split_sql_statements(self, sql_content: str) -> List[str]:
        """Teilt SQL-Content in einzelne Statements"""
        statements = []
        current_statement = ""
        in_string = False
        string_char = None
        in_comment = False

        for char in sql_content:
            # Kommentare behandeln
            if char == "-" and not in_string and not in_comment:
                if len(current_statement) >= 1 and current_statement[-1] == "-":
                    in_comment = True
                    current_statement = current_statement[:-1]  # Entferne das erste -
                else:
                    current_statement += char
                continue

            if in_comment:
                if char == "\n":
                    in_comment = False
                    if current_statement.strip():
                        statements.append(current_statement.strip())
                        current_statement = ""
                continue

            # String-Literale behandeln
            if char in ("'", '"') and not in_string:
                in_string = True
                string_char = char
                current_statement += char
                continue

            if in_string and char == string_char:
                in_string = False
                current_statement += char
                continue

            if in_string:
                current_statement += char
                continue

            # Statement-Trenner
            if char == ";":
                current_statement += char
                if current_statement.strip():
                    statements.append(current_statement.strip())
                    current_statement = ""
            else:
                current_statement += char

        # Letztes Statement hinzufügen
        if current_statement.strip():
            statements.append(current_statement.strip())

        return statements

    async def run_validation(self):
        """Führt die Schema-Validierung durch"""
        print("🔍 SCHEMA-VALIDIERUNG")
        print("=" * 50)

        success = await self.execute_sql_file(
            "validate_existing_schema.sql", "Schema-Validierung"
        )

        if success:
            print("\n✅ Validierung erfolgreich abgeschlossen!")
            return True
        else:
            print("\n❌ Validierung fehlgeschlagen!")
            return False

    async def run_optimizations(self):
        """Führt die Schema-Optimierungen durch"""
        print("\n🚀 SCHEMA-OPTIMIERUNGEN")
        print("=" * 50)

        success = await self.execute_sql_file(
            "apply_schema_optimizations.sql", "Schema-Optimierungen"
        )

        if success:
            print("\n✅ Optimierungen erfolgreich abgeschlossen!")
            return True
        else:
            print("\n❌ Optimierungen fehlgeschlagen!")
            return False

    async def run_monitoring(self):
        """Führt das Monitoring-Setup durch"""
        print("\n📊 MONITORING-SETUP")
        print("=" * 50)

        success = await self.execute_sql_file(
            "monitoring_setup.sql", "Monitoring-Setup"
        )

        if success:
            print("\n✅ Monitoring erfolgreich eingerichtet!")
            return True
        else:
            print("\n❌ Monitoring-Setup fehlgeschlagen!")
            return False

    async def run_partitioning_info(self):
        """Zeigt Partitionierungs-Informationen an"""
        print("\n📅 PARTITIONIERUNGS-INFO")
        print("=" * 50)

        # Nur anzeigen, nicht ausführen (da Partitionierung gefährlich ist)
        try:
            with open("partitioning_recommendations.sql", "r", encoding="utf-8") as f:
                content = f.read()

            print("📋 Partitionierungs-Empfehlungen:")
            print("⚠️  WARNUNG: Partitionierung erfordert Tabellen-Rewrite!")
            print("🔒  Nur in Wartungsfenster mit Backup ausführen!")
            print("\n📄 Inhalt der Datei partitioning_recommendations.sql:")
            print("-" * 40)

            # Zeige nur die wichtigsten Teile
            lines = content.split("\n")
            for i, line in enumerate(lines):
                if line.startswith("--") and (
                    "HINWEIS" in line or "WARNUNG" in line or "PHASE" in line
                ):
                    print(line)
                elif i > 50 and i < 100:  # Zeige einen Ausschnitt
                    if not line.strip().startswith("--"):
                        print(line)
                elif i > 200:  # Abbrechen nach ein paar Zeilen
                    break

            print("-" * 40)
            print("📁 Vollständige Datei: partitioning_recommendations.sql")

        except FileNotFoundError:
            print("❌ partitioning_recommendations.sql nicht gefunden!")

        return True

    async def interactive_mode(self):
        """Interaktiver Modus"""
        print("\n🎯 INTERAKTIVER SQL-EXECUTOR")
        print("=" * 50)

        while True:
            print("\nVerfügbare Aktionen:")
            print("1. Schema-Validierung durchführen")
            print("2. Schema-Optimierungen anwenden")
            print("3. Monitoring einrichten")
            print("4. Partitionierungs-Infos anzeigen")
            print("5. Alle Schritte ausführen (1→2→3)")
            print("6. Beenden")

            choice = input("\nWähle eine Option (1-6): ").strip()

            if choice == "1":
                await self.run_validation()
            elif choice == "2":
                await self.run_optimizations()
            elif choice == "3":
                await self.run_monitoring()
            elif choice == "4":
                await self.run_partitioning_info()
            elif choice == "5":
                print("\n🚀 Führe alle Schritte aus...")

                # Schritt 1: Validierung
                if not await self.run_validation():
                    print("❌ Validierung fehlgeschlagen - breche ab!")
                    continue

                # Schritt 2: Optimierungen
                if not await self.run_optimizations():
                    print("❌ Optimierungen fehlgeschlagen - breche ab!")
                    continue

                # Schritt 3: Monitoring
                if not await self.run_monitoring():
                    print("❌ Monitoring-Setup fehlgeschlagen!")
                    continue

                # Schritt 4: Partitionierungs-Infos
                await self.run_partitioning_info()

                print("\n🎉 ALLE SCHRITTE ERFOLGREICH ABGESCHLOSSEN!")

            elif choice == "6":
                print("\n👋 Executor beendet.")
                break
            else:
                print("\n❌ Ungültige Option. Bitte 1-6 wählen.")


async def main():
    """Hauptfunktion"""
    print("🚀 Supabase SQL Executor")
    print("=" * 50)

    try:
        executor = SupabaseSQLExecutor()

        # Prüfe ob interaktiv oder direkt
        if len(sys.argv) > 1:
            command = sys.argv[1]

            if command == "validate":
                await executor.run_validation()
            elif command == "optimize":
                await executor.run_optimizations()
            elif command == "monitor":
                await executor.run_monitoring()
            elif command == "partitioning":
                await executor.run_partitioning_info()
            elif command == "all":
                await executor.run_validation()
                await executor.run_optimizations()
                await executor.run_monitoring()
                await executor.run_partitioning_info()
            else:
                print(f"❌ Unbekannter Befehl: {command}")
                print(
                    "Verfügbare Befehle: validate, optimize, monitor, partitioning, all"
                )
        else:
            await executor.interactive_mode()

    except KeyboardInterrupt:
        print("\n\n👋 Abgebrochen durch Benutzer.")
    except Exception as e:
        print(f"\n❌ Fehler: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
