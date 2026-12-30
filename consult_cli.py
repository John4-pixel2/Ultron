#!/usr/bin/env python3
"""
Consult CLI - Command Line Interface für Entscheidungs-Konsultation

Ermöglicht User, Agenten für Entscheidungsfragen zu konsultieren
und validierte Empfehlungen zu erhalten.
"""

import sys
import asyncio
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.consult_workflow import ConsultWorkflow


class ConsultCLI:
    """CLI für Consult Workflow"""
    
    def __init__(self):
        self.workflow = ConsultWorkflow()
    
    def print_banner(self):
        """Zeigt Banner"""
        print("\n" + "=" * 80)
        print("🧠 CONSULT CLI - Entscheidungs-Konsultation")
        print("=" * 80)
        print("\nVerfügbare Befehle:")
        print("  list              - Zeigt alle Entscheidungsfragen")
        print("  consult <id>      - Konsultiere Frage mit ID (1-8)")
        print("  consult <id> <agents> - Konsultiere mit spezifischen Agenten")
        print("  summary           - Zeigt Konsultations-History")
        print("  help              - Zeigt Hilfe")
        print("  quit              - Beendet CLI")
        print("=" * 80 + "\n")
    
    def print_help(self):
        """Zeigt Hilfe"""
        print("\n📋 HILFE")
        print("-" * 80)
        print("\nBefehle:")
        print("  list")
        print("    Zeigt alle verfügbaren Entscheidungsfragen")
        print("\n  consult <id>")
        print("    Konsultiere alle verfügbaren Agenten für Frage <id>")
        print("    Beispiel: consult 1")
        print("\n  consult <id> <agent1,agent2,...>")
        print("    Konsultiere spezifische Agenten für Frage <id>")
        print("    Beispiel: consult 1 DevOps Dana,Architect Alice")
        print("\n  summary")
        print("    Zeigt History aller Konsultationen")
        print("\n  quit")
        print("    Beendet die CLI")
        print("-" * 80 + "\n")
    
    async def cmd_list(self):
        """Zeigt alle Fragen"""
        print(self.workflow.list_questions())
    
    async def cmd_consult(self, args):
        """Konsultiert Frage"""
        if not args:
            print("❌ Fehler: Frage ID erforderlich")
            print("   Verwendung: consult <id> [agent1,agent2,...]")
            return
        
        try:
            question_id = int(args[0])
        except ValueError:
            print("❌ Fehler: Frage ID muss eine Zahl sein")
            return
        
        # Parse Agenten (optional)
        selected_agents = None
        if len(args) > 1:
            selected_agents = args[1].split(",")
            selected_agents = [a.strip() for a in selected_agents]
        
        # Konsultiere
        try:
            result = await self.workflow.consult_question(
                question_id=question_id,
                selected_agents=selected_agents
            )
            
            # Zeige Ergebnis
            print(self.workflow.decision_validator.format_decision_result(result))
            
            # Frage nach User-Entscheidung
            self.prompt_user_decision(question_id)
            
        except Exception as e:
            print(f"❌ Fehler bei Konsultation: {e}")
    
    def prompt_user_decision(self, question_id: int):
        """Fragt User nach Entscheidung"""
        print("\n" + "=" * 80)
        print("🎯 DEINE ENTSCHEIDUNG")
        print("=" * 80)
        
        question = self.workflow.questions[question_id]
        print(f"\nFrage {question_id}: {question['text']}")
        print("\nOptionen:")
        for i, option in enumerate(question['options'], 1):
            print(f"  {i}. {option}")
        
        print("\nGib deine Entscheidung ein (1-3) oder 'skip' zum Überspringen:")
        
        # In echter CLI würde hier User-Input gelesen
        # Für Demo: skip
        print("(Demo-Modus: Entscheidung übersprungen)")
    
    async def cmd_summary(self):
        """Zeigt Summary"""
        summary = self.workflow.get_consultation_summary()
        
        print("\n" + "=" * 80)
        print("📊 KONSULTATIONS-SUMMARY")
        print("=" * 80)
        
        if "message" in summary:
            print(f"\n{summary['message']}")
        else:
            print(f"\nTotal Konsultationen: {summary['total_consultations']}")
            print(f"Fragen konsultiert: {', '.join(map(str, summary['questions_consulted']))}")
            print(f"Letzte Konsultation: {summary['last_consultation']}")
        
        print("\n" + "=" * 80)
    
    async def run(self):
        """Haupt-Schleife"""
        self.print_banner()
        
        while True:
            try:
                # User Input
                user_input = input("consult> ").strip()
                
                if not user_input:
                    continue
                
                # Parse Command
                parts = user_input.split()
                command = parts[0].lower()
                args = parts[1:] if len(parts) > 1 else []
                
                # Execute Command
                if command == "quit" or command == "exit":
                    print("\n👋 Auf Wiedersehen!")
                    break
                elif command == "help":
                    self.print_help()
                elif command == "list":
                    await self.cmd_list()
                elif command == "consult":
                    await self.cmd_consult(args)
                elif command == "summary":
                    await self.cmd_summary()
                else:
                    print(f"❌ Unbekannter Befehl: {command}")
                    print("   Tippe 'help' für verfügbare Befehle")
                
            except KeyboardInterrupt:
                print("\n\n👋 Auf Wiedersehen!")
                break
            except Exception as e:
                print(f"❌ Fehler: {e}")


async def main():
    """Main Entry Point"""
    cli = ConsultCLI()
    await cli.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Auf Wiedersehen!")
        sys.exit(0)
