"""
Performance Profiling Utility

This module provides a simple context manager to profile code execution using
Python's built-in cProfile module. It helps identify performance bottlenecks
by showing which functions take the most time to execute.
"""

import cProfile
import io
import pstats

from src.utils.agent_log import log


class PerformanceProfiler:
    """A context manager for profiling code blocks."""

    def __init__(self, enabled: bool = True, top_n: int = 20):
        """
        Initializes the profiler.

        Args:
            enabled: If False, the profiler does nothing.
            top_n: The number of top functions to show in the summary.
        """
        self.profiler = cProfile.Profile()
        self.enabled = enabled
        self.top_n = top_n

    def __enter__(self):
        """Starts the profiler."""
        if self.enabled:
            log("Profiler", "Starting performance profiling...")
            self.profiler.enable()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Stops the profiler and prints the analysis."""
        if self.enabled:
            self.profiler.disable()
            log("Profiler", "Profiling complete. Generating performance report...")
            s = io.StringIO()
            ps = pstats.Stats(self.profiler, stream=s).sort_stats("cumulative")
            ps.print_stats(self.top_n)
            print("\n" + "=" * 25 + " PERFORMANCE REPORT " + "=" * 25)
            print(s.getvalue())
            print("=" * 70 + "\n")
