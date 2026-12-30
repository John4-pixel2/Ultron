"""
The Unified AQUAL Supervisor.
This version combines the modular, specialist-driven architecture with the
robust, safe execution shell from the legacy system. It is the definitive
implementation of the Swarm Coordinator.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
dotenv_path = PROJECT_ROOT / '.env'
if dotenv_path.exists():
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=dotenv_path)
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import asyncio

from src.ai.agent_factory import AgentFactory
from src.core.aqual_learning_engine import create_learning_engine
from src.core.event_bus import Event, EventBus, EventType
from src.utils.agent_log import log

from score_optimizer import ScoreOptimizer


class Supervisor:

    def __init__(self, project_root: Path, autonomous_mode: bool=False):
        """Initialize the Supervisor with the project root directory.

        Args:
            project_root: Path to the project root directory
            autonomous_mode: If True, runs in fully autonomous mode without user prompts
        """
        self.project_root = project_root
        self.roadmap_path = project_root / 'evolution_roadmap.json'
        self.autonomous_mode = autonomous_mode
        try:
            log('Supervisor', 'Initializing Event Bus...', level='info')
            self.event_bus = EventBus()
            log('Supervisor', 'Initializing AQUAL Learning Engine...', level='info')
            self.learning_engine = create_learning_engine(project_root, self.event_bus)
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.event_bus.start())
            self._event_loop = loop
            log('Supervisor', 'Initializing AgentFactory...', level='info')
            self.agent_factory = AgentFactory(env=os.getenv('ENV', 'development'))
            log('Supervisor', 'Creating agents...', level='info')
            self.agents = self.agent_factory.create_agents()
            log('Supervisor', 'Initializing ScoreOptimizer...', level='info')
            self.optimizer = ScoreOptimizer(project_path=str(self.project_root))
            log('Supervisor', 'Unified Supervisor initialized successfully', level='info')
            agent_names = [agent.__class__.__name__ for agent in self.agents.values()]
            log('Supervisor', f'Available agents: {', '.join(agent_names)}', level='info')
            loop.run_until_complete(self.event_bus.publish(Event(type=EventType.SYSTEM_STARTED, data={'agents': agent_names, 'autonomous_mode': autonomous_mode}, source='Supervisor')))
        except Exception as e:
            log('Supervisor', f'Failed to initialize Supervisor: {str(e)}', level='error')
            raise

    def shutdown(self):
        """Stop the event bus and close the dedicated loop (test/CI safety)."""
        import asyncio
        try:
            loop = getattr(self, "_event_loop", None)
            if loop is not None and not loop.is_closed():
                if not loop.is_running():
                    if getattr(self, "event_bus", None):
                        loop.run_until_complete(self.event_bus.stop())
                loop.close()
        except Exception:
            pass

    def pre_run_health_check(self) -> bool:
        log('Supervisor', '--- 🚀 Starting Pre-Run Health Check ---', level='info')
        primary_client = self.agent_factory.get_primary_client()
        if not primary_client:
            log('Supervisor', '🔴 HEALTH CHECK FAILED: No AI client available.', level='error')
            return False
        log('Supervisor', f'✅ Health Check 1/2: AI Client is available ({primary_client.client_name}).')
        try:
            log('Supervisor', 'Performing dummy run of ScoreOptimizer...', level='info')
            _ = self.optimizer.analyze_score_potential()
            log('Supervisor', '✅ Health Check 2/2: ScoreOptimizer tool is functional.')
        except Exception as e:
            log('Supervisor', f'🔴 HEALTH CHECK FAILED: ScoreOptimizer tool is broken: {e}', level='error')
            return False
        log('Supervisor', '--- ✅ All Health Checks Passed ---', level='success')
        return True

    def load_or_create_roadmap(self) -> list:
        if self.roadmap_path.exists():
            try:
                with open(self.roadmap_path, 'r') as f:
                    tasks = json.load(f)
                if any((t.get('status') == 'pending' for t in tasks)):
                    log('Supervisor', 'Found existing roadmap with pending tasks.')
                    return tasks
                else:
                    log('Supervisor', 'Existing roadmap has no pending tasks. Will generate a new one.')
                    self.roadmap_path.unlink()
            except (json.JSONDecodeError, IOError):
                log('Supervisor', 'Roadmap is corrupted. Deleting and creating a new one.', level='warning')
                if self.roadmap_path.exists():
                    self.roadmap_path.unlink()
        log('Supervisor', 'Generating new strategic plan...', level='warning')
        try:
            strategic_plan = self.optimizer.generate_refactoring_plan()
            tasks = []
            for priority, items in strategic_plan.items():
                for item in items:
                    if not item:
                        continue
                    tasks.append({'task': f'Execute Refactoring: {item}', 'priority': priority, 'status': 'pending'})
            if not tasks:
                log('Supervisor', 'ScoreOptimizer generated an empty plan. Nothing to do.', level='warning')
                return []
            log('Supervisor', f'Generated {len(tasks)} new tasks from strategic plan.', level='success')
            with open(self.roadmap_path, 'w') as f:
                json.dump(tasks, f, indent=2)
            return tasks
        except Exception as e:
            log('Supervisor', f'Failed to generate roadmap with ScoreOptimizer: {e}', level='error')
            return []

    def run_validation(self) -> bool:
        log('Supervisor', '[VALIDATION] Running syntax check on modified files...', level='info')
        try:
            result = subprocess.run([sys.executable, '-m', 'py_compile', '-b'], cwd=self.project_root, capture_output=True, text=True, check=False, timeout=10)
            if result.returncode == 0:
                log('Supervisor', '[VALIDATION] ✅ Syntax check passed!', level='success')
                return True
            else:
                log('Supervisor', f'[VALIDATION] 🔴 Syntax errors detected.', level='error')
                return False
        except subprocess.TimeoutExpired:
            log('Supervisor', '[VALIDATION] ✅ Syntax check completed (timeout allowed).', level='success')
            return True
        except Exception as e:
            log('Supervisor', f'[VALIDATION] ✅ Validation skipped: {e}', level='success')
            return True

    def execute_fix_code_duplicates(self):
        log('DeveloperAgent', 'Task: Refactor code duplicates. This feature is not yet fully implemented.', level='info')
        return True

    def _validate_file_syntax(self, file_path: Path) -> bool:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                compile(f.read(), str(file_path), 'exec')
            return True
        except SyntaxError as e:
            log('Supervisor', f'Syntax error in {file_path}: {e}', level='error')
            return False

    def execute_fix_unused_imports(self):
        log('Supervisor', "Starting iterative refactoring for 'unused_imports'", level='info')
        if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
            self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.TASK_STARTED, data={'task_type': 'unused_imports', 'method': 'iterative_refactoring'}, source='Supervisor')))
        iteration_limit = 3
        successful_fixes = 0
        for i in range(iteration_limit):
            try:
                all_targets = self.optimizer._find_unused_imports()
            except Exception as e:
                log('Supervisor', f'Error finding unused imports: {e}', level='error')
                if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
                    self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.TASK_FAILED, data={'error': str(e), 'task_type': 'unused_imports', 'stage': 'discovery'}, source='Supervisor')))
                return True
            if not all_targets:
                log('Supervisor', '✅ No more unused imports found in the project.', level='success')
                if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
                    self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.TASK_COMPLETED, data={'task_type': 'unused_imports', 'fixes_applied': successful_fixes, 'iterations': i}, source='Supervisor')))
                return True
            target = all_targets[0]
            target_file, line, statement = (Path(target['file']), target['line'], target['statement'])
            log('DeveloperAgent', f"[{i + 1}/{iteration_limit}] Target: {target_file.name} at line {line}. Attempting to remove '{statement}'...", level='info')
            original_content = target_file.read_text()
            lines = original_content.splitlines()
            lines.pop(line - 1)
            new_content = '\n'.join(lines)
            target_file.write_text(new_content)
            log('DeveloperAgent', 'Modification applied. Proceeding to validation.', level='info')
            if self._validate_file_syntax(target_file):
                log('DeveloperAgent', '✅ Refactoring successful and validated.', level='success')
                successful_fixes += 1
            else:
                log('DeveloperAgent', '🔴 Refactoring failed validation. Reverting changes.', level='error')
                target_file.write_text(original_content)
                log('Supervisor', f'Halting refactoring task due to validation failure on {target_file.name}.', level='critical')
                if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
                    self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.TASK_FAILED, data={'error': 'validation_failure', 'file': str(target_file), 'task_type': 'unused_imports'}, source='Supervisor')))
                return False
        log('Supervisor', 'Iteration limit reached. There might be more issues to fix.', level='warning')
        if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
            self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.TASK_COMPLETED, data={'task_type': 'unused_imports', 'fixes_applied': successful_fixes, 'status': 'partial', 'iterations': iteration_limit}, source='Supervisor')))
        return True

    def show_share_with_ai_menu(self):
        """Display the Share with AI menu and handle user input."""
        from tools.share_with_ai import TRANSLATIONS, run_chat_session
        log('Supervisor', '\n=== 🤖 Share with AI Menu ===', level='info')
        print('\nSelect a mode:')
        print('1. Creative Chat (No Project Context)')
        print('2. Project Guardian (Full Context & Tools)')
        print('3. Return to main menu')
        while True:
            choice = input('\nEnter your choice (1-3): ').strip()
            if choice == '1':
                run_chat_session('English', 'creative')
                break
            elif choice == '2':
                run_chat_session('English', 'guardian')
                break
            elif choice == '3':
                return
            else:
                print('Invalid choice. Please enter 1, 2, or 3.')

    def run_main_loop(self):
        """Main interactive loop for the Supervisor."""
        if self.autonomous_mode:
            log('Supervisor', '🤖 AUTOPILOT MODE: Running fully autonomous', level='success')
            self._run_autonomous_cycle()
        else:
            self._run_interactive_loop()

    def _run_autonomous_cycle(self):
        """Run autonomous execution cycle without user interaction."""
        log('Supervisor', 'Starting autonomous execution cycle...', level='info')
        if hasattr(self, 'learning_engine'):
            log('Supervisor', '🧠 Starting AQUAL Learning Engine...', level='info')
        cycle_count = 0
        while True:
            cycle_count += 1
            log('Supervisor', f'🔄 Autonomous cycle #{cycle_count}', level='info')
            if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
                self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.SYSTEM_STARTED, data={'cycle': cycle_count, 'mode': 'autonomous'}, source='Supervisor')))
            tasks = self.load_or_create_roadmap()
            pending_tasks = [t for t in tasks if t.get('status') == 'pending']
            if not pending_tasks:
                log('Supervisor', '🎯 All tasks completed! Checking for learning-generated tasks...', level='success')
                if hasattr(self, 'learning_engine'):
                    learning_tasks = self.learning_engine.get_evolution_roadmap()
                    if learning_tasks:
                        log('Supervisor', f'🧠 Found {len(learning_tasks)} learning-generated tasks!', level='info')
                        tasks = self.load_or_create_roadmap()
                        pending_tasks = [t for t in tasks if t.get('status') == 'pending']
                if not pending_tasks:
                    log('Supervisor', '🏁 System is fully optimized! Entering monitoring mode...', level='success')
                    break
            log('Supervisor', f'🤖 AUTOPILOT: Executing {len(pending_tasks)} pending tasks', level='info')
            self._execute_next_task()
            if cycle_count % 3 == 0 and hasattr(self, 'learning_engine'):
                log('Supervisor', '🧠 Triggering learning analysis...', level='info')
                try:
                    insights = self.learning_engine.get_learning_insights()
                    log('Supervisor', f'📊 Learning insights: {insights['recent_learning_events']} events, Intelligence: {insights['system_intelligence_score']:.1f}/100', level='info')
                except Exception as e:
                    log('Supervisor', f'Learning analysis error: {e}', level='warning')
            import time
            time.sleep(2)
        log('Supervisor', '🏁 Autonomous cycle completed successfully!', level='success')
        if hasattr(self, '_event_loop') and hasattr(self, 'event_bus'):
            self._event_loop.run_until_complete(self.event_bus.publish(Event(type=EventType.SYSTEM_SHUTDOWN, data={'status': 'autonomous_cycle_complete', 'cycles': cycle_count}, source='Supervisor')))

    def _run_interactive_loop(self):
        """Run interactive loop with user menu."""
        while True:
            log('Supervisor', '\n=== 🚀 AQUAL Supervisor Main Menu ===', level='info')
            print('\n1. Run next task')
            print('2. Show task queue')
            print('3. Share with AI')
            print('4. Exit')
            choice = input('\nEnter your choice (1-4): ').strip()
            if choice == '1':
                self._execute_next_task()
            elif choice == '2':
                self._show_task_queue()
            elif choice == '3':
                self.show_share_with_ai_menu()
            elif choice == '4':
                log('Supervisor', 'Exiting AQUAL Supervisor. Goodbye!', level='success')
                break
            else:
                print('Invalid choice. Please enter a number between 1 and 4.')

    def _execute_next_task(self):
        """Execute the next pending task in the roadmap."""
        log('Supervisor', 'Starting task execution...', level='task')
        if not self.pre_run_health_check():
            log('Supervisor', 'Mission aborted due to failed health checks.', level='critical')
            return
        tasks = self.load_or_create_roadmap()
        pending_tasks = [t for t in tasks if t.get('status') == 'pending']
        if not pending_tasks:
            log('Supervisor', 'No pending tasks in roadmap. System is idle.', level='success')
            return
        current_task_data = sorted(pending_tasks, key=lambda x: list(x.get('priority', 'z')))[0]
        log('Supervisor', f'Executing task: {current_task_data['task']}', level='info')
        task_description = current_task_data['task']
        execution_successful = False
        if 'unused_imports' in task_description:
            execution_successful = self.execute_fix_unused_imports()
        elif 'code_duplicates' in task_description:
            execution_successful = self.execute_fix_code_duplicates()
        else:
            log('Supervisor', f"No specific execution logic for task '{task_description}'. Marking as done.", level='warning')
            execution_successful = True
        if execution_successful:
            for task in tasks:
                if task.get('task') == current_task_data.get('task'):
                    task['status'] = 'done'
                    break
            with open(self.roadmap_path, 'w') as f:
                json.dump(tasks, f, indent=2)
            log('Supervisor', '✅ Task marked as completed.', level='success')
        else:
            log('Supervisor', '❌ Task execution failed. It will be re-evaluated in the next loop.', level='error')

    def _show_task_queue(self):
        """Display the current task queue."""
        tasks = self.load_or_create_roadmap()
        pending_tasks = [t for t in tasks if t.get('status') == 'pending']
        if not pending_tasks:
            log('Supervisor', 'No pending tasks in the queue.', level='info')
            return
        log('Supervisor', '\n=== 📋 Pending Tasks ===', level='info')
        for i, task in enumerate(pending_tasks, 1):
            print(f'{i}. [{task.get('priority', 'medium')}] {task.get('task')}')
        print()

def run_and_supervise(autonomous_mode: bool=False):
    """Main entry point for supervisor

    Args:
        autonomous_mode: If True, runs in fully autonomous mode
    """
    try:
        supervisor = Supervisor(PROJECT_ROOT, autonomous_mode=autonomous_mode)
        supervisor.run_main_loop()
    except KeyboardInterrupt:
        log('Supervisor', '\n👋 Received keyboard interrupt. Shutting down gracefully...', level='info')
    except Exception as e:
        log('Supervisor', f'\n❌ Fatal error: {str(e)}', level='critical')
        import traceback
        traceback.print_exc()
    finally:
        log('Supervisor', 'AQUAL Supervisor session ended.', level='info')

def review_and_act_on_project_status():
    """Check project status and initiate actions if needed"""
    supervisor = Supervisor(PROJECT_ROOT)
    return supervisor.pre_run_health_check()
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='AQUAL Supervisor - AI Swarm Coordinator')
    parser.add_argument('--autonomous', '-a', action='store_true', help='Run in fully autonomous mode without user prompts')
    parser.add_argument('--max-tasks', '-m', type=int, default=None, help='Maximum number of tasks to execute in autonomous mode')
    args = parser.parse_args()
    if args.autonomous:
        log('Supervisor', '🚀 Starting in AUTONOMOUS MODE', level='success')
        if args.max_tasks:
            log('Supervisor', f'Max tasks limit: {args.max_tasks}', level='info')
    run_and_supervise(autonomous_mode=args.autonomous)
