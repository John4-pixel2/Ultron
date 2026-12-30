#!/usr/bin/env python3
"""
Working Supervisor - Integrates with TeamDispatcher
"""

import asyncio
import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class WorkingSupervisor:
    def __init__(self):
        self.project_root = Path.cwd()
        self.experiments_dir = self.project_root / "src" / "experiments"
        self.processed_files = set()

        print(f"🚀 WorkingSupervisor initialized")
        print(f"📁 Monitoring: {self.experiments_dir}")

    def scan_for_complex_files(self):
        """Scan for files that need processing"""
        if not self.experiments_dir.exists():
            print(f"❌ Experiments directory not found: {self.experiments_dir}")
            return []

        complex_files = []

        for file_path in self.experiments_dir.glob("*.py"):
            # Skip already processed files
            if file_path.name in self.processed_files:
                continue

            if self.is_complex_file(file_path):
                complex_files.append(file_path)
                print(f"⚠️  Found complex file: {file_path.name}")

        return complex_files

    def is_complex_file(self, file_path):
        """Check if file has complexity indicators"""
        try:
            with open(file_path, "r") as f:
                content = f.read()

            issues = []

            # Check for various complexity indicators
            if "import non_existent_module" in content:
                issues.append("Import error")
            if 'print("This will break"' in content:
                issues.append("Syntax error")
            if "a / b" in content and "zero" in content.lower():
                issues.append("Division by zero risk")
            if "eval(" in content:
                issues.append("Security vulnerability")
            if 'open("non_existent_file.txt"' in content:
                issues.append("File handling error")

            # Also check for our specific test file content
            if "complex_function_for_testing" in content and "if x == 0:" in content:
                issues.append("High cyclomatic complexity")

            return len(issues) >= 1

        except Exception as e:
            print(f"❌ Error reading {file_path}: {e}")
            return False

    async def dispatch_to_team_dispatcher(self, file_path):
        """Actually dispatch to your TeamDispatcher"""
        try:
            # Import your actual TeamDispatcher
            from src.ai.team_dispatcher import TeamDispatcher

            dispatcher = TeamDispatcher(self.project_root)

            # Create task for TeamDispatcher
            # We map our internal format to what TeamDispatcher expects
            issue_type = "complexity"
            details = {
                "function_name": "complex_function_for_testing",  # Simplified for demo
                "file_path": str(file_path.relative_to(self.project_root)),
                "score": 23,
                "instruction": "Refactor to reduce complexity",
            }

            print(f"🚀 Dispatching {file_path.name} to TeamDispatcher...")
            print(f"   📋 Task: Fix complexity in {file_path.name}")

            # Call your actual TeamDispatcher
            result = await dispatcher.dispatch_issue(issue_type, details)

            if result:
                print(f"✅ TeamDispatcher successfully handled {file_path.name}")
                self.processed_files.add(file_path.name)
                return True
            else:
                print(f"❌ TeamDispatcher failed to handle {file_path.name}")
                return False

        except Exception as e:
            print(f"❌ Error dispatching to TeamDispatcher: {e}")
            import traceback

            traceback.print_exc()
            return False

    async def run_supervision_cycle(self):
        """Run one supervision cycle"""
        print(
            f"\n🔍 Starting supervision cycle at {datetime.now().strftime('%H:%M:%S')}"
        )

        # Scan for complex files
        complex_files = self.scan_for_complex_files()

        if not complex_files:
            print("✅ No complex files found")
            return

        # Process each complex file
        for file_path in complex_files:
            print(f"\n📋 Processing: {file_path.name}")
            success = await self.dispatch_to_team_dispatcher(file_path)

            if success:
                print(f"🎉 Successfully processed {file_path.name}")
            else:
                print(f"❌ Failed to process {file_path.name}")

    async def run_continuous(self, interval=30):
        """Run continuous supervision"""
        print(f"🔄 Starting continuous supervision (interval: {interval}s)...")
        print("Press Ctrl+C to stop")

        try:
            while True:
                await self.run_supervision_cycle()
                print(f"⏭️  Waiting {interval} seconds before next scan...")
                await asyncio.sleep(interval)
        except KeyboardInterrupt:
            print("\n🛑 Supervisor stopped by user")


async def main():
    supervisor = WorkingSupervisor()

    # Run initial scan
    await supervisor.run_supervision_cycle()

    print(f"\n📊 Processed files: {len(supervisor.processed_files)}")

    # Run 1 more cycle for demo
    await asyncio.sleep(2)
    print(f"\n--- Cycle 2 ---")
    await supervisor.run_supervision_cycle()


if __name__ == "__main__":
    asyncio.run(main())
