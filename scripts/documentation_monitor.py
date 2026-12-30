#!/usr/bin/env python3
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

        if results["manual_review_required"] > 0:
            print("Check documentation_update_tasks.json for manual updates")
    else:
        print("No documentation-requiring changes detected")


if __name__ == "__main__":
    main()
