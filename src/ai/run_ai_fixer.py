"""
AI Fixer - The "Senior" Developer

This script reads a `refactoring_plan.json` created by the Architect AI
and attempts to apply the fixes one by one. It is highly focused and
its only job is to execute the plan.
"""

import difflib
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.config.config_loader import load_secrets_into_environment

load_secrets_into_environment()
from src.ai.developer_ai import DeveloperAI
from src.ai.grok_interface import GrokAPIClient


def get_file_content(relative_path: str) -> str | None:
    """Safely reads the content of a file."""
    full_path = PROJECT_ROOT / relative_path
    if not full_path.is_file():
        print(f"❌ ERROR: File not found at {full_path}")
        return None
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"❌ ERROR: Could not read file '{relative_path}': {e}")
        return None


def apply_fix_to_file(filepath: str, new_content: str) -> bool:
    """(CAUTION) Overwrites a file with new content."""
    full_path = PROJECT_ROOT / filepath
    try:
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True
    except Exception as e:
        print(f"❌ Failed to apply fix to {filepath}: {e}")
        return False


def record_rejected_fix(file_path: str, instruction: str):
    """Records a rejected fix to avoid proposing it again."""
    rejection_file = PROJECT_ROOT / "rejected_fixes.json"
    try:
        if rejection_file.exists():
            with open(rejection_file, "r", encoding="utf-8") as f:
                rejections = json.load(f)
        else:
            rejections = []
        rejection_entry = {"file_path": file_path, "instruction": instruction}
        if rejection_entry not in rejections:
            rejections.append(rejection_entry)
            with open(rejection_file, "w", encoding="utf-8") as f:
                json.dump(rejections, f, indent=4)
            print("📝 Rejection noted. The Architect will be informed on the next run.")
    except Exception as e:
        print(f"❌ Could not record rejected fix: {e}")


def run_fixer():
    """Main function to execute the refactoring plan."""
    plan_path = PROJECT_ROOT / "refactoring_plan.json"
    if not plan_path.exists():
        print("✅ No `refactoring_plan.json` found. Nothing to fix.")
        return
    with open(plan_path, "r", encoding="utf-8") as f:
        plan = json.load(f)
    if not plan:
        print("✅ Refactoring plan is empty. Nothing to do.")
        os.remove(plan_path)
        return
    print(f"🛠️ Starting AI Fixer. Executing plan with {len(plan)} steps.")
    grok_client = GrokAPIClient(
        api_key=os.environ.get("GROQ_API_KEY"), model="llama-3.1-70b-versatile"
    )
    dev_ai = DeveloperAI(client=grok_client)
    if not dev_ai.is_available():
        print("🔴 DeveloperAI is not available. Aborting.")
        return
    for i, task in enumerate(plan, 1):
        file_path = task.get("file_path")
        instruction = task.get("instruction")
        if not file_path or not instruction:
            print(f"Skipping invalid task in plan: {task}")
            continue
        print("\n" + "=" * 60)
        print(f"--- Task {i}/{len(plan)}: Fixing '{file_path}' ---")
        print(f"🏛️ Architect's Instruction: {instruction}")
        original_code = get_file_content(file_path)
        if original_code is None:
            continue
        success, result = dev_ai.propose_fix(file_path, original_code, instruction)
        if success and result and (result != original_code):
            fixed_code = result
            print("\n" + "-" * 10 + " KI-ÄNDERUNGSVORSCHLAG " + "-" * 10)
            diff = difflib.unified_diff(
                original_code.splitlines(keepends=True),
                fixed_code.splitlines(keepends=True),
                fromfile=f"a/{file_path}",
                tofile=f"b/{file_path}",
            )
            for line in diff:
                if line.startswith("+"):
                    print(f"\x1b[92m{line.strip()}\x1b[0m")
                elif line.startswith("-"):
                    print(f"\x1b[91m{line.strip()}\x1b[0m")
                elif line.startswith("^"):
                    continue
                else:
                    print(line.strip())
            user_choice = (
                input(f"\nDiesen Fix für '{file_path}' anwenden? ([y]es/[n]o): ")
                .lower()
                .strip()
            )
            if user_choice == "y":
                if apply_fix_to_file(file_path, fixed_code):
                    print(f"✅ Fix applied successfully to '{file_path}'.")
            else:
                print("⏩ Fix verworfen. Nächste Aufgabe wird bearbeitet.")
                record_rejected_fix(file_path, instruction)
        else:
            print(f"🔴 AI failed to provide a valid fix for '{file_path}'. Skipping.")
    print("\n" + "=" * 60)
    print("✅ AI Fixer has completed all tasks in the plan.")
    os.remove(plan_path)


if __name__ == "__main__":
    run_fixer()
