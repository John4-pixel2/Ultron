"""
Grundlegende Verwendung des Success Trackers
"""

from success_tracker.collectors.coverage_collector import CoverageCollector
from success_tracker.collectors.pylint_collector import PylintCollector
from success_tracker.core import SuccessTracker

tracker = SuccessTracker(project_path=".")
