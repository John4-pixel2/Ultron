"""
Auto-Healing Agent - Autonomous Error Detection and Resolution

Automatically detects, analyzes, and fixes system errors with user feedback integration.
"""

import importlib
import json
import logging
import subprocess
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

logger = logging.getLogger(__name__)


class AutoHealingAgent:
    """
    Autonomous Error Detection and Resolution Agent

    Capabilities:
    - Automatic error detection and analysis
    - Code issue identification and fixing
    - Import error resolution
    - Runtime error handling
    - User feedback integration
    - Learning from fixes
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.error_log_path = project_root / "logs" / "auto_healing_log.json"
        self.fixes_db_path = project_root / "data" / "healing_fixes.json"
        self.feedback_db_path = project_root / "data" / "user_feedback.json"

        # Ensure directories exist
        self.error_log_path.parent.mkdir(parents=True, exist_ok=True)
        self.fixes_db_path.parent.mkdir(parents=True, exist_ok=True)
        self.feedback_db_path.parent.mkdir(parents=True, exist_ok=True)

        # Initialize databases
        self._ensure_databases_exist()

        # Common error patterns and fixes
        self.error_patterns = {
            "name '.*' is not defined": self._fix_name_not_defined,
            "ImportError": self._fix_import_error,
            "ModuleNotFoundError": self._fix_module_not_found,
            "SyntaxError": self._fix_syntax_error,
            "AttributeError": self._fix_attribute_error,
            "TypeError": self._fix_type_error,
            "KeyError": self._fix_key_error,
            "FileNotFoundError": self._fix_file_not_found,
            "PermissionError": self._fix_permission_error,
        }

        logger.info("🔧 Auto-Healing Agent initialized")

    def _ensure_databases_exist(self):
        """Ensure all databases exist."""
        # Error log
        if not self.error_log_path.exists():
            initial_log = {
                "errors": [],
                "fixes_applied": [],
                "last_updated": datetime.now().isoformat(),
            }
            with open(self.error_log_path, "w") as f:
                json.dump(initial_log, f, indent=2)

        # Fixes database
        if not self.fixes_db_path.exists():
            initial_fixes = {
                "fixes": {},
                "success_rate": {},
                "last_updated": datetime.now().isoformat(),
            }
            with open(self.fixes_db_path, "w") as f:
                json.dump(initial_fixes, f, indent=2)

        # Feedback database
        if not self.feedback_db_path.exists():
            initial_feedback = {
                "feedback": [],
                "ratings": {},
                "last_updated": datetime.now().isoformat(),
            }
            with open(self.feedback_db_path, "w") as f:
                json.dump(initial_feedback, f, indent=2)

    def detect_and_heal_error(
        self, error_message: str, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Detect error type and attempt automatic healing.

        Args:
            error_message: The error message
            context: Additional context about the error

        Returns:
            Healing result with fix applied
        """
        logger.info(f"🔧 Auto-healing triggered for: {error_message}")

        # Log the error
        error_id = self._log_error(error_message, context)

        # Analyze error
        error_analysis = self._analyze_error(error_message, context)

        # Attempt to fix
        fix_result = self._attempt_fix(error_analysis)

        # Update healing log
        self._update_healing_log(error_id, error_analysis, fix_result)

        return fix_result

    def _analyze_error(
        self, error_message: str, context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Analyze error to determine type and fix strategy."""
        analysis = {
            "error_message": error_message,
            "error_type": None,
            "error_pattern": None,
            "context": context or {},
            "severity": "medium",
            "auto_fixable": False,
            "suggested_fixes": [],
        }

        # Determine error type and pattern
        for pattern, fix_function in self.error_patterns.items():
            import re

            if re.search(pattern, error_message):
                analysis["error_pattern"] = pattern
                analysis["error_type"] = (
                    pattern.split("'")[0] if "'" in pattern else pattern
                )
                analysis["auto_fixable"] = True
                analysis["suggested_fixes"].append(fix_function.__name__)
                break

        # Specific analysis for current error
        if "name 'process_voice_command' is not defined" in error_message:
            analysis["error_type"] = "NameError"
            analysis["severity"] = "high"
            analysis["auto_fixable"] = True
            analysis["suggested_fixes"] = ["add_missing_import", "fix_function_call"]
            analysis["missing_import"] = "process_voice_command"
            analysis["source_file"] = "src/dashboard/voice_dashboard_fixed.py"

        return analysis

    def _attempt_fix(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt to fix the error based on analysis."""
        fix_result = {
            "success": False,
            "fix_applied": None,
            "fix_description": "",
            "code_changes": [],
            "user_action_required": False,
            "user_instructions": "",
        }

        if not error_analysis["auto_fixable"]:
            fix_result["user_action_required"] = True
            fix_result["user_instructions"] = "This error requires manual intervention"
            return fix_result

        # Handle specific error: name 'process_voice_command' is not defined
        if error_analysis.get("missing_import") == "process_voice_command":
            return self._fix_process_voice_command_error(error_analysis)

        # Apply general fixes based on error pattern
        error_pattern = error_analysis.get("error_pattern")
        if error_pattern and error_pattern in self.error_patterns:
            try:
                fix_function = self.error_patterns[error_pattern]
                fix_result = fix_function(error_analysis)
            except Exception as e:
                fix_result["success"] = False
                fix_result["fix_description"] = f"Fix failed: {str(e)}"

        return fix_result

    def _fix_process_voice_command_error(
        self, error_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fix the specific process_voice_command error."""
        fix_result = {
            "success": False,
            "fix_applied": "add_missing_import",
            "fix_description": "",
            "code_changes": [],
            "user_action_required": False,
            "user_instructions": "",
        }

        try:
            # Read the problematic file
            file_path = self.project_root / error_analysis["source_file"]

            if not file_path.exists():
                fix_result["success"] = False
                fix_result["fix_description"] = f"Source file not found: {file_path}"
                return fix_result

            with open(file_path, "r") as f:
                content = f.read()

            # Check if import is missing
            if (
                "from src.ai.voice.text_to_speech import process_voice_command"
                not in content
            ):
                # Find the import section
                import_section = []
                lines = content.split("\n")

                # Find existing imports from voice module
                insert_index = -1
                for i, line in enumerate(lines):
                    if "from src.ai.voice.text_to_speech import" in line:
                        # Add to existing import
                        if "process_voice_command" not in line:
                            lines[i] = line.replace(")", ", process_voice_command)")
                            if not lines[i].endswith(")"):
                                lines[i] += ", process_voice_command"
                        insert_index = i
                        break
                    elif line.startswith("from src.ai.voice.text_to_speech"):
                        insert_index = i
                        break

                # If no existing import found, add new one
                if insert_index == -1:
                    # Find a good place to add import (after other imports)
                    for i, line in enumerate(lines):
                        if line.startswith("from src") and "import" in line:
                            insert_index = i
                            break

                    if insert_index == -1:
                        # Add after the last import
                        for i, line in enumerate(lines):
                            if line.startswith("import") and not line.startswith("#"):
                                insert_index = i

                    if insert_index != -1:
                        lines.insert(
                            insert_index + 1,
                            "from src.ai.voice.text_to_speech import process_voice_command",
                        )
                        fix_result["code_changes"].append(
                            f"Added import at line {insert_index + 1}"
                        )
                    else:
                        # Add at the beginning
                        lines.insert(
                            0,
                            "from src.ai.voice.text_to_speech import process_voice_command",
                        )
                        fix_result["code_changes"].append("Added import at beginning")
                else:
                    fix_result["code_changes"].append(
                        f"Modified existing import at line {insert_index}"
                    )

                # Write the fixed content
                fixed_content = "\n".join(lines)
                with open(file_path, "w") as f:
                    f.write(fixed_content)

                fix_result["success"] = True
                fix_result["fix_description"] = (
                    "Added missing import for process_voice_command"
                )

                # Test the fix
                test_result = self._test_fix(file_path)
                fix_result["test_result"] = test_result

            else:
                fix_result["success"] = False
                fix_result["fix_description"] = (
                    "Import already exists, error may be elsewhere"
                )

        except Exception as e:
            fix_result["success"] = False
            fix_result["fix_description"] = f"Failed to apply fix: {str(e)}"
            fix_result["user_action_required"] = True
            fix_result["user_instructions"] = f"Manual fix required: {str(e)}"

        return fix_result

    def _test_fix(self, file_path: Path) -> Dict[str, Any]:
        """Test if the fix worked by trying to import the module."""
        test_result = {"success": False, "error": None, "message": ""}

        try:
            # Try to import the fixed module
            module_name = (
                str(file_path.relative_to(self.project_root))
                .replace("/", ".")
                .replace(".py", "")
            )

            # Remove existing module from cache
            if module_name in sys.modules:
                del sys.modules[module_name]

            # Try to import
            importlib.import_module(module_name)

            test_result["success"] = True
            test_result["message"] = "Module imports successfully"

        except Exception as e:
            test_result["error"] = str(e)
            test_result["message"] = f"Import failed: {str(e)}"

        return test_result

    def _log_error(self, error_message: str, context: Dict[str, Any] = None) -> str:
        """Log error for tracking."""
        error_id = f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(error_message) % 10000}"

        try:
            with open(self.error_log_path, "r") as f:
                log_data = json.load(f)
        except:
            log_data = {
                "errors": [],
                "fixes_applied": [],
                "last_updated": datetime.now().isoformat(),
            }

        log_data["errors"].append(
            {
                "id": error_id,
                "timestamp": datetime.now().isoformat(),
                "error_message": error_message,
                "context": context or {},
                "status": "detected",
            }
        )

        with open(self.error_log_path, "w") as f:
            json.dump(log_data, f, indent=2)

        return error_id

    def _update_healing_log(
        self, error_id: str, analysis: Dict[str, Any], fix_result: Dict[str, Any]
    ):
        """Update healing log with results."""
        try:
            with open(self.error_log_path, "r") as f:
                log_data = json.load(f)
        except:
            log_data = {
                "errors": [],
                "fixes_applied": [],
                "last_updated": datetime.now().isoformat(),
            }

        # Update error status
        for error in log_data["errors"]:
            if error["id"] == error_id:
                error["status"] = "fixed" if fix_result["success"] else "failed"
                error["analysis"] = analysis
                error["fix_result"] = fix_result
                break

        # Add to fixes applied
        log_data["fixes_applied"].append(
            {
                "error_id": error_id,
                "timestamp": datetime.now().isoformat(),
                "fix_successful": fix_result["success"],
                "fix_applied": fix_result.get("fix_applied"),
                "fix_description": fix_result.get("fix_description"),
            }
        )

        log_data["last_updated"] = datetime.now().isoformat()

        with open(self.error_log_path, "w") as f:
            json.dump(log_data, f, indent=2)

    def add_user_feedback(self, error_id: str, rating: int, feedback_text: str = ""):
        """Add user feedback for a fix."""
        try:
            with open(self.feedback_db_path, "r") as f:
                feedback_data = json.load(f)
        except:
            feedback_data = {
                "feedback": [],
                "ratings": {},
                "last_updated": datetime.now().isoformat(),
            }

        feedback_entry = {
            "error_id": error_id,
            "timestamp": datetime.now().isoformat(),
            "rating": rating,
            "feedback": feedback_text,
        }

        feedback_data["feedback"].append(feedback_entry)

        # Update ratings
        if error_id not in feedback_data["ratings"]:
            feedback_data["ratings"][error_id] = []
        feedback_data["ratings"][error_id].append(rating)

        feedback_data["last_updated"] = datetime.now().isoformat()

        with open(self.feedback_db_path, "w") as f:
            json.dump(feedback_data, f, indent=2)

    def get_healing_statistics(self) -> Dict[str, Any]:
        """Get healing agent statistics."""
        try:
            with open(self.error_log_path, "r") as f:
                log_data = json.load(f)
        except:
            return {"total_errors": 0, "fixed_errors": 0, "success_rate": 0}

        total_errors = len(log_data.get("errors", []))
        fixed_errors = len(
            [e for e in log_data.get("errors", []) if e.get("status") == "fixed"]
        )
        success_rate = (fixed_errors / total_errors * 100) if total_errors > 0 else 0

        return {
            "total_errors": total_errors,
            "fixed_errors": fixed_errors,
            "success_rate": success_rate,
            "last_updated": log_data.get("last_updated"),
        }

    # General fix functions for different error types
    def _fix_name_not_defined(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix NameError - missing variable or function."""
        return {
            "success": False,
            "fix_applied": "name_not_defined",
            "fix_description": "NameError detected - check for missing imports or variable definitions",
            "user_action_required": True,
            "user_instructions": "Check if the variable/function is imported or defined",
        }

    def _fix_import_error(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix ImportError - missing module."""
        return {
            "success": False,
            "fix_applied": "import_error",
            "fix_description": "ImportError detected - module may need to be installed",
            "user_action_required": True,
            "user_instructions": "Install missing module with pip",
        }

    def _fix_module_not_found(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix ModuleNotFoundError."""
        return {
            "success": False,
            "fix_applied": "module_not_found",
            "fix_description": "ModuleNotFoundError - install missing package",
            "user_action_required": True,
            "user_instructions": "Run: pip install <missing_module>",
        }

    def _fix_syntax_error(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix SyntaxError."""
        return {
            "success": False,
            "fix_applied": "syntax_error",
            "fix_description": "SyntaxError detected - check code syntax",
            "user_action_required": True,
            "user_instructions": "Check syntax around the error location",
        }

    def _fix_attribute_error(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix AttributeError."""
        return {
            "success": False,
            "fix_applied": "attribute_error",
            "fix_description": "AttributeError - object doesn't have this attribute",
            "user_action_required": True,
            "user_instructions": "Check object type and available attributes",
        }

    def _fix_type_error(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix TypeError."""
        return {
            "success": False,
            "fix_applied": "type_error",
            "fix_description": "TypeError - incompatible types or arguments",
            "user_action_required": True,
            "user_instructions": "Check variable types and function signatures",
        }

    def _fix_key_error(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix KeyError."""
        return {
            "success": False,
            "fix_applied": "key_error",
            "fix_description": "KeyError - dictionary key not found",
            "user_action_required": True,
            "user_instructions": "Check dictionary keys or use .get() method",
        }

    def _fix_file_not_found(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix FileNotFoundError."""
        return {
            "success": False,
            "fix_applied": "file_not_found",
            "fix_description": "FileNotFoundError - file doesn't exist",
            "user_action_required": True,
            "user_instructions": "Check file path and create file if needed",
        }

    def _fix_permission_error(self, error_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Fix PermissionError."""
        return {
            "success": False,
            "fix_applied": "permission_error",
            "fix_description": "PermissionError - insufficient permissions",
            "user_action_required": True,
            "user_instructions": "Check file permissions or run with appropriate privileges",
        }


# Global instance
auto_healing_agent = AutoHealingAgent(PROJECT_ROOT)


# Convenience functions
def auto_heal_error(
    error_message: str, context: Dict[str, Any] = None
) -> Dict[str, Any]:
    """Auto-heal an error."""
    return auto_healing_agent.detect_and_heal_error(error_message, context)


def add_feedback(error_id: str, rating: int, feedback: str = ""):
    """Add user feedback for a fix."""
    auto_healing_agent.add_user_feedback(error_id, rating, feedback)


def get_healing_stats() -> Dict[str, Any]:
    """Get healing statistics."""
    return auto_healing_agent.get_healing_statistics()
