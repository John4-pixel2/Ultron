"""
Report Generation Utility

This script reads data from the AI Success Tracker and generates a
text-based summary report that can be used for documentation or
pasted into visualization tools like flowith.io.
"""

import os
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
try:
    from src.ai.success_tracker import SuccessTracker
except ImportError:
    print(
        "🔴 ERROR: Could not import SuccessTracker. Ensure 'src/ai/success_tracker.py' exists."
    )
    sys.exit(1)


def generate_performance_report():
    """
    Loads tracker data and prints a summary of AI agent performance.
    """
    print("--- 📊 AI Performance Report ---")
    storage_path = PROJECT_ROOT / "ai_tracker_events.json"
    tracker = SuccessTracker(storage_path=storage_path)
    if not tracker.events:
        print("No tracking data found. Run the supervisor to generate data.")
        return
    print(f"\nTotal events recorded: {len(tracker.events)}")
    overall_success_rate = tracker.get_success_rate()
    print(f"Overall AI Success Rate: {overall_success_rate:.2f}%")
    event_types = sorted(list(set((e["event_type"] for e in tracker.events))))
    if not event_types:
        return
    print("\n--- Success Rate by Task Type ---")
    for event_type in event_types:
        rate = tracker.get_success_rate(event_type)
        count = sum((1 for e in tracker.events if e["event_type"] == event_type))
        print(f"- {event_type:<20}: {rate:>6.2f}%  ({count} events)")
    print(
        "\nReport generated. You can copy this summary into flowith.io to create charts."
    )


if __name__ == "__main__":
    generate_performance_report()
