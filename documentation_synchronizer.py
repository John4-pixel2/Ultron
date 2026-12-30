#!/usr/bin/env python3
"""
Documentation Synchronization System - Auto-Update Documentation with System Changes.

Ensures documentation remains updated when system components change.
Integrates with Orchestrator brain to track changes and update docs automatically.
"""

import hashlib
import json
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


class ChangeType(Enum):
    ADDED = "added"
    MODIFIED = "modified"
    DELETED = "deleted"
    RENAMED = "renamed"


@dataclass
class SystemChange:
    """Represents a system change that requires documentation update."""

    file_path: str
    change_type: ChangeType
    timestamp: datetime
    affected_docs: List[str]
    update_required: bool
    auto_update_possible: bool


class DocumentationSynchronizer:
    """Synchronizes documentation with system changes automatically."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.db_path = project_root / "data" / "documentation_sync.db"
        self.docs_root = project_root / "docs"
        self.readme_path = project_root / "README.md"
        self.readme_updated_path = project_root / "README_UPDATED.md"

        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("DocumentationSynchronizer")

        # Initialize database
        self._initialize_sync_database()

        # Load documentation mappings
        self.doc_mappings = self._load_documentation_mappings()

        # Load change patterns
        self.change_patterns = self._load_change_patterns()

    def _initialize_sync_database(self):
        """Initialize documentation synchronization database."""
        self.db_path.parent.mkdir(exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS system_changes (
                    id INTEGER PRIMARY KEY,
                    file_path TEXT,
                    change_type TEXT,
                    timestamp TIMESTAMP,
                    file_hash TEXT,
                    processed BOOLEAN DEFAULT FALSE,
                    documentation_updated BOOLEAN DEFAULT FALSE
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS documentation_mappings (
                    id INTEGER PRIMARY KEY,
                    source_file TEXT,
                    documentation_file TEXT,
                    mapping_type TEXT,
                    auto_update BOOLEAN DEFAULT TRUE,
                    last_updated TIMESTAMP
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS change_patterns (
                    id INTEGER PRIMARY KEY,
                    pattern_name TEXT,
                    file_pattern TEXT,
                    doc_sections TEXT,
                    update_template TEXT,
                    auto_applicable BOOLEAN DEFAULT TRUE
                )
            """
            )

    def _load_documentation_mappings(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load mappings between source files and documentation."""
        mappings = {
            # Core system files
            "src/ai/orchestrator_agent.py": [
                {
                    "doc_file": "README_UPDATED.md",
                    "sections": ["Features", "Intelligence Swarm Architecture"],
                    "auto_update": True,
                },
                {
                    "doc_file": "docs/ARCHITECTURE.md",
                    "sections": ["Core Services", "Intelligence Components"],
                    "auto_update": True,
                },
            ],
            # Banking system
            "src/core/banking_system.py": [
                {
                    "doc_file": "README_UPDATED.md",
                    "sections": ["Banking Components"],
                    "auto_update": True,
                }
            ],
            # Dashboard files
            "pages/ai_agents.py": [
                {
                    "doc_file": "README_UPDATED.md",
                    "sections": ["Usage"],
                    "auto_update": True,
                }
            ],
            # Configuration files
            "requirements.txt": [
                {
                    "doc_file": "README_UPDATED.md",
                    "sections": ["Installation"],
                    "auto_update": True,
                }
            ],
            # Mission goals
            ".mission_data/goals.json": [
                {
                    "doc_file": "README_UPDATED.md",
                    "sections": ["Success Metrics"],
                    "auto_update": True,
                }
            ],
        }

        # Store mappings in database
        with sqlite3.connect(self.db_path) as conn:
            for source_file, doc_mappings in mappings.items():
                for doc_mapping in doc_mappings:
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO documentation_mappings
                        (source_file, documentation_file, mapping_type, auto_update, last_updated)
                        VALUES (?, ?, ?, ?, ?)
                    """,
                        (
                            source_file,
                            doc_mapping["doc_file"],
                            "standard",
                            doc_mapping["auto_update"],
                            datetime.now(),
                        ),
                    )

        return mappings

    def _load_change_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Load patterns for detecting documentation-requiring changes."""
        patterns = {
            "class_added": {
                "file_patterns": ["*.py"],
                "code_pattern": r"class\s+(\w+)",
                "doc_sections": ["Features", "System Components"],
                "update_template": "Added new class: {class_name}",
            },
            "function_added": {
                "file_patterns": ["*.py"],
                "code_pattern": r"def\s+(\w+)",
                "doc_sections": ["API Documentation", "Usage Examples"],
                "update_template": "Added new function: {function_name}",
            },
            "endpoint_added": {
                "file_patterns": ["src/routes/*.py"],
                "code_pattern": r"@\w+\.(\w+)",
                "doc_sections": ["API Documentation"],
                "update_template": "Added new endpoint: {endpoint_name}",
            },
            "feature_flag": {
                "file_patterns": ["*.py"],
                "code_pattern": r"#\s*NEW_FEATURE:\s*(.+)",
                "doc_sections": ["Features", "What's New"],
                "update_template": "New feature: {feature_description}",
            },
            "config_change": {
                "file_patterns": ["*.env*", "config/*.py"],
                "code_pattern": r"(\w+)\s*=\s*(.+)",
                "doc_sections": ["Configuration", "Environment Setup"],
                "update_template": "Configuration option: {config_name} = {config_value}",
            },
        }

        # Store patterns in database
        with sqlite3.connect(self.db_path) as conn:
            for pattern_name, pattern_config in patterns.items():
                conn.execute(
                    """
                    INSERT OR REPLACE INTO change_patterns
                    (pattern_name, file_pattern, doc_sections, update_template, auto_applicable)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (
                        pattern_name,
                        json.dumps(pattern_config["file_patterns"]),
                        json.dumps(pattern_config["doc_sections"]),
                        pattern_config["update_template"],
                        pattern_config.get("auto_applicable", True),
                    ),
                )

        return patterns

    def monitor_system_changes(self) -> List[SystemChange]:
        """Monitor system for changes that require documentation updates."""
        print("🔍 MONITORING SYSTEM CHANGES")
        print("=" * 80)

        changes = []

        # Get current file hashes
        current_hashes = self._get_current_file_hashes()

        # Compare with stored hashes
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT file_path, file_hash FROM system_changes WHERE processed = FALSE"
            )
            stored_hashes = {row[0]: row[1] for row in cursor.fetchall()}

        # Detect new changes
        for file_path, current_hash in current_hashes.items():
            if (
                file_path not in stored_hashes
                or stored_hashes[file_path] != current_hash
            ):
                change = self._analyze_file_change(file_path, current_hash)
                changes.append(change)

                # Store change
                with sqlite3.connect(self.db_path) as conn:
                    conn.execute(
                        """
                        INSERT INTO system_changes
                        (file_path, change_type, timestamp, file_hash, processed, documentation_updated)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """,
                        (
                            file_path,
                            change.change_type.value,
                            change.timestamp,
                            current_hash,
                            False,
                            False,
                        ),
                    )

        # Mark processed changes
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE system_changes SET processed = TRUE WHERE processed = FALSE"
            )

        print(f"📊 Detected {len(changes)} changes requiring documentation attention")
        for change in changes[:5]:  # Show first 5
            print(f"   • {change.file_path} ({change.change_type.value})")

        return changes

    def _get_current_file_hashes(self) -> Dict[str, str]:
        """Get current hashes of all relevant files."""
        hashes = {}

        # Python files
        for py_file in self.project_root.rglob("*.py"):
            if not self._should_ignore_file(py_file):
                hashes[str(py_file.relative_to(self.project_root))] = (
                    self._calculate_file_hash(py_file)
                )

        # Configuration files
        config_patterns = ["*.env*", "requirements.txt", "*.json", "*.yaml", "*.yml"]
        for pattern in config_patterns:
            for config_file in self.project_root.rglob(pattern):
                if not self._should_ignore_file(config_file):
                    hashes[str(config_file.relative_to(self.project_root))] = (
                        self._calculate_file_hash(config_file)
                    )

        return hashes

    def _should_ignore_file(self, file_path: Path) -> bool:
        """Check if file should be ignored for monitoring."""
        ignore_patterns = [
            "venv/",
            ".git/",
            "__pycache__/",
            ".pytest_cache/",
            "*.pyc",
            "*.pyo",
            "*.pyd",
            ".DS_Store",
        ]

        file_str = str(file_path)
        return any(pattern in file_str for pattern in ignore_patterns)

    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate hash of file content."""
        try:
            with open(file_path, "rb") as f:
                return hashlib.md5(f.read()).hexdigest()
        except:
            return "unreadable"

    def _analyze_file_change(self, file_path: str, current_hash: str) -> SystemChange:
        """Analyze a file change to determine documentation impact."""
        full_path = self.project_root / file_path

        # Determine change type
        change_type = self._determine_change_type(full_path)

        # Find affected documentation
        affected_docs = self._find_affected_documentation(file_path)

        # Check if auto-update is possible
        auto_update_possible = self._can_auto_update(file_path, affected_docs)

        return SystemChange(
            file_path=file_path,
            change_type=change_type,
            timestamp=datetime.now(),
            affected_docs=affected_docs,
            update_required=len(affected_docs) > 0,
            auto_update_possible=auto_update_possible,
        )

    def _determine_change_type(self, file_path: Path) -> ChangeType:
        """Determine the type of change."""
        if not file_path.exists():
            return ChangeType.DELETED

        # Check if it's a new file (not in database)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM system_changes WHERE file_path = ?",
                (str(file_path.relative_to(self.project_root)),),
            )
            if cursor.fetchone()[0] == 0:
                return ChangeType.ADDED

        return ChangeType.MODIFIED

    def _find_affected_documentation(self, file_path: str) -> List[str]:
        """Find documentation files affected by a change."""
        affected_docs = []

        # Check direct mappings
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT documentation_file FROM documentation_mappings
                WHERE source_file = ? OR source_file = ?
            """,
                (file_path, file_path.split("/")[-1]),
            )

            for row in cursor.fetchall():
                affected_docs.append(row[0])

        # Check pattern-based mappings
        for pattern, mappings in self.doc_mappings.items():
            if self._file_matches_pattern(file_path, pattern):
                for mapping in mappings:
                    if mapping["doc_file"] not in affected_docs:
                        affected_docs.append(mapping["doc_file"])

        return affected_docs

    def _file_matches_pattern(self, file_path: str, pattern: str) -> bool:
        """Check if file path matches a pattern."""
        if "*" in pattern:
            # Simple glob matching
            pattern_parts = pattern.split("*")
            return all(part in file_path for part in pattern_parts)
        else:
            return file_path == pattern or file_path.endswith(pattern)

    def _can_auto_update(self, file_path: str, affected_docs: List[str]) -> bool:
        """Check if documentation can be automatically updated."""
        # Check if any affected docs have auto-update enabled
        with sqlite3.connect(self.db_path) as conn:
            for doc_file in affected_docs:
                cursor = conn.execute(
                    """
                    SELECT auto_update FROM documentation_mappings
                    WHERE source_file = ? AND documentation_file = ?
                """,
                    (file_path, doc_file),
                )

                result = cursor.fetchone()
                if result and result[0]:
                    return True

        return False

    def auto_update_documentation(self, changes: List[SystemChange]) -> Dict[str, Any]:
        """Automatically update documentation based on changes."""
        print("\n🔄 AUTO-UPDATING DOCUMENTATION")
        print("=" * 80)

        update_results = {
            "total_changes": len(changes),
            "auto_updated": 0,
            "manual_review_required": 0,
            "failed_updates": 0,
            "updated_files": [],
        }

        for change in changes:
            if not change.update_required:
                continue

            if change.auto_update_possible:
                success = self._perform_auto_update(change)
                if success:
                    update_results["auto_updated"] += 1
                    update_results["updated_files"].append(change.file_path)
                else:
                    update_results["failed_updates"] += 1
            else:
                update_results["manual_review_required"] += 1
                self._create_manual_update_task(change)

        print(f"📊 AUTO-UPDATE RESULTS:")
        print(f"   🔄 Auto-updated: {update_results['auto_updated']}")
        print(
            f"   📋 Manual review required: {update_results['manual_review_required']}"
        )
        print(f"   ❌ Failed updates: {update_results['failed_updates']}")

        return update_results

    def _perform_auto_update(self, change: SystemChange) -> bool:
        """Perform automatic documentation update."""
        try:
            for doc_file in change.affected_docs:
                doc_path = self.project_root / doc_file

                if not doc_path.exists():
                    continue

                # Read current documentation
                content = doc_path.read_text()

                # Extract changes from source file
                changes = self._extract_documentation_changes(change.file_path)

                # Update documentation
                updated_content = self._apply_documentation_updates(
                    content, changes, doc_file
                )

                # Write updated documentation
                doc_path.write_text(updated_content)

                # Mark as updated in database
                with sqlite3.connect(self.db_path) as conn:
                    conn.execute(
                        """
                        UPDATE system_changes
                        SET documentation_updated = TRUE
                        WHERE file_path = ? AND timestamp = ?
                    """,
                        (change.file_path, change.timestamp),
                    )

                self.logger.info(
                    f"Auto-updated {doc_file} based on changes to {change.file_path}"
                )

            return True

        except Exception as e:
            self.logger.error(
                f"Failed to auto-update documentation for {change.file_path}: {e}"
            )
            return False

    def _extract_documentation_changes(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract documentation-relevant changes from source file."""
        changes = []
        full_path = self.project_root / file_path

        if not full_path.exists():
            return changes

        content = full_path.read_text()

        # Extract new classes
        import re

        classes = re.findall(r"class\s+(\w+)", content)
        for class_name in classes:
            changes.append(
                {
                    "type": "class",
                    "name": class_name,
                    "description": f"New class: {class_name}",
                }
            )

        # Extract new functions
        functions = re.findall(r"def\s+(\w+)", content)
        for func_name in functions:
            changes.append(
                {
                    "type": "function",
                    "name": func_name,
                    "description": f"New function: {func_name}",
                }
            )

        # Extract feature flags
        features = re.findall(r"#\s*NEW_FEATURE:\s*(.+)", content)
        for feature in features:
            changes.append(
                {
                    "type": "feature",
                    "name": feature.strip(),
                    "description": f"New feature: {feature.strip()}",
                }
            )

        return changes

    def _apply_documentation_updates(
        self, content: str, changes: List[Dict[str, Any]], doc_file: str
    ) -> str:
        """Apply documentation updates to content."""
        lines = content.split("\n")
        updated_lines = lines.copy()

        # Find appropriate sections to update
        for change in changes:
            if doc_file == "README_UPDATED.md":
                updated_lines = self._update_readme_updated(updated_lines, change)
            elif doc_file == "docs/ARCHITECTURE.md":
                updated_lines = self._update_architecture_doc(updated_lines, change)

        return "\n".join(updated_lines)

    def _update_readme_updated(
        self, lines: List[str], change: Dict[str, Any]
    ) -> List[str]:
        """Update README_UPDATED.md with changes."""
        # Find Features section
        features_section = -1
        for i, line in enumerate(lines):
            if "## ✨ Features" in line:
                features_section = i
                break

        if features_section >= 0 and change["type"] == "feature":
            # Add new feature to features section
            insert_pos = features_section + 2  # After header and empty line

            # Find next section to insert before
            next_section = len(lines)
            for i in range(features_section + 2, len(lines)):
                if lines[i].startswith("## "):
                    next_section = i
                    break

            # Insert new feature
            feature_line = f"- 🆕 {change['description']}"
            lines.insert(insert_pos, feature_line)

        return lines

    def _update_architecture_doc(
        self, lines: List[str], change: Dict[str, Any]
    ) -> List[str]:
        """Update ARCHITECTURE.md with changes."""
        # Find appropriate section and update
        if change["type"] == "class":
            # Add to Core Services section
            for i, line in enumerate(lines):
                if "### 2. Core Services" in line:
                    # Find end of this section
                    end_section = i + 1
                    while end_section < len(lines) and not lines[
                        end_section
                    ].startswith("### "):
                        end_section += 1

                    # Insert new class
                    class_line = f"- **{change['name']}**: {change['description']}"
                    lines.insert(end_section - 1, class_line)
                    break

        return lines

    def _create_manual_update_task(self, change: SystemChange):
        """Create a manual update task for documentation."""
        task = {
            "created_at": datetime.now().isoformat(),
            "file_path": change.file_path,
            "change_type": change.change_type.value,
            "affected_docs": change.affected_docs,
            "priority": "MEDIUM",
            "description": f"Update documentation for {change.file_path}",
            "auto_update_not_possible": True,
        }

        # Save task to file
        tasks_file = self.project_root / "documentation_update_tasks.json"
        tasks = []

        if tasks_file.exists():
            with open(tasks_file, "r") as f:
                tasks = json.load(f)

        tasks.append(task)

        with open(tasks_file, "w") as f:
            json.dump(tasks, f, indent=2)

        self.logger.info(f"Created manual update task for {change.file_path}")

    def setup_continuous_monitoring(self) -> Dict[str, Any]:
        """Setup continuous monitoring for documentation synchronization."""
        print("\n🔄 SETTING UP CONTINUOUS MONITORING")
        print("=" * 80)

        # Create monitoring script
        monitor_script = self.project_root / "scripts" / "documentation_monitor.py"
        monitor_script.parent.mkdir(exist_ok=True)

        script_content = '''#!/usr/bin/env python3
"""
Documentation Monitor - Continuous monitoring script.

Run this script periodically to check for system changes and update documentation.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from documentation_synchronizer import DocumentationSynchronizer

def main():
    """Main monitoring function."""
    synchronizer = DocumentationSynchronizer(project_root)

    # Monitor for changes
    changes = synchronizer.monitor_system_changes()

    if changes:
        print(f"Found {len(changes)} changes requiring documentation attention")

        # Auto-update where possible
        results = synchronizer.auto_update_documentation(changes)

        print(f"Auto-updated: {results['auto_updated']}")
        print(f"Manual review required: {results['manual_review_required']}")

        if results['manual_review_required'] > 0:
            print("Check documentation_update_tasks.json for manual updates")
    else:
        print("No documentation-requiring changes detected")

if __name__ == "__main__":
    main()
'''

        monitor_script.write_text(script_content)

        # Create GitHub Actions workflow
        workflows_dir = self.project_root / ".github" / "workflows"
        workflows_dir.mkdir(parents=True, exist_ok=True)

        workflow_file = workflows_dir / "documentation-sync.yml"
        workflow_content = """name: Documentation Synchronization

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  sync-documentation:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.13'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt

    - name: Sync documentation
      run: |
        python scripts/documentation_monitor.py

    - name: Commit documentation updates
      run: |
        git config --local user.email "action@github.com"
        git config --local user.name "GitHub Action"
        git add README*.md docs/
        git diff --staged --quiet || git commit -m "Auto-update documentation [skip ci]"
        git push
"""

        workflow_file.write_text(workflow_content)

        setup_result = {
            "monitor_script": str(monitor_script),
            "github_workflow": str(workflow_file),
            "continuous_monitoring": True,
            "auto_sync_enabled": True,
        }

        print(f"✅ Continuous monitoring setup complete!")
        print(f"   📄 Monitor script: {monitor_script}")
        print(f"   🔄 GitHub workflow: {workflow_file}")

        return setup_result

    def generate_sync_report(self) -> Dict[str, Any]:
        """Generate comprehensive synchronization report."""
        print("\n📊 GENERATING DOCUMENTATION SYNC REPORT")
        print("=" * 80)

        with sqlite3.connect(self.db_path) as conn:
            # Get statistics
            total_changes = conn.execute(
                "SELECT COUNT(*) FROM system_changes"
            ).fetchone()[0]
            processed_changes = conn.execute(
                "SELECT COUNT(*) FROM system_changes WHERE processed = TRUE"
            ).fetchone()[0]
            updated_docs = conn.execute(
                "SELECT COUNT(*) FROM system_changes WHERE documentation_updated = TRUE"
            ).fetchone()[0]

            # Get recent changes
            cursor = conn.execute(
                """
                SELECT file_path, change_type, timestamp, documentation_updated
                FROM system_changes
                ORDER BY timestamp DESC
                LIMIT 10
            """
            )
            recent_changes = [
                {
                    "file_path": row[0],
                    "change_type": row[1],
                    "timestamp": row[2],
                    "documentation_updated": bool(row[3]),
                }
                for row in cursor.fetchall()
            ]

        report = {
            "generated_at": datetime.now().isoformat(),
            "statistics": {
                "total_changes": total_changes,
                "processed_changes": processed_changes,
                "updated_documentation": updated_docs,
                "sync_rate": (
                    (updated_docs / total_changes * 100) if total_changes > 0 else 0
                ),
            },
            "recent_changes": recent_changes,
            "monitoring_status": "Active",
            "auto_update_enabled": True,
        }

        # Save report
        report_file = self.project_root / "documentation_sync_report.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)

        print(f"📄 Sync report saved: {report_file}")
        print(f"📊 Sync rate: {report['statistics']['sync_rate']:.1f}%")

        return report


def main():
    """Main synchronization function."""
    print("🔄 DOCUMENTATION SYNCHRONIZATION SYSTEM")
    print("=" * 80)
    print("Auto-updating documentation with system changes")
    print()

    synchronizer = DocumentationSynchronizer(Path(__file__).parent)

    # Monitor changes
    changes = synchronizer.monitor_system_changes()

    # Auto-update documentation
    if changes:
        results = synchronizer.auto_update_documentation(changes)
    else:
        results = {"auto_updated": 0, "manual_review_required": 0}

    # Setup continuous monitoring
    setup_result = synchronizer.setup_continuous_monitoring()

    # Generate report
    report = synchronizer.generate_sync_report()

    print(f"\n✅ DOCUMENTATION SYNCHRONIZATION COMPLETE!")
    print(f"🔄 Changes detected: {len(changes)}")
    print(f"📝 Auto-updated: {results['auto_updated']}")
    print(f"📋 Manual review: {results['manual_review_required']}")
    print(f"🔄 Continuous monitoring: {setup_result['continuous_monitoring']}")
    print(f"📊 Sync rate: {report['statistics']['sync_rate']:.1f}%")


if __name__ == "__main__":
    main()
