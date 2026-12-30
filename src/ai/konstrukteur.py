"""Module for konstrukteur."""
import ast
import shutil
import sys
from pathlib import Path

from src.ai.agent_factory import AgentFactory
from src.ai.agent_types import AgentType
from src.ai.developer_ai import DeveloperAI
from src.ai.knowledge.knowledge_manager import KnowledgeManager
from src.ai.psychological_learning_bridge import PsychologicalLearningBridge
from src.ai.safe_repair_loop import SafeRepairLoop
from src.ai.triage_agent import TriageAgent


class Konstrukteur:
    """
    Orchestriert die Erstellung neuer Features von der Anforderung bis zum getesteten Code.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.sandbox_path = project_root / '.sandbox'
        factory = AgentFactory()
        agents = factory.create_agents()
        self.triage_agent: TriageAgent = agents.get(AgentType.TRIAGE)
        self.developer: DeveloperAI = agents.get(AgentType.DEVELOPER)
        self.knowledge_manager = KnowledgeManager(project_root)

    def _setup_sandbox(self):
        print('Konstrukteur: Bereite sichere Sandbox vor...')
        if self.sandbox_path.exists():
            shutil.rmtree(self.sandbox_path)
        shutil.copytree(self.project_root, self.sandbox_path, ignore=shutil.ignore_patterns('.git', '.idea', '.sandbox', '__pycache__'))
        print(f'Konstrukteur: Sandbox unter {self.sandbox_path} erstellt.')

    @staticmethod
    def _validate_generated_code(code: str) -> bool:
        try:
            ast.parse(code)
            return True
        except SyntaxError as e:
            print(f'Konstrukteur: ❌ Invalid Python code generated. Syntax error: {e}')
            return False

    def _handle_docstring_step(self, step: dict, original_code: str) -> tuple[bool, str]:
        print(f"Konstrukteur: Beginne 'Chunking' für Docstrings in {step['file_path']}...")
        try:
            tree = ast.parse(original_code)
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and not ast.get_docstring(node)]
            if not functions:
                print('Konstrukteur: Keine Funktionen ohne Docstrings gefunden.')
                return True, original_code # Success, no change needed

            code_changed = False
            temp_code = original_code
            for func in functions:
                func_code_str = ast.unparse(func)
                print(f"  - Fordere Docstring für Funktion '{func.name}' an...")
                success, docstring = self.developer.generate_docstring(func_code_str)
                if success and docstring:
                    # Re-parse the temp_code to insert the new docstring correctly
                    temp_tree = ast.parse(temp_code)
                    for node in ast.walk(temp_tree):
                        if isinstance(node, ast.FunctionDef) and node.name == func.name:
                            docstring_node = ast.Expr(value=ast.Constant(value=docstring))
                            node.body.insert(0, docstring_node)
                            code_changed = True
                            print(f"    - ✅ Docstring für '{func.name}' erfolgreich generiert.")
                            break
                    if code_changed:
                        temp_code = ast.unparse(temp_tree)
            return True, temp_code if code_changed else original_code
        except SyntaxError:
            print(f'Konstrukteur: FEHLER! Konnte Datei nicht parsen für Chunking: {step['file_path']}')
            return False, original_code

    def _handle_generic_step(self, step: dict, original_code: str) -> tuple[bool, str]:
        knowledge = self.knowledge_manager.get_relevant_knowledge(
            step['instruction']
        )
        knowledge_context = "\n".join(
            f"- {entry['solution']} ({entry['file']})" for entry in knowledge[:3]
        )
        success, new_code = self.developer.propose_fix(
            file_path=step['file_path'],
            content=original_code,
            instruction=step['instruction'],
            knowledge_context=knowledge_context or None,
        )
        if not success:
            print(f'Konstrukteur: FEHLER! DeveloperAI konnte keinen Code generieren. {new_code}')
        return success, new_code

    def _apply_changes_to_project(self, successful_steps: list) -> bool:
        target_files = [step['file_path'] for step in successful_steps]

        def repair(safe_sandbox_root: Path) -> bool:
            for file_rel_path in target_files:
                candidate = self.sandbox_path / file_rel_path
                destination = safe_sandbox_root / file_rel_path
                if not candidate.exists():
                    return False
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(candidate, destination)
            return True

        def validate(root: Path) -> bool:
            from src.utils.test_runner import run_tests_in_sandbox

            test_target = root / 'tests' / 'unit'
            return run_tests_in_sandbox(str(test_target))['passed']

        loop = SafeRepairLoop(self.project_root)
        learning_bridge = PsychologicalLearningBridge(self.project_root)
        outcome = loop.run(
            target_files,
            repair,
            validate,
            on_outcome=learning_bridge.record_outcome,
        )
        if not outcome.success:
            print(
                f'Konstrukteur: Sichere Übernahme fehlgeschlagen ({outcome.phase}). '
                f'{outcome.message}'
            )
            return False

        for step in successful_steps:
            instruction = step.get('instruction')
            solution_summary = step['description']
            if instruction:
                solution_summary = f"{solution_summary} | Instruction: {instruction}"
            self.knowledge_manager.add_successful_fix(
                issue_type="refactoring",
                file_path=step['file_path'],
                solution_summary=solution_summary
            )

        print('Konstrukteur: Änderungen wurden erfolgreich in das Hauptprojekt integriert.')
        return True

    def execute_refactoring_plan(self, strategic_plan: dict, autonomous_mode: bool = False):
        print(f"Konstrukteur: Refactoring-Plan erhalten: '{strategic_plan['analysis_summary']}'")
        self._setup_sandbox()
        from src.utils.test_runner import run_tests_in_sandbox

        if not self.triage_agent or not self.developer:
            print('Konstrukteur: FEHLER! Triage- oder Developer-Agent nicht verfügbar.')
            return

        detailed_steps = self.triage_agent.break_down_strategic_task(strategic_plan)
        if not detailed_steps:
            print('Konstrukteur: FEHLER! TriageAgent konnte keinen detaillierten Plan erstellen.')
            return

        print(f'Konstrukteur: Strategischer Plan wurde in {len(detailed_steps)} konkrete Schritte zerlegt.')
        successful_steps = []

        for i, step in enumerate(detailed_steps):
            print(f'\n--- Schritt {i + 1}/{len(detailed_steps)}: {step['description']} ---')
            target_file_path = self.sandbox_path / step['file_path']
            original_code = target_file_path.read_text(encoding='utf-8') if target_file_path.exists() else ''

            success, new_code = (self._handle_docstring_step(step, original_code) if 'docstrings' in step['description'].lower()
                                 else self._handle_generic_step(step, original_code))

            if not success or not self._validate_generated_code(new_code):
                print('Konstrukteur: FEHLER! Schritt fehlgeschlagen oder Code-Validierung fehlgeschlagen. Plan wird abgebrochen.')
                break

            target_file_path.parent.mkdir(parents=True, exist_ok=True)
            target_file_path.write_text(new_code, encoding='utf-8')
            print(f"Konstrukteur: Änderung in Sandbox-Datei '{step['file_path']}' geschrieben.")

            test_results = run_tests_in_sandbox(str(self.sandbox_path / 'tests/unit/'))
            if not test_results['passed']:
                print(f'Konstrukteur: ⚠️ Tests sind nach Schritt {i + 1} fehlgeschlagen. Breche Plan ab und führe Rollback durch.')
                target_file_path.write_text(original_code, encoding='utf-8')
                break

            successful_steps.append(step)

        print('Konstrukteur: Alle ausführbaren Schritte abgeschlossen.')
        if not successful_steps:
            print('Konstrukteur: Keine erfolgreichen Änderungen zum Übernehmen.')
            return

        apply_changes = autonomous_mode or input(f'Möchten Sie die {len(successful_steps)} Änderungen übernehmen? (yes/no): ').lower() == 'yes'

        if apply_changes:
            self._apply_changes_to_project(successful_steps)
        else:
            print('Konstrukteur: Integration vom Benutzer abgelehnt.')

        print('Konstrukteur: Mission abgeschlossen.')
