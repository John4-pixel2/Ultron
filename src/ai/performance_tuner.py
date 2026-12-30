"""
Performance-Tuner Sub-Agent

This module uses Python's built-in cProfile to analyze the performance
of specific functions and provides a summary.
"""

import cProfile
import importlib.util
import io
import pstats
import sys
from pathlib import Path
from typing import Any, Dict, List


class PerformanceTuner:
    """A sub-agent that profiles Python functions."""

    def profile_function(
        self,
        file_path: str,
        function_name: str,
        func_args: List[Any] = None,
        func_kwargs: Dict[str, Any] = None,
    ) -> dict:
        """
        Profiles a specific function within a file and returns a structured
        summary of the profile.

        Args:
            file_path (str): The relative path to the Python file.
            function_name (str): The name of the function to profile.
            func_args (List[Any], optional): A list of positional arguments for the function.
            func_kwargs (Dict[str, Any], optional): A dictionary of keyword arguments for the function.
        """
        if func_args is None:
            func_args = []
        if func_kwargs is None:
            func_kwargs = {}
        try:
            module_name = Path(file_path).stem
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if not spec or not spec.loader:
                return {"error": f"Could not create module spec for {file_path}."}
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            func_to_profile = getattr(module, function_name, None)
            if not callable(func_to_profile):
                return {
                    "error": f"Function '{function_name}' not found or not callable in '{file_path}'."
                }
            pr = cProfile.Profile()
            pr.enable()
            func_to_profile(*func_args, **func_kwargs)
            pr.disable()
            s = io.StringIO()
            ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
            ps.print_stats()
            stats_list = []
            for func, (cc, nc, tt, ct, callers) in ps.stats.items():
                stats_list.append(
                    {
                        "function": f"{func[0]}:{func[1]}({func[2]})",
                        "ncalls": nc,
                        "tottime": tt,
                        "cumtime": ct,
                    }
                )
            return {
                "success": True,
                "summary": s.getvalue(),
                "data": sorted(stats_list, key=lambda x: x["cumtime"], reverse=True)[
                    :10
                ],
            }
        except Exception as e:
            return {"error": f"An unexpected error occurred during profiling: {e}"}
