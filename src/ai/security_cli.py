"""
SICHERHEITSNETZ CLI für intelligente Benutzerinteraktion

Dieses CLI:
- Bietet intelligente Benutzeroberfläche
- Protokolliert alle Aktionen
- Implementiert Sicherheitsnetz
- Delegiert an Schwarm-Agenten
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from src.ai.swarm_coordinator import AgentType, SwarmCoordinator


class SecurityCLI:
    """SICHERHEITSNETZ CLI für intelligente Benutzerinteraktion"""

    def __init__(self):
        self.coordinator = SwarmCoordinator()
        self.logger = self.coordinator.logger

    def run(self, args):
        """Führe CLI aus"""
        if args.command == 'status':
            self.show_status()
        elif args.command == 'delegate':
            self.delegate_task(args.agent_type, args.description, args.priority)
        elif args.command == 'execute':
            self.execute_task(args.task_id)
        elif args.command == 'logs':
            self.show_logs(args.lines)
        elif args.command == 'swarm':
            self.show_swarm_status()
        else:
            print('Unknown command. Use --help for available commands.')

    def show_status(self):
        """Zeige System-Status"""
        status = self.coordinator.get_swarm_status()
        print('\n' + '=' * 50)
        print('🧠 INTELLIGENT SWARM STATUS')
        print('=' * 50)
        print(f'Total Tasks: {status['total_tasks']}')
        print(f'Completed: {status['completed']}')
        print(f'Failed: {status['failed']}')
        print(f'Pending: {status['pending']}')
        print(f'Success Rate: {status['success_rate']:.2%}')
        print(f'Active Agents: {status['active_agents']}')
        print('=' * 50)

    def delegate_task(self, agent_type: str, description: str, priority: int):
        """Delegiere Aufgabe an Schwarm-Agenten"""
        try:
            agent_enum = AgentType(agent_type)
            task_id = self.coordinator.delegate_task(agent_enum, description, priority)
            print(f'✅ Task delegated: {task_id}')
            print(f'📋 Description: {description}')
            print(f'🤖 Assigned to: {agent_type}')
            print(f'⚡ Priority: {priority}')
        except ValueError:
            print(f'❌ Invalid agent type: {agent_type}')
            print(f'Available types: {[e.value for e in AgentType]}')

    def execute_task(self, task_id: str):
        """Führe delegierte Aufgabe aus"""
        result = self.coordinator.execute_task(task_id)
        if result['success']:
            print(f'✅ Task {task_id} executed successfully')
            print(f'📊 Result: {result['result']}')
        else:
            print(f'❌ Task {task_id} failed: {result['error']}')

    def show_logs(self, lines: int=10):
        """Zeige Logs"""
        log_file = Path('logs/swarm_activity.log')
        if log_file.exists():
            with open(log_file, 'r') as f:
                all_lines = f.readlines()
                recent_lines = all_lines[-lines:]
                print('\n' + '=' * 50)
                print(f'📋 RECENT LOGS (last {lines} lines)')
                print('=' * 50)
                for line in recent_lines:
                    print(line.strip())
                print('=' * 50)
        else:
            print('No logs found.')

    def show_swarm_status(self):
        """Zeige detaillierten Schwarm-Status"""
        print('\n' + '=' * 50)
        print('🐝 SWARM INTELLIGENCE STATUS')
        print('=' * 50)
        for agent_type, agent in self.coordinator.agents.items():
            print(f'🤖 {agent_type.value}: Active')
        print(f'📊 Total Tasks: {len(self.coordinator.tasks)}')
        for task in self.coordinator.tasks[-5:]:
            print(f'  📋 {task.id}: {task.status} ({task.type.value})')
        print('=' * 50)

def main():
    """Hauptfunktion für CLI"""
    parser = argparse.ArgumentParser(description='Intelligent Security Net CLI')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    subparsers.add_parser('status', help='Show system status')
    delegate_parser = subparsers.add_parser('delegate', help='Delegate task to swarm')
    delegate_parser.add_argument('agent_type', help='Agent type (triage, developer, tester, analyzer, coordinator)')
    delegate_parser.add_argument('description', help='Task description')
    delegate_parser.add_argument('--priority', type=int, default=1, help='Task priority (1-5)')
    execute_parser = subparsers.add_parser('execute', help='Execute delegated task')
    execute_parser.add_argument('task_id', help='Task ID to execute')
    logs_parser = subparsers.add_parser('logs', help='Show recent logs')
    logs_parser.add_argument('--lines', type=int, default=10, help='Number of lines to show')
    subparsers.add_parser('swarm', help='Show swarm intelligence status')
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return
    cli = SecurityCLI()
    cli.run(args)
if __name__ == '__main__':
    main()
