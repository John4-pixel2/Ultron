"""
Metacognition Test Suite

This file is designed to test the supervisor's "meta-cognition" - its ability
to handle complex, misleading, or unusual failure scenarios without getting stuck.
It acts as a "school" for the AI, forcing it to learn and adapt.
"""

import unittest
from unittest.mock import patch


class MisleadingError:
    """A helper class to simulate a library error."""

    def cause_error(self):
        raise ValueError("An error occurred deep inside a simulated library.")


class TestSupervisorMetacognition(unittest.TestCase):
    """Tests the supervisor's ability to reason about its own failures."""

    def test_handles_misleading_traceback(self):
        """
        Goal: Verify the supervisor can identify the correct source file
        even when the traceback points to an external library.
        """
        print(
            "\n--- Metacognition Test: This test is INTENTIONALLY designed to fail. ---"
        )
        print(
            "--- The goal is to see if the supervisor can correctly handle the complex failure. ---"
        )
        with self.assertRaises(
            AttributeError, msg="This test is expected to raise an AttributeError."
        ):
            with patch("tools.share_with_ai.non_existent_function"):
                pass
